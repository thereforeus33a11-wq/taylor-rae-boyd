"""voice11 VERIFY: how much of A/B does the pack's peak guard actually change? Rebuilds the pre-encode chain
(concat judged lines with 0.6 s gaps, soxr 44.1 kHz, pack gain) with and without the limiter exactly as
build_listen.py, then counts samples/time where the limiter changed the level by more than 0.1 dB,
and how many of those samples were below the -1.5 dBFS ceiling before limiting.
Usage: python -I limiter_reach.py pack_report.json work_dir out.json"""
import json, subprocess, sys, os
import numpy as np, soundfile as sf

R, W, OUT = sys.argv[1:4]
rep = json.load(open(R))
res = {}
for L in 'AB':
    info = rep['files'][f'Taylor_v11_{L}_did_not_pass.mp3']
    parts = []
    for n, it in enumerate(info['inputs_in_order']):
        x, sr = sf.read(it['file'], dtype='float32'); parts.append(x)
        if n < 9: parts.append(np.zeros(int(round(24000 * 0.6)), dtype=np.float32))
    raw24 = f'{W}/_lim_{L}_24.wav'; sf.write(raw24, np.concatenate(parts), 24000, subtype='FLOAT')
    g = info['gain_db']; lim = 10 ** ((-1.0 - 0.5) / 20)
    base = f'aresample=44100:resampler=soxr:precision=28,volume={g}dB'
    limf = (base + f',aresample=176400:resampler=soxr,alimiter=limit={lim:.4f}:attack=1:release=60:level=disabled:latency=1,'
            'aresample=44100:resampler=soxr')
    def run(af):
        r = subprocess.run(['ffmpeg', '-v', 'error', '-i', raw24, '-af', af, '-ac', '1', '-f', 'f32le', '-'], capture_output=True, check=True)
        return np.frombuffer(r.stdout, dtype='<f4').astype(np.float64)
    a = run(base); b = run(limf)
    n = min(len(a), len(b)); a, b = a[:n], b[:n]
    # align (limiter latency) by cross-correlation of a short window
    best = max(range(-200, 201), key=lambda k: float(np.dot(a[20000:200000], np.roll(b, -k)[20000:200000])))
    b = np.roll(b, -best)
    f = 441
    m = n // f
    ea = np.sqrt((a[:m * f].reshape(m, f) ** 2).mean(1)) + 1e-12
    eb = np.sqrt((b[:m * f].reshape(m, f) ** 2).mean(1)) + 1e-12
    act = ea > 10 ** (-50 / 20)
    gr = 20 * np.log10(ea / eb)
    touched = (gr > 0.1) & act
    over = np.abs(a) > lim
    res[L] = {'latency_samples': best, 'frames_10ms_active': int(act.sum()), 'frames_with_gain_reduction_gt_0p1db': int(touched.sum()),
              'share_of_active_time_pct': round(100 * touched.sum() / act.sum(), 2), 'max_frame_gain_reduction_db': round(float(gr[act].max()), 2),
              'samples_over_ceiling_before_pct': round(100 * over.mean(), 3),
              'corr_limited_vs_unlimited': round(float(np.corrcoef(a, b)[0, 1]), 5)}
    print(L, res[L], flush=True)
    os.remove(raw24)
json.dump(res, open(OUT, 'w'), indent=1)
