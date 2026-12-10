"""Voice-age acoustic features for one recording (CPU only; numpy, scipy, praat-parselmouth, ffmpeg).

Measures, per file: F0 (mean, median, 5-95 % range, SD, slope), creak / vocal-fry share, HNR, jitter, shimmer, CPPS,
formants F1-F4 and formant spacing (apparent vocal-tract length), H1-H2, spectral centroid, alpha ratio, Hammarberg
index, LTAS slope, and syllable / articulation rate. Voice-quality and spectral measures use only the voiced stretches,
so pauses, silence padding and clip joins do not change them.
"""
import subprocess
import numpy as np
import parselmouth
from parselmouth.praat import call

SR = 16000


def load(path, max_s=None):
    cmd = ['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SR)]
    if max_s:
        cmd += ['-t', str(max_s)]
    raw = subprocess.run(cmd + ['-f', 'f32le', '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, dtype=np.float32).astype(np.float64)
    x = x - np.mean(x)
    pk = np.max(np.abs(x)) if len(x) else 0
    return x / pk * 0.9 if pk > 0 else x


def st(f, ref):
    return 12.0 * np.log2(np.asarray(f) / ref)


def pitch_track(snd, floor, ceil, step=0.01, vthr=0.45):
    p = snd.to_pitch_ac(time_step=step, pitch_floor=floor, max_number_of_candidates=15, very_accurate=False,
                        silence_threshold=0.03, voicing_threshold=vthr, octave_cost=0.01,
                        octave_jump_cost=0.35, voiced_unvoiced_cost=0.14, pitch_ceiling=ceil)
    return p, p.xs(), p.selected_array['frequency']


def voiced_concat(x, t, f0, pad=0.02):
    """Concatenate the voiced stretches (with a little padding) into one signal."""
    v = f0 > 0
    if not v.any():
        return x[:0]
    segs, start = [], None
    for i, on in enumerate(v):
        if on and start is None:
            start = t[i]
        if (not on or i == len(v) - 1) and start is not None:
            end = t[i] if not on else t[i] + 0.01
            if end - start >= 0.05:
                segs.append((max(0, int((start - pad) * SR)), min(len(x), int((end + pad) * SR))))
            start = None
    if not segs:
        return x[:0]
    fade = int(0.005 * SR)
    out = []
    for a, b in segs:
        s = x[a:b].copy()
        if len(s) > 2 * fade:
            w = np.linspace(0, 1, fade)
            s[:fade] *= w
            s[-fade:] *= w[::-1]
        out.append(s)
    return np.concatenate(out)


def harmonic_amp(spec_db, freqs, f, tol):
    m = (freqs >= f * (1 - tol)) & (freqs <= f * (1 + tol))
    return spec_db[m].max() if m.any() else np.nan



def vq(xs, floor, ceil, f3, sfx, cpps=True):
    """Jitter, shimmer, HNR, CPPS, H1-H2 and H1-A3 of a voiced-only signal."""
    o = {}
    sv = parselmouth.Sound(xs, SR)
    pp = call(sv, 'To PointProcess (periodic, cc)', floor, ceil)
    o['jitter_local'] = float(call(pp, 'Get jitter (local)', 0, 0, 0.0001, 0.02, 1.3))
    o['jitter_rap'] = float(call(pp, 'Get jitter (rap)', 0, 0, 0.0001, 0.02, 1.3))
    o['shimmer_local'] = float(call([sv, pp], 'Get shimmer (local)', 0, 0, 0.0001, 0.02, 1.3, 1.6))
    o['shimmer_apq3'] = float(call([sv, pp], 'Get shimmer (apq3)', 0, 0, 0.0001, 0.02, 1.3, 1.6))
    hv = sv.to_harmonicity_cc(time_step=0.01, minimum_pitch=floor, silence_threshold=0.1, periods_per_window=1.0).values[0]
    hv = hv[hv > -100]
    o['hnr_db'] = float(np.median(hv)) if len(hv) else float('nan')
    if not cpps:
        pass
    else:
      try:
        pcg = call(sv, 'To PowerCepstrogram', 60, 0.002, 5000, 50)
        o['cpps_db'] = float(call(pcg, 'Get CPPS', 'no', 0.01, 0.001, 60, 330, 0.05, 'parabolic', 0.001, 0.05,
                                  'Straight', 'Robust'))
      except Exception:
        o['cpps_db'] = float('nan')
    _, tv, fv = pitch_track(sv, floor, ceil)
    nwin = int(0.04 * SR)
    nfft = 8192
    win = np.hanning(nwin)
    freqs = np.fft.rfftfreq(nfft, 1 / SR)
    h12, h13 = [], []
    for j in range(0, len(tv), 2):
        f = fv[j]
        if f <= 0:
            continue
        c = int(tv[j] * SR)
        a, b = c - nwin // 2, c + nwin // 2
        if a < 0 or b > len(xs):
            continue
        sp = 20 * np.log10(np.abs(np.fft.rfft(xs[a:b] * win, nfft)) + 1e-9)
        h1 = harmonic_amp(sp, freqs, f, 0.1)
        h2 = harmonic_amp(sp, freqs, 2 * f, 0.07)
        if np.isfinite(h1) and np.isfinite(h2):
            h12.append(h1 - h2)
        if np.isfinite(h1) and np.isfinite(f3):
            m = (freqs >= 0.85 * f3) & (freqs <= 1.15 * f3)
            if m.any():
                h13.append(h1 - sp[m].max())
    o['h1h2_db'] = float(np.median(h12)) if h12 else float('nan')
    o['h1a3_db'] = float(np.median(h13)) if h13 else float('nan')
    return {k + sfx: v for k, v in o.items()}


def features(path, max_s=240):
    x = load(path, max_s)
    dur = len(x) / SR
    out = {'duration_s': round(dur, 2)}
    if dur < 1.0:
        out['error'] = 'too short'
        return out
    snd = parselmouth.Sound(x, SR)

    # --- F0: two passes (adaptive floor and ceiling, after Hirst / De Looze) ---
    _, _, f1 = pitch_track(snd, 60, 700)
    v1 = f1[f1 > 0]
    if len(v1) < 50:
        out['error'] = 'too little voiced speech'
        return out
    q25, q75 = np.percentile(v1, [25, 75])
    floor = float(max(60, 0.72 * q25))
    ceil = float(min(900, 1.9 * q75))
    pitch, t, f0 = pitch_track(snd, floor, ceil)
    vf = f0[f0 > 0]
    med = float(np.median(vf))
    out.update({
        'f0_mean': float(np.mean(vf)), 'f0_median': med,
        'f0_p05': float(np.percentile(vf, 5)), 'f0_p95': float(np.percentile(vf, 95)),
        'f0_range_st': float(st(np.percentile(vf, 95), np.percentile(vf, 5))),
        'f0_sd_st': float(np.std(st(vf, med))),
        'voiced_s': float(len(vf) * 0.01),
    })
    # F0 movement: median absolute slope within voiced runs (semitones per second)
    sl = []
    for i in range(1, len(f0)):
        if f0[i] > 0 and f0[i - 1] > 0:
            sl.append(abs(st(f0[i], f0[i - 1])) / 0.01)
    out['f0_slope_st_s'] = float(np.median(sl)) if sl else 0.0

    # --- intensity (for speech/pause decisions and syllable nuclei) ---
    inten = snd.to_intensity(minimum_pitch=max(60.0, floor), time_step=0.01, subtract_mean=False)
    it = inten.xs()
    iv = inten.values[0]
    imax = np.percentile(iv, 99)

    # --- creak / vocal fry share ---
    # A second pitch track with a very low floor finds the slow, irregular pulses of creak. A frame counts as creak when
    # it is loud enough to be speech and the low-floor track puts F0 below 0.6 x the speaker's median (or below the
    # main track's floor while the main track calls it unvoiced).
    _, tl, fl = pitch_track(snd, 30, ceil, vthr=0.25)
    il = np.interp(tl, it, iv)
    fm = np.interp(tl, t, f0, left=0, right=0)
    loud = il > imax - 30
    creak = loud & (fl > 0) & (fl < 0.6 * med)
    modal = loud & (fl >= 0.6 * med)
    out['creak_frac'] = float(creak.sum() / max(1, creak.sum() + modal.sum()))
    # creak at the ends of phrases (last 250 ms before each pause), where fry is most often heard
    ends = np.zeros_like(loud)
    for i in range(1, len(loud)):
        if loud[i - 1] and not loud[i]:
            ends[max(0, i - 25):i] = True
    out['creak_end_frac'] = float((creak & ends).sum() / max(1, ((creak | modal) & ends).sum()))

    # --- voiced-only signal for voice quality and spectrum ---
    xv = voiced_concat(x, t, f0)
    if len(xv) < SR * 0.8:
        out['error'] = 'too little voiced speech'
        return out
    sv = parselmouth.Sound(xv, SR)

    # --- formants and apparent vocal-tract length ---
    fo = sv.to_formant_burg(time_step=0.01, max_number_of_formants=5, maximum_formant=5500, window_length=0.025,
                            pre_emphasis_from=50)
    ft = fo.xs()
    F = np.full((len(ft), 4), np.nan)
    for j, tt in enumerate(ft):
        for k in range(4):
            F[j, k] = fo.get_value_at_time(k + 1, tt)
    for k in range(4):
        col = F[:, k]
        col = col[np.isfinite(col)]
        out[f'F{k + 1}_median'] = float(np.median(col)) if len(col) else float('nan')
    ok = np.all(np.isfinite(F), axis=1)
    if ok.sum() > 20:
        w = np.array([0.5, 1.5, 2.5, 3.5])
        dF = (F[ok] @ w) / (w @ w)
        out['formant_spacing_hz'] = float(np.median(dF))
        out['vtl_cm'] = float(35000.0 / (2 * np.median(dF)))
    else:
        out['formant_spacing_hz'] = out['vtl_cm'] = float('nan')

    # --- voice quality on all voiced speech, and on the speaker's home register only ---
    # "central" = voiced frames within 3 semitones of the speaker's median F0. Shouts, squeals and low dips (which change with
    # delivery, not with age) are left out, so a lively reading and a flat reading of the same voice score alike.
    out.update(vq(xv, floor, ceil, out['F3_median'], ''))
    cent = np.where((f0 > 0) & (np.abs(st(np.where(f0 > 0, f0, med), med)) <= 3.0), f0, 0.0)
    xc = voiced_concat(x, t, cent)
    if len(xc) >= SR * 0.8:
        out.update(vq(xc, floor, ceil, out['F3_median'], '_central', cpps=False))
    out['f0_p10'] = float(np.percentile(vf, 10))
    out['f0_p20'] = float(np.percentile(vf, 20))

    # --- long-term average spectrum of the voiced signal ---
    seg = 1024
    hop = 512
    frames = np.lib.stride_tricks.sliding_window_view(xv, seg)[::hop] * np.hanning(seg)
    P = np.mean(np.abs(np.fft.rfft(frames, axis=1)) ** 2, axis=0)
    fr = np.fft.rfftfreq(seg, 1 / SR)

    def band(lo, hi):
        m = (fr >= lo) & (fr < hi)
        return P[m].sum()

    m = (fr >= 50) & (fr <= 8000)
    out['centroid_hz'] = float((fr[m] * P[m]).sum() / P[m].sum())
    out['alpha_ratio_db'] = float(10 * np.log10(band(1000, 5000) / band(50, 1000)))
    Ldb = 10 * np.log10(P + 1e-20)
    out['hammarberg_db'] = float(Ldb[(fr >= 0) & (fr < 2000)].max() - Ldb[(fr >= 2000) & (fr < 5000)].max())
    m2 = (fr >= 100) & (fr <= 5000)
    out['ltas_slope_db_oct'] = float(np.polyfit(np.log2(fr[m2]), Ldb[m2], 1)[0])
    out['hf_ratio_db'] = float(10 * np.log10(band(4000, 8000) / band(50, 4000)))

    # --- syllable nuclei and rate (after de Jong and Wempe 2009) ---
    thr = imax - 25
    peaks = []
    for i in range(1, len(iv) - 1):
        if iv[i] > thr and iv[i] >= iv[i - 1] and iv[i] > iv[i + 1]:
            peaks.append(i)
    nuc = []
    for p in peaks:
        if nuc:
            q = nuc[-1]
            dip = iv[q:p + 1].min()
            if min(iv[q], iv[p]) - dip < 2.0:
                if iv[p] > iv[q]:
                    nuc[-1] = p
                continue
        nuc.append(p)
    fvi = np.interp(it, t, f0, left=0, right=0)
    nuc = [p for p in nuc if fvi[p] > 0]
    # phonation time: loud stretches, ignoring pauses of 0.3 s or more
    loud_i = iv > thr
    speech_s = loud_i.sum() * 0.01
    out['syllables'] = len(nuc)
    out['speech_s'] = float(speech_s)
    out['artic_rate_syl_s'] = float(len(nuc) / speech_s) if speech_s > 0 else float('nan')
    out['pitch_floor_used'] = floor
    out['pitch_ceiling_used'] = ceil
    return {k: (round(v, 4) if isinstance(v, float) else v) for k, v in out.items()}


if __name__ == '__main__':
    import sys, json
    for p in sys.argv[1:]:
        print(json.dumps({'file': p, **features(p)}))
