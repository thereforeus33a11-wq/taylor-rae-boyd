"""Per-clip low-register / vocal-fry / husky measures (Praat via parselmouth; numpy, soundfile). Run with python -I.
  husky.py OUT.json WAV [WAV ...]        (a WAV arg may be a glob; ids = file stem)
Per clip: F0 (Praat pitch ac, 10 ms, floor 50 Hz, ceiling 600 Hz) median / p5 / p10 / p90, low-register fraction
(voiced frames < 150 Hz), fry-like fraction (voiced frames < 100 Hz or < 0.55 x the clip median: creak and octave-down
periods), jitter (local) and shimmer (local) on a cc PointProcess (Praat standard 0.0001-0.02 s, 1.3, 1.6), HNR (cc,
75 Hz floor, mean over voiced frames) and CPPS (smoothed cepstral peak prominence; lower = breathier / huskier).
Moments: 1.0 s windows, hop 0.25 s; a window is flagged "low" (median F0 < 150 Hz), "fry" (fry-like frac >= 0.15) or
"husky" (HNR mean < 9 dB with >= 40 % voiced) and touching flagged windows are merged.
Scores are z-scores across the clips given: low = -z(f0 median) + z(low frac); fry = z(fry frac); husky = -z(HNR)
- z(CPPS) + z(shimmer) + z(jitter) (each / its count); combined = mean of the three."""
import glob, json, os, sys
import numpy as np, parselmouth, soundfile as sf
from parselmouth.praat import call

out = sys.argv[1]
files = []
for a in sys.argv[2:]:
    files += sorted(glob.glob(a)) if any(c in a for c in '*?[') else [a]


def pitch_track(snd):
    p = snd.to_pitch_ac(time_step=0.01, pitch_floor=50.0, pitch_ceiling=600.0)
    return p.xs(), p.selected_array['frequency']


def hnr_track(snd):
    h = snd.to_harmonicity_cc(time_step=0.01, minimum_pitch=75.0, silence_threshold=0.1, periods_per_window=1.0)
    return h.xs(), h.values[0]


def cpps(snd):
    try:
        pc = call(snd, 'To PowerCepstrogram', 60.0, 0.002, 5000.0, 50.0)
        return float(call(pc, 'Get CPPS', 'yes', 0.02, 0.0005, 60.0, 330.0, 0.05, 'Parabolic', 0.001, 0.0, 'Straight', 'Robust'))
    except Exception as e:
        return None


def jit_shim(snd):
    try:
        pp = call(snd, 'To PointProcess (periodic, cc)', 60.0, 600.0)
        j = call(pp, 'Get jitter (local)', 0, 0, 0.0001, 0.02, 1.3)
        s = call([snd, pp], 'Get shimmer (local)', 0, 0, 0.0001, 0.02, 1.3, 1.6)
        return float(j), float(s)
    except Exception:
        return None, None


rows = []
for f in files:
    x, sr = sf.read(f, dtype='float64')
    if x.ndim > 1: x = x.mean(1)
    snd = parselmouth.Sound(x, sampling_frequency=sr)
    t, f0 = pitch_track(snd)
    v = f0 > 0
    fv = f0[v]
    if len(fv) < 20:
        rows.append({'id': os.path.splitext(os.path.basename(f))[0], 'file': f, 'dur_s': round(len(x) / sr, 2), 'skip': 'too few voiced frames'})
        continue
    med = float(np.median(fv))
    fry_thr = min(100.0, 0.55 * med)
    fry = (f0 > 0) & ((f0 < 100.0) | (f0 < 0.55 * med))
    low = (f0 > 0) & (f0 < 150.0)
    ht, hv = hnr_track(snd)
    hvv = hv[hv > -199]
    j, s = jit_shim(snd)
    r = {'id': os.path.splitext(os.path.basename(f))[0], 'file': f, 'dur_s': round(len(x) / sr, 2),
         'voiced_frac': round(float(v.mean()), 3), 'f0_median': round(med, 1), 'f0_p5': round(float(np.percentile(fv, 5)), 1),
         'f0_p10': round(float(np.percentile(fv, 10)), 1), 'f0_p90': round(float(np.percentile(fv, 90)), 1),
         'low_frac': round(float(low.sum() / v.sum()), 3), 'fry_frac': round(float(fry.sum() / v.sum()), 3),
         'jitter_local_pct': None if j is None else round(100 * j, 3), 'shimmer_local_pct': None if s is None else round(100 * s, 2),
         'hnr_db': round(float(hvv.mean()), 2) if len(hvv) else None, 'cpps_db': None}
    c = cpps(snd)
    r['cpps_db'] = None if c is None else round(c, 2)
    # moments
    hop, win = 0.25, 1.0
    dur = len(x) / sr
    flags = []
    st = 0.0
    while st + win <= dur + 1e-6:
        m = (t >= st) & (t < st + win)
        vm = m & v
        k = []
        if vm.sum() >= 0.4 * m.sum() and m.sum() > 0:
            wf = f0[vm]
            if np.median(wf) < 150.0: k.append('low')
            if ((wf < 100.0) | (wf < 0.55 * med)).mean() >= 0.15: k.append('fry')
            hm = (ht >= st) & (ht < st + win)
            hw = hv[hm]; hw = hw[hw > -199]
            if len(hw) >= 10 and hw.mean() < 9.0: k.append('husky')
        flags.append((round(st, 2), round(st + win, 2), k))
        st += hop
    mom = []
    for a, b, k in flags:
        if not k: continue
        if mom and a <= mom[-1]['end_s'] + 1e-6:
            mom[-1]['end_s'] = b; mom[-1]['kinds'] = sorted(set(mom[-1]['kinds']) | set(k))
        else:
            mom.append({'start_s': a, 'end_s': b, 'kinds': sorted(k)})
    r['moments'] = mom
    r['moment_seconds'] = round(sum(m_['end_s'] - m_['start_s'] for m_ in mom), 2)
    rows.append(r)
    print(r['id'], r['f0_median'], r['low_frac'], r['fry_frac'], r['jitter_local_pct'], r['shimmer_local_pct'], r['hnr_db'], r['cpps_db'], len(mom), flush=True)

ok = [r for r in rows if 'skip' not in r]


def z(key):
    a = np.array([np.nan if r[key] is None else r[key] for r in ok], dtype=float)
    mu, sd = np.nanmean(a), np.nanstd(a)
    return np.nan_to_num((a - mu) / (sd if sd > 0 else 1.0))


low_s = (-z('f0_median') + z('low_frac')) / 2
fry_s = z('fry_frac')
husky_s = (-z('hnr_db') - z('cpps_db') + z('shimmer_local_pct') + z('jitter_local_pct')) / 4
comb = (low_s + fry_s + husky_s) / 3
for i, r in enumerate(ok):
    r['score_low'] = round(float(low_s[i]), 2); r['score_fry'] = round(float(fry_s[i]), 2)
    r['score_husky'] = round(float(husky_s[i]), 2); r['score_combined'] = round(float(comb[i]), 2)
summ = {k: {'median': round(float(np.median([r[k] for r in ok if r[k] is not None])), 3)} for k in
        ('f0_median', 'low_frac', 'fry_frac', 'jitter_local_pct', 'shimmer_local_pct', 'hnr_db', 'cpps_db')}
rank = sorted(ok, key=lambda r: -r['score_combined'])
json.dump({'method': __doc__.strip(), 'n_clips': len(rows), 'set_medians': summ,
           'rank_combined': [r['id'] for r in rank], 'rank_low': [r['id'] for r in sorted(ok, key=lambda r: -r['score_low'])],
           'rank_fry': [r['id'] for r in sorted(ok, key=lambda r: -r['score_fry'])],
           'rank_husky': [r['id'] for r in sorted(ok, key=lambda r: -r['score_husky'])], 'clips': rows},
          open(out, 'w'), indent=1)
print('HUSKY-DONE', len(rows), out, flush=True)
