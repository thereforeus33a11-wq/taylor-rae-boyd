"""Compare two audio files: lengths, sample rates and best-lag waveform correlation (16 kHz mono).
Usage: python -I wavcmp.py <a> <b> [<a> <b> ...]"""
import sys, subprocess, json, numpy as np
def load(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()
def info(p):
    j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-of', 'json', p], capture_output=True).stdout)['streams'][0]
    return j.get('sample_rate'), j.get('duration')
a = sys.argv[1:]
for x, y in zip(a[0::2], a[1::2]):
    u, v = load(x), load(y)
    n = min(len(u), len(v))
    c = np.fft.irfft(np.fft.rfft(u, 2 * n) * np.conj(np.fft.rfft(v, 2 * n)))
    lag = int(np.argmax(np.abs(c)))
    lag = lag if lag < n else lag - 2 * n
    uu, vv = (u[lag:], v) if lag >= 0 else (u, v[-lag:])
    m = min(len(uu), len(vv)); r = float(np.corrcoef(uu[:m], vv[:m])[0, 1])
    print(x.split('/')[-1], y.split('/')[-1], info(x), info(y), 'lag', lag, 'corr', round(r, 3))
