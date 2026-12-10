"""voice10 VERIFY gates: phasiness / warble proxies, compared with natural references.
  fmi: fast-modulation index. In voiced runs >= 200 ms, log energy of 12 bands (500-6000 Hz, 5 ms hop), detrended;
       power at 12-40 Hz over power at 2-12 Hz, median over bands and runs. Vocoder flutter / warble raises it.
  hcontrast_db: harmonic contrast 1-4 kHz. In voiced frames (Praat F0), mean of 20*log10(peak at k*F0 / valley at (k+0.5)*F0).
       Phase-vocoder smearing lowers it; buzzy vocoder resynthesis raises it.
  hcontrast_sd: frame-to-frame sd of the harmonic contrast (unsteady / warbly harmonics raise it).
Usage: python -I warble.py out.json label=path ..."""
import json, sys, subprocess
import numpy as np
import parselmouth

SR = 44100


def load(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype='<f4').astype(np.float64)


def measure(p):
    x = load(p)
    snd = parselmouth.Sound(x, sampling_frequency=SR)
    pt = snd.to_pitch_ac(time_step=0.005, pitch_floor=75, pitch_ceiling=600)
    f0 = pt.selected_array['frequency']; tt = pt.xs()
    # bands
    n, h = 1024, 220
    m = 1 + (len(x) - n) // h
    idx = np.arange(n)[None, :] + h * np.arange(m)[:, None]
    S = np.abs(np.fft.rfft(x[idx] * np.hanning(n), axis=1)) ** 2
    fr = np.fft.rfftfreq(n, 1 / SR)
    edges = np.geomspace(500, 6000, 13)
    B = np.stack([np.log(S[:, (fr >= edges[i]) & (fr < edges[i + 1])].sum(1) + 1e-12) for i in range(12)], 1)
    tc = (np.arange(m) * h + n / 2) / SR
    v = np.interp(tc, tt, (f0 > 0).astype(float)) > 0.5
    runs, st = [], None
    for i, vv in enumerate(np.append(v, False)):
        if vv and st is None: st = i
        if not vv and st is not None:
            if i - st >= 40: runs.append((st, i))
            st = None
    ratios = []
    for a, b in runs:
        seg = B[a:b]
        t = np.arange(len(seg))
        for j in range(12):
            y = seg[:, j] - np.polyval(np.polyfit(t, seg[:, j], 1), t)
            P = np.abs(np.fft.rfft(y * np.hanning(len(y)))) ** 2
            ff = np.fft.rfftfreq(len(y), h / SR)
            lo = P[(ff >= 2) & (ff < 12)].sum(); hi = P[(ff >= 12) & (ff <= 40)].sum()
            if lo > 0: ratios.append(hi / lo)
    out = {'fmi': round(float(np.median(ratios)), 4) if ratios else None, 'voiced_runs': len(runs)}
    # harmonic contrast
    n2 = 2048
    hc = []
    for ti, f in zip(tt, f0):
        if f <= 0: continue
        c = int(ti * SR)
        if c - n2 // 2 < 0 or c + n2 // 2 > len(x): continue
        fr2 = np.fft.rfftfreq(n2, 1 / SR)
        X = np.abs(np.fft.rfft(x[c - n2 // 2:c + n2 // 2] * np.hanning(n2)))
        vals = []
        k = max(1, int(np.ceil(1000 / f)))
        while (k + 0.5) * f < 4000:
            w = f / 8
            pk = X[(fr2 > k * f - w) & (fr2 < k * f + w)]
            va = X[(fr2 > (k + 0.5) * f - w) & (fr2 < (k + 0.5) * f + w)]
            if len(pk) and len(va): vals.append(20 * np.log10(pk.max() / (va.min() + 1e-12)))
            k += 1
        if vals: hc.append(np.mean(vals))
    hc = np.array(hc)
    out['hcontrast_db'] = round(float(np.median(hc)), 2) if len(hc) else None
    out['hcontrast_sd'] = round(float(np.std(np.diff(hc))), 2) if len(hc) > 2 else None
    return out


res = {}
for a in sys.argv[2:]:
    lab, p = a.split('=', 1)
    res[lab] = measure(p)
    print(lab, res[lab], flush=True)
json.dump(res, open(sys.argv[1], 'w'), indent=1)
