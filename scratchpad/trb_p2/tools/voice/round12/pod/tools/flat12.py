"""voice12 post tools (help venv, CPU): MELODY FLATTENING with WORLD and a gentle HIGH SHELF.
flatten(x, fs, keep, mode): WORLD analysis (harvest 60-500 Hz, CheapTrick, D4C, 5 ms) of a rendered line; each voiced
  frame's log-F0 deviation from the line's median is scaled by KEEP (1.0 = WORLD round trip only, 0.6 = keep 60 % of
  the semitone excursions); the spectral envelope and aperiodicity are untouched; the median pitch is kept.
  mode 'all'  : the whole deviation is scaled (the task's definition)
  mode 'slow' : only the slow contour (moving average over 150 ms inside each voiced run) is scaled; the fast
                micro-prosody residual is kept as rendered (less 'flat robot' risk)
  Output RMS = input RMS; peak guard 0.95.
shelf(x, fs, gain_db, f_lo, f_hi): zero-phase FFT high shelf, 0 dB below f_lo, raised-cosine ramp to +gain_db at f_hi
  and above (counters the 4-8 kHz roll-off seen on round 11 A/B).
f0_stats(path_or_array): Praat ac F0 (60-500 Hz, 10 ms) median, p10/p90 and p5/p95 ranges in semitones.
CLI: flat12.py IN OUT KEEP [MODE] [SHELF_DB]  (writes OUT at the input rate, prints a json line)"""
import json, sys
import numpy as np


def _runs(v):
    out, s = [], None
    for i, b in enumerate(np.append(v, False)):
        if b and s is None: s = i
        if not b and s is not None: out.append((s, i)); s = None
    return out


def flatten(x, fs, keep=0.6, mode='all', smooth_ms=150.0):
    import pyworld as pw
    x = np.ascontiguousarray(np.asarray(x, dtype=np.float64))
    f0, t = pw.harvest(x, fs, f0_floor=60.0, f0_ceil=500.0, frame_period=5.0)
    sp = pw.cheaptrick(x, f0, t, fs); ap = pw.d4c(x, f0, t, fs)
    v = f0 > 0
    if v.sum() < 5:
        return x.copy(), {'note': 'too little voicing'}
    lf = np.log2(np.where(v, f0, 1.0)); med = float(np.median(lf[v]))
    lf2 = lf.copy()
    if mode == 'all':
        lf2[v] = med + keep * (lf[v] - med)
    elif mode == 'slow':
        w = max(1, int(round(smooth_ms / 5.0)))
        for a, b in _runs(v):
            seg = lf[a:b]
            if b - a >= 3:
                k = min(w, b - a); ker = np.ones(k) / k
                pad = np.pad(seg, (k // 2, k - 1 - k // 2), mode='edge')
                slow = np.convolve(pad, ker, mode='valid')
            else:
                slow = seg.copy()
            lf2[a:b] = med + keep * (slow - med) + (seg - slow)
    else:
        raise ValueError(mode)
    f02 = np.where(v, 2.0 ** lf2, 0.0)
    y = pw.synthesize(np.ascontiguousarray(f02), np.ascontiguousarray(sp), np.ascontiguousarray(ap), fs, frame_period=5.0)[:len(x)]
    rx, ry = np.sqrt(np.mean(x ** 2)), np.sqrt(np.mean(y ** 2))
    if ry > 0: y = y * (rx / ry)
    pk = float(np.abs(y).max()); y = y * (0.95 / pk) if pk > 0.95 else y
    st_b = 12 * (lf[v] - med); st_a = 12 * (lf2[v] - med)
    info = {'keep': keep, 'mode': mode, 'median_hz': round(2 ** med, 1),
            'world_range_st_p10_p90_before': round(float(np.percentile(st_b, 90) - np.percentile(st_b, 10)), 2),
            'world_range_st_p10_p90_after': round(float(np.percentile(st_a, 90) - np.percentile(st_a, 10)), 2),
            'world_sd_st_before': round(float(np.std(st_b)), 2), 'world_sd_st_after': round(float(np.std(st_a)), 2)}
    return y, info


def shelf(x, fs, gain_db=3.0, f_lo=3000.0, f_hi=6000.0):
    x = np.asarray(x, dtype=np.float64)
    n = len(x); X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1.0 / fs)
    r = np.clip((f - f_lo) / (f_hi - f_lo), 0, 1); g = 10 ** (gain_db * (0.5 - 0.5 * np.cos(np.pi * r)) / 20)
    y = np.fft.irfft(X * g, n)
    pk = float(np.abs(y).max()); y = y * (0.95 / pk) if pk > 0.95 else y
    return y


def f0_stats(p, fs=None):
    import parselmouth
    snd = parselmouth.Sound(p) if isinstance(p, str) else parselmouth.Sound(np.asarray(p, dtype=np.float64), sampling_frequency=fs)
    f = snd.to_pitch_ac(time_step=0.01, pitch_floor=60, pitch_ceiling=500).selected_array['frequency']; f = f[f > 0]
    if len(f) < 10: return {'note': 'too little voicing'}
    return {'f0_median_hz': round(float(np.median(f)), 1),
            'range_st_p10_p90': round(float(12 * np.log2(np.percentile(f, 90) / np.percentile(f, 10))), 2),
            'range_st_p5_p95': round(float(12 * np.log2(np.percentile(f, 95) / np.percentile(f, 5))), 2),
            'sd_st': round(float(np.std(12 * np.log2(f / np.median(f)))), 2)}


if __name__ == '__main__':
    import soundfile as sf
    a = sys.argv[1:]
    x, fs = sf.read(a[0], dtype='float64')
    if x.ndim > 1: x = x.mean(1)
    keep = float(a[2]); mode = a[3] if len(a) > 3 else 'all'; sh = float(a[4]) if len(a) > 4 else 0.0
    y, info = flatten(x, fs, keep, mode)
    if sh: y = shelf(y, fs, sh); info['shelf_db'] = sh
    sf.write(a[1], y.astype(np.float32), fs, subtype='PCM_16')
    info.update(before=f0_stats(a[0]), after=f0_stats(a[1]))
    print(json.dumps(info), flush=True)
