"""Objective blandness / liveliness meter for a voice (Praat via parselmouth). Pure measurement, no network.

Usage:
  python blandness.py [--json out.json] [--split [--nlines N]] [--target taylor] FILE_OR_DIR [...]
    a directory = one voice, each wav in it = one line (design.py's <id>_l<i>.wav, dataset wavs);
    a single wav with --split = several lines joined by >= 0.40 s gaps (design.py's <id>.wav, Kokoro auditions).

Per line it measures (speaker-normalised: semitones re the voice's own median F0):
  f0_sd_st      SD of F0 in semitones over voiced frames           (pitch variability)
  f0_range_st   5th-95th percentile F0 span in semitones             (pitch range, robust to octave errors)
  f0_vel_st_s   median |dF0/dt| in st/s inside voiced runs            (how much the melody MOVES)
  slope_sd      SD of per-run linear F0 slopes, st/s                  (variety of rises / falls / levels)
  int_sd_db     SD of intensity (dB) over voiced frames               (loudness dynamics)
  art_rate      syllable nuclei / phonation time (syll/s)             (de Jong & Wempe 2009 style)
  dur_cv        CV of inter-nucleus intervals                         (long drawled vs clipped syllables)
  pauses        internal pauses >= 0.12 s per line, and their durations
And across lines (does the voice change from line to line, or is every line the same tune?):
  x_f0_sd_st    SD of per-line median F0 (st)   x_rate_cv  CV of per-line articulation rate
  x_int_sd_db   SD of per-line mean intensity   x_sdst_sd  SD of per-line f0_sd_st

LIVELINESS (0-100) maps each within-line measure onto a band from "flat read TTS" (0) to "lively conversational"
(100) and takes a weighted mean; BLANDNESS = 100 - LIVELINESS. SPREAD (0-100) does the same for the across-line
measures (needs several lines; on a dataset it says whether the lines differ in mood or all share one tune). Band ends are set from the literature notes in VOICE_RESEARCH.md and
calibrated on CMU ARCTIC read speech, pitch-flattened controls and the Kokoro auditions (see the report).
--target taylor also prints where each measure sits against Taylor's target band (too flat / ok / too much).
"""
import argparse, glob, json, math, os, sys
import numpy as np
import parselmouth
from parselmouth.praat import call

# measure: (flat end, lively end, weight) for the 0..100 LIVELINESS map (within lines).
# Weights favour what tracked the blind judges' "flat / robotic" verdicts on 25 Kokoro auditions (see report):
# melodic movement, uneven (drawled vs clipped) syllable timing, loudness dynamics and pausing; global F0 SD/range
# alone did not (they also rise with octave errors and register drift), so they get less weight.
BANDS = {
    'f0_vel_st_s':  (8.0, 30.0, 0.25),
    'dur_cv':       (0.25, 0.60, 0.20),
    'int_sd_db':    (3.0, 8.0, 0.15),
    'pauses_10syl': (0.0, 1.2, 0.10),
    'f0_sd_st':     (1.5, 4.5, 0.15),
    'f0_range_st':  (5.0, 14.0, 0.15),
}
# SPREAD (0..100): does the voice change from line to line (mood, register, tempo), or is every line one tune?
SPREAD = {
    'x_f0_sd_st':  (0.3, 2.0, 0.4),
    'x_rate_cv':   (0.03, 0.18, 0.3),
    'x_int_sd_db': (0.5, 3.0, 0.3),
}
# Taylor: relaxed but alive. Low-mid, settled, wide on focus words, slow-ish drawl, never bubbly or shrill.
TAYLOR = {
    'f0_median_hz': (165, 215), 'f0_sd_st': (2.8, 5.0), 'f0_range_st': (8.0, 16.0), 'f0_vel_st_s': (12, 40),
    'int_sd_db': (4.5, 9.0), 'art_rate': (3.6, 5.2), 'dur_cv': (0.40, 0.80), 'x_f0_sd_st': (1.0, 3.0),
    'x_rate_cv': (0.08, 0.25),
}


def pitch_track(snd):
    """Two-pass F0 (De Looze & Hirst 2008): floor = 0.75*q25, ceiling = 1.5*q75 of a wide first pass."""
    p1 = snd.to_pitch_ac(time_step=0.01, pitch_floor=70, pitch_ceiling=650)
    f = p1.selected_array['frequency']; f = f[f > 0]
    if len(f) < 10:
        return None, None
    lo, hi = max(60.0, 0.75 * np.percentile(f, 25)), min(800.0, 1.5 * np.percentile(f, 75))
    p2 = snd.to_pitch_ac(time_step=0.01, pitch_floor=lo, pitch_ceiling=hi)
    return p2.xs(), p2.selected_array['frequency']


def runs(mask):
    out, start = [], None
    for i, m in enumerate(mask):
        if m and start is None: start = i
        if not m and start is not None: out.append((start, i)); start = None
    if start is not None: out.append((start, len(mask)))
    return out


def nuclei(snd, t_f0, f0):
    """Syllable nuclei: intensity peaks >= 2 dB above the surrounding dips, above (max - 25 dB), and voiced."""
    it = snd.to_intensity(minimum_pitch=75, time_step=0.01)
    v = it.values[0]; t = it.xs()
    thr = max(np.percentile(v, 99) - 25, np.median(v))
    pk = [i for i in range(1, len(v) - 1) if v[i] >= v[i - 1] and v[i] > v[i + 1] and v[i] > thr]
    keep = []
    for i in pk:
        if keep:
            dip = v[keep[-1]:i + 1].min()
            if min(v[keep[-1]], v[i]) - dip < 2.0:
                if v[i] > v[keep[-1]]: keep[-1] = i
                continue
        keep.append(i)
    vt = t_f0[f0 > 0]
    keep = [i for i in keep if len(vt) and np.min(np.abs(vt - t[i])) < 0.02]
    return t[keep], it


def silences(it, min_pause=0.12):
    """Silent stretches (intensity < max-25 dB, >= min_pause) as (start, end)."""
    v = it.values[0]; t = it.xs(); thr = np.percentile(v, 99) - 25
    out = []
    for a, b in runs(v < thr):
        if (t[b - 1] - t[a]) + 0.01 >= min_pause: out.append((t[a], t[b - 1] + 0.01))
    return out


def line_stats(snd, ref_hz):
    t, f0 = pitch_track(snd)
    if t is None:
        return None
    voiced = f0 > 0
    st = np.where(voiced, 12 * np.log2(np.maximum(f0, 1) / ref_hz), np.nan)
    vs = st[voiced]
    vel, slopes = [], []
    for a, b in runs(voiced):
        seg = st[a:b]
        if b - a >= 3:
            d = np.diff(seg) / 0.01
            vel.extend(np.abs(d[np.abs(np.diff(seg)) < 1.5]))     # drop octave-jump frames (>1.5 st per 10 ms)
        if b - a >= 6:
            slopes.append(np.polyfit(np.arange(b - a) * 0.01, seg, 1)[0])
    it = snd.to_intensity(minimum_pitch=75, time_step=0.01)
    iv = np.array([it.get_value(x) for x in t[voiced]], dtype=float); iv = iv[np.isfinite(iv)]
    nt, it2 = nuclei(snd, t, f0)
    sil = silences(it2)
    dur = snd.get_total_duration()
    # trim leading/trailing silence for rate and pause counts
    speech_start = nt[0] - 0.15 if len(nt) else 0
    speech_end = nt[-1] + 0.15 if len(nt) else dur
    internal = [(a, b) for a, b in sil if a > speech_start and b < speech_end]
    pause_time = sum(b - a for a, b in internal)
    phon = max(0.2, (speech_end - speech_start) - pause_time)
    ints = np.diff(nt)
    ints = ints[ints < 0.6]                                   # inter-nucleus intervals not spanning a pause
    return {
        'dur_s': dur, 'f0_median_hz': float(np.median(f0[voiced])), 'f0_mean_st': float(np.mean(vs)),
        'f0_sd_st': float(np.std(vs)), 'f0_range_st': float(np.percentile(vs, 95) - np.percentile(vs, 5)),
        'f0_vel_st_s': float(np.median(vel)) if vel else float('nan'),
        'slope_sd': float(np.std(slopes)) if len(slopes) > 1 else float('nan'),
        'int_mean_db': float(np.mean(iv)) if len(iv) else float('nan'),
        'int_sd_db': float(np.std(iv)) if len(iv) else float('nan'),
        'syll': int(len(nt)), 'art_rate': len(nt) / phon,
        'dur_cv': float(np.std(ints) / np.mean(ints)) if len(ints) > 2 else float('nan'),
        'n_pauses': len(internal), 'pause_s': [round(b - a, 3) for a, b in internal],
        'voiced_frac': float(voiced.mean()),
    }


def split_lines(snd, gap=0.40, n=None):
    """Cut at silences >= gap; with n, cut at the n-1 longest silences instead (known number of lines)."""
    it = snd.to_intensity(minimum_pitch=75, time_step=0.01)
    sil = silences(it, 0.12 if n else gap)
    if n:
        dur = snd.get_total_duration()
        inner = [x for x in sil if x[0] > 0.05 and x[1] < dur - 0.05]
        sil = sorted(sorted(inner, key=lambda x: x[0] - x[1])[:n - 1])
    edges, last = [], 0.0
    for a, b in sil:
        if a - last > 0.3: edges.append((last, a))
        last = b
    if snd.get_total_duration() - last > 0.3: edges.append((last, snd.get_total_duration()))
    return [snd.extract_part(from_time=max(0, a - 0.05), to_time=min(snd.get_total_duration(), b + 0.05),
                             preserve_times=False) for a, b in edges]


def band(x, lo, hi):
    if x is None or not np.isfinite(x): return float('nan')
    return float(np.clip((x - lo) / (hi - lo), 0, 1) * 100)


def voice_report(name, sounds):
    # reference = the voice's own median F0 over all its lines (speaker-normalised semitones)
    allf = []
    for s in sounds:
        _, f = pitch_track(s)
        if f is not None: allf.extend(f[f > 0])
    if not allf:
        return {'voice': name, 'error': 'no voiced speech'}
    ref = float(np.median(allf))
    lines = [x for x in (line_stats(s, ref) for s in sounds) if x]
    agg = {}
    for k in ['f0_sd_st', 'f0_range_st', 'f0_vel_st_s', 'slope_sd', 'int_sd_db', 'art_rate', 'dur_cv']:
        vals = [l[k] for l in lines if np.isfinite(l[k])]
        agg[k] = float(np.mean(vals)) if vals else float('nan')
    agg['f0_median_hz'] = ref
    agg['pauses_per_line'] = float(np.mean([l['n_pauses'] for l in lines]))
    ps = [p for l in lines for p in l['pause_s']]
    agg['pause_mean_s'] = float(np.mean(ps)) if ps else 0.0
    if len(lines) > 1:
        agg['x_f0_sd_st'] = float(np.std([l['f0_mean_st'] for l in lines]))
        r = [l['art_rate'] for l in lines]; agg['x_rate_cv'] = float(np.std(r) / np.mean(r))
        agg['x_int_sd_db'] = float(np.std([l['int_mean_db'] for l in lines]))
        agg['x_sdst_sd'] = float(np.std([l['f0_sd_st'] for l in lines]))
    syl = sum(l['syll'] for l in lines)
    agg['pauses_10syl'] = 10 * sum(l['n_pauses'] for l in lines) / max(1, syl)

    def score(table):
        got = {k: (band(agg.get(k), lo, hi), w) for k, (lo, hi, w) in table.items() if k in agg}
        got = {k: v for k, v in got.items() if np.isfinite(v[0])}
        tw = sum(w for _, w in got.values())
        return (sum(x * w for x, w in got.values()) / tw if tw else float('nan')), {k: x for k, (x, _) in got.items()}
    live, sub = score(BANDS)
    spread, sub2 = score(SPREAD) if len(lines) > 1 else (float('nan'), {})
    sub.update(sub2)
    return {'voice': name, 'n_lines': len(lines), 'liveliness': live, 'blandness': 100 - live, 'spread': spread, 'sub': sub,
            'agg': agg, 'lines': lines}


def taylor_check(agg):
    out = {}
    for k, (lo, hi) in TAYLOR.items():
        x = agg.get(k)
        if x is None or not np.isfinite(x): continue
        out[k] = 'LOW' if x < lo else ('HIGH' if x > hi else 'ok')
    return out


def load(path, split, n=None):
    if os.path.isdir(path):
        fs = sorted(glob.glob(os.path.join(path, '*.wav')))
        return [parselmouth.Sound(f).convert_to_mono() for f in fs]
    s = parselmouth.Sound(path).convert_to_mono()
    return split_lines(s, n=n) if split else [s]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('paths', nargs='+'); ap.add_argument('--split', action='store_true')
    ap.add_argument('--json'); ap.add_argument('--target', choices=['taylor'])
    ap.add_argument('--nlines', type=int, help='with --split: the file holds exactly this many lines')
    ap.add_argument('--tags', help='lines tsv (id<TAB>tag<TAB>text): report a directory of <id>.wav per tag')
    ap.add_argument('--sample', type=int, default=40, help='with --tags: at most this many lines per tag')
    a = ap.parse_args()
    jobs = []
    for p in a.paths:
        if a.tags and os.path.isdir(p):
            tag = {l.split('\t')[0]: l.split('\t')[1] for l in open(a.tags, encoding='utf-8') if '\t' in l}
            groups = {}
            for f in sorted(glob.glob(os.path.join(p, '*.wav'))):
                t = tag.get(os.path.splitext(os.path.basename(f))[0])
                if t: groups.setdefault(t, []).append(f)
            rng = np.random.default_rng(0)
            for t, fs in sorted(groups.items()):
                fs = list(rng.choice(fs, min(a.sample, len(fs)), replace=False))
                jobs.append((f'tag:{t}', [parselmouth.Sound(f).convert_to_mono() for f in fs]))
        else:
            jobs.append((os.path.basename(p.rstrip('/')), load(p, a.split, a.nlines)))
    reps = []
    for name, sounds in jobs:
        r = voice_report(name, sounds); reps.append(r)
        if 'error' in r: print(r['voice'], r['error']); continue
        g = r['agg']
        line = (f"{r['voice']:<28} lines {r['n_lines']:>2}  BLAND {r['blandness']:5.1f}  SPREAD {r['spread']:5.1f}  | F0 {g['f0_median_hz']:5.0f} Hz"
                f"  sd {g['f0_sd_st']:4.2f} st  rng {g['f0_range_st']:5.2f} st  vel {g['f0_vel_st_s']:5.1f}"
                f"  slope_sd {g['slope_sd']:5.1f}  int_sd {g['int_sd_db']:4.1f} dB  rate {g['art_rate']:4.2f} syl/s"
                f"  dur_cv {g['dur_cv']:4.2f}  pauses/10syl {g['pauses_10syl']:.2f}")
        if 'x_f0_sd_st' in g:
            line += f"  | across lines: F0 {g['x_f0_sd_st']:4.2f} st  rate_cv {g['x_rate_cv']:4.2f}  int {g['x_int_sd_db']:4.1f} dB"
        if a.target == 'taylor':
            bad = {k: v for k, v in taylor_check(g).items() if v != 'ok'}
            line += '  | taylor: ' + (', '.join(f'{k} {v}' for k, v in bad.items()) or 'all in band')
        print(line, flush=True)
    tagged = [r for r in reps if r['voice'].startswith('tag:') and 'agg' in r]
    if len(tagged) > 1:   # between moods: do the tags sound different from each other?
        med = np.median([r['agg']['f0_median_hz'] for r in tagged])
        st = [12 * math.log2(r['agg']['f0_median_hz'] / med) for r in tagged]
        rate = [r['agg']['art_rate'] for r in tagged]
        print(f"BETWEEN TAGS: register SD {np.std(st):.2f} st (spread {min(st):+.1f}..{max(st):+.1f})  "
              f"tempo CV {np.std(rate) / np.mean(rate):.2f}  liveliness {min(r['liveliness'] for r in tagged):.0f}.."
              f"{max(r['liveliness'] for r in tagged):.0f}")
    if a.json:
        json.dump(reps, open(a.json, 'w'), indent=1, default=float)


if __name__ == '__main__':
    main()
