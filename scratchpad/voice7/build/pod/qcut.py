"""Quieter Ming prompt cuts (help venv): Ming's vocoder hard-clips (flat tops at 1.0) when the prompt is loud; the
VC-made references are louder than the -20 LUFS sources. Each drive's Ming cut gets a copy at -23 LUFS (peak <= 0.5),
written as <cut>_q.wav, and meta.json points ming_cut at it (ming_cut_loud keeps the old one)."""
import json, sys
import numpy as np, soundfile as sf, pyloudnorm as pyln
sys.path.insert(0, '/workspace/taylor/voice7/build/pod')
from b7 import R7
for sub in sys.argv[1].split(','):
    d = f'{R7}/{sub}'; meta = json.load(open(f'{d}/meta.json')); done = {}
    for drive, r in meta['drives'].items():
        c = r.get('ming_cut_loud', r['ming_cut'])
        if c not in done:
            w, sr = sf.read(f'{d}/{c}', dtype='float32')
            lufs = pyln.Meter(sr).integrated_loudness(w.astype(np.float64))
            g = 10 ** ((-23.0 - lufs) / 20); g = min(g, 0.5 / max(1e-6, float(np.abs(w).max())))
            q = c[:-4] + '_q.wav'; sf.write(f'{d}/{q}', w * g, sr, subtype='PCM_16'); done[c] = (q, round(lufs, 1), round(20 * np.log10(g), 1))
        r['ming_cut_loud'] = c; r['ming_cut'] = done[c][0]; r['ming_cut_gain_db'] = done[c][2]; r['ming_cut_lufs_before'] = done[c][1]
    json.dump(meta, open(f'{d}/meta.json', 'w'), indent=1)
    print(sub, done, flush=True)
print('QCUT-DONE', flush=True)
