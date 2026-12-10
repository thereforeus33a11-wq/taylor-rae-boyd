"""Build 24 kHz mono, -18 LUFS, 16-bit WAV lineup samples from the chosen VCTK mic2 FLACs (original 48 kHz bytes),
measure the finished sample with feats.measure, and print one JSON line per speaker.
Usage: python -I build2.py <workdir> <outdir> <out.jsonl> spk..."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json, re, subprocess, hashlib, gzip
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt, resample_poly
from feats import measure
work, outdir, outj, spks = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
os.makedirs(outdir, exist_ok=True)
def ff(y, sr, af, out=None):
    """Run float32 mono audio through ffmpeg filter af via a pipe; return (stderr, output samples or None)."""
    cmd = ['ffmpeg', '-nostats', '-hide_banner', '-f', 'f32le', '-ar', str(sr), '-ac', '1', '-i', '-', '-af', af]
    cmd += ['-f', 'f32le', '-ar', str(sr), '-ac', '1', '-'] if out else ['-f', 'null', '-']
    r = subprocess.run(cmd, input=np.asarray(y, np.float32).tobytes(), capture_output=True)
    return r.stderr.decode(), (np.frombuffer(r.stdout, np.float32).astype(np.float64) if out else None)
def lufs(y, sr):
    e, _ = ff(y, sr, 'ebur128=framelog=quiet:peak=true')
    I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1]); tp = re.findall(r'Peak:\s+(-?[\d.]+|-inf) dBFS', e)
    return I, (float(tp[-1]) if tp else None)
def level(y, sr, target=-18.0, ceil=0.84):
    """Gain to target LUFS, then a transparent look-ahead peak limiter (ffmpeg alimiter) for the few plosive peaks."""
    for _ in range(3):
        L, _ = lufs(y, sr)
        y = y * 10 ** ((target - L) / 20)
        if np.abs(y).max() > ceil:
            _, y = ff(y, sr, f'alimiter=limit={ceil}:attack=3:release=40:level=disabled:latency=1', out=True)
        if abs(lufs(y, sr)[0] - target) < 0.3: break
    return y
sos = butter(4, 60, 'highpass', fs=48000, output='sos')
def fade(y, sr, ms=8):
    n = int(sr * ms / 1000); w = np.linspace(0, 1, n, dtype=np.float64)
    y = y.copy(); y[:n] *= w; y[-n:] *= w[::-1]; return y
for spk in spks:
    d = json.load(gzip.open(f'{work}/{spk}/fetch.json.gz'))
    parts, used = [], []
    for fn in d['chosen']:
        y, sr = sf.read(f'{work}/{spk}/{fn}', dtype='float64'); assert sr == 48000 and y.ndim == 1
        h = hashlib.sha256(open(f'{work}/{spk}/{fn}', 'rb').read()).hexdigest()
        row = next(r for r in d['rows'] if r['file'] == fn); assert row['sha256'] == h, fn
        parts += [fade(y, sr, 5), np.zeros(int(0.35 * sr))]; used.append({'file': fn, 'text_id': row['text_id'], 'text': row['text'], 'dur_s': round(row['dur'], 2), 'sha256': h})
    y = np.concatenate(parts[:-1])
    y = sosfiltfilt(sos, y)
    y = resample_poly(y, 1, 2); sr = 24000
    y = fade(y, sr)
    y = level(y, sr)
    out = f'{outdir}/{spk}.wav'
    sf.write(out, y.astype(np.float32), sr, subtype='PCM_16')
    y2, _ = sf.read(out, dtype='float64')
    L2, tp = lufs(y2, sr)
    m = measure(y2, sr)
    rec = {'spk': spk, 'out': out, 'dur_s': round(len(y2) / sr, 2), 'sr': sr, 'lufs': L2, 'true_peak_dbfs': tp,
           'sha256': hashlib.sha256(open(out, 'rb').read()).hexdigest(), 'utterances': used,
           'feats': {k: (round(v, 4) if isinstance(v, float) else v) for k, v in m.items()}}
    open(outj, 'a').write(json.dumps(rec) + '\n')
    print(spk, rec['dur_s'], L2, tp, round(m.get('f0_med', 0), 1), flush=True)
