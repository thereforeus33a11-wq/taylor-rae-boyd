"""Band-limited waveform correlation and spectral-envelope correlation of two clips.
Usage: python -I bandcmp.py <a> <b> [<a> <b> ...]"""
import sys, subprocess, numpy as np
def load(p, sr=16000, lp=None):
    af = ['-af', f'lowpass=f={lp},lowpass=f={lp}'] if lp else []
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, *af, '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()
def corr(u, v):
    n = min(len(u), len(v)); c = np.fft.irfft(np.fft.rfft(u, 2*n) * np.conj(np.fft.rfft(v, 2*n)))
    lag = int(np.argmax(np.abs(c))); lag = lag if lag < n else lag - 2*n
    uu, vv = (u[lag:], v) if lag >= 0 else (u, v[-lag:]); m = min(len(uu), len(vv))
    return round(float(np.corrcoef(uu[:m], vv[:m])[0, 1]), 3), lag
def env(x, sr=16000):
    f = 512; h = 256; w = np.hanning(f)
    S = np.array([np.abs(np.fft.rfft(w * x[i:i+f])) for i in range(0, len(x) - f, h)])
    return np.log(S + 1e-6)
a = sys.argv[1:]
for x, y in zip(a[0::2], a[1::2]):
    out = {}
    for lp in (1000, 3000, None):
        out[lp or 'full'] = corr(load(x, lp=lp), load(y, lp=lp))[0]
    ex, ey = env(load(x)), env(load(y)); m = min(len(ex), len(ey))
    out['logspec_corr'] = round(float(np.corrcoef(ex[:m].ravel(), ey[:m].ravel())[0, 1]), 3)
    print(x.split('/')[-1], y.split('/')[-1], out)
