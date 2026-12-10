"""Join one GLOBE_V2 speaker's clips into a screening sample (16 kHz mono PCM16, about TARGET s, 0.35 s gaps).
venv/bin/python -I tools/make_sample.py <dl_dir> <out_dir> <spk> [<spk> ...]   (env TARGET default 40, MAXT 45)
Clips with PRICE / PEN words come first (they let a listener hear the accent), then the longest of the rest.
Each clip is RMS-levelled to the same loudness. Writes <out_dir>/<spk>.wav and <out_dir>/<spk>.clips.json."""
import sys, os, json, re
import numpy as np, soundfile as sf
from scipy.signal import resample_poly
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prescreen import PRICE, PEN, toks_of

TARGET = float(os.environ.get('TARGET', '40')); MAXT = float(os.environ.get('MAXT', '45'))
DL, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
for spk in sys.argv[3:]:
    clips = json.load(open(f'{DL}/{spk}/meta.json'))['clips']
    key = lambda c: (-(2 * sum(w in PRICE for w in toks_of(c['transcript'])) + sum(w in PEN for w in toks_of(c['transcript']))),
                     -c['duration'])
    sr = 16000; gap = np.zeros(int(0.35 * sr), np.float32); parts = []; used = []; tot = 0.0
    for c in sorted(clips, key=key):
        a, r = sf.read(f"{DL}/{spk}/{c['file']}", dtype='float32')
        if a.ndim > 1: a = a.mean(1)
        a = resample_poly(a, 160, 441) if r == 44100 else resample_poly(a, sr, r)
        a = a.astype(np.float32)
        d = len(a) / sr
        if tot + d > MAXT: continue
        rms = np.sqrt(np.mean(a[np.abs(a) > 0.01] ** 2)) if np.any(np.abs(a) > 0.01) else 0.05
        a = np.clip(a * (0.08 / max(rms, 1e-4)), -0.98, 0.98)
        parts += [a, gap]; used.append({'file': c['file'], 'transcript': c['transcript'], 'sec': round(d, 2)}); tot += d + 0.35
        if tot >= TARGET: break
    x = np.concatenate(parts[:-1]) if parts else np.zeros(sr, np.float32)
    sf.write(f'{OUT}/{spk}.wav', x, sr, subtype='PCM_16')
    json.dump({'speaker_id': spk, 'sec': round(len(x) / sr, 2), 'clips': used}, open(f'{OUT}/{spk}.clips.json', 'w'), indent=1)
    print(spk, round(len(x) / sr, 1), 's', len(used), 'clips')
