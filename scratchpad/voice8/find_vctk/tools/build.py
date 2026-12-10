"""Build 24 kHz mono -18 LUFS samples from chosen mic2 FLACs. Usage: build.py <workdir> <outdir> spk..."""
import sys, json, os, re, subprocess, hashlib
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt, resample_poly
work, outdir, spks = sys.argv[1], sys.argv[2], sys.argv[3:]
os.makedirs(outdir, exist_ok=True)
def lufs(path):
    r = subprocess.run(['ffmpeg', '-nostats', '-hide_banner', '-i', path, '-af', 'ebur128=framelog=quiet', '-f', 'null', '-'],
                       capture_output=True, text=True)
    m = re.findall(r'I:\s+(-?[\d.]+) LUFS', r.stderr)
    return float(m[-1])
sos = butter(4, 60, 'highpass', fs=48000, output='sos')
def fade(y, sr, ms=8):
    n = int(sr * ms / 1000); w = np.linspace(0, 1, n, dtype=np.float32)
    y = y.copy(); y[:n] *= w; y[-n:] *= w[::-1]; return y
for spk in spks:
    d = json.load(open(f'{work}/{spk}/fetch.json'))
    kind = os.environ.get('KIND', 'lively')
    if kind == 'lively':
        files = [f'{work}/{spk}/{f}' for f in d['chosen']]
        parts = []
        for f in files:
            y, sr = sf.read(f, dtype='float64'); assert sr == 48000
            parts += [y, np.zeros(int(0.35 * sr))]
        y = np.concatenate(parts[:-1])
    else:
        y, sr = sf.read(f'{work}/{spk}/sametext_raw24k.flac', dtype='float64')
    y = sosfiltfilt(sos, y)
    y = resample_poly(y, 1, 2).astype(np.float32); sr = 24000
    y = fade(y, sr)
    tmp = f'{outdir}/.{spk}.tmp.wav'
    sf.write(tmp, y, sr, subtype='FLOAT')
    L = lufs(tmp); g = 10 ** ((-18.0 - L) / 20)
    y = y * g
    pk = float(np.abs(y).max())
    if pk > 0.89:  # keep true-ish peak under about -1 dBFS
        y = y * (0.89 / pk)
    out = f'{outdir}/{spk}.wav'
    sf.write(out, y, sr, subtype='PCM_16'); os.remove(tmp)
    L2 = lufs(out)
    print(json.dumps({'spk': spk, 'kind': kind, 'out': out, 'dur_s': round(len(y) / sr, 2), 'lufs': L2,
                      'peak_dbfs': round(20 * np.log10(np.abs(y).max()), 2), 'sha256': hashlib.sha256(open(out, 'rb').read()).hexdigest()}))
