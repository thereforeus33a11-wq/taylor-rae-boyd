"""Light WORLD (pyworld) envelope touch on converted references (help venv; run with -I): spectral envelope frequency
axis scaled by F (formants up by F, <= 1.04), F0 + ST semitones (<= 1), no range change, no added breath (aperiodicity
unchanged). Only references are changed; the engine re-performs. Usage: mkworld9.py b35 1.04 0.0 w  -> refs_blend/b35w/"""
import json, os, shutil, sys
sys.path.insert(0, '/workspace/taylor/voice9/build_blend/scripts')
from c9 import RB, REF_IDS
import numpy as np, pyworld as pw, soundfile as sf, librosa
cfg, F, ST, OUT = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
assert F <= 1.04 and ST <= 1.0
src = f'{RB}/{cfg}'; dst = f'{RB}/{cfg}{OUT}'; os.makedirs(dst, exist_ok=True); fs = 24000
meta = json.load(open(f'{src}/meta.json'))
meta.update(cfg=f'{cfg}{OUT}', world={'tool': 'pyworld (harvest, CheapTrick, D4C, synthesize), 5 ms', 'formant': F, 'pitch_st': ST,
            'range': 1.0, 'aperiodicity': 'unchanged'}, f0={})
shutil.copy(f'{src}/blend.pt', f'{dst}/blend.pt')
for rid in REF_IDS:
    x, _ = librosa.load(f'{src}/{rid}.wav', sr=fs); x = np.ascontiguousarray(x.astype(np.float64))
    f0, t = pw.harvest(x, fs, f0_floor=75.0, f0_ceil=600.0, frame_period=5.0)
    sp = pw.cheaptrick(x, f0, t, fs); ap = pw.d4c(x, f0, t, fs)
    n = sp.shape[1]; k = np.arange(n); src_k = np.clip(k / F, 0, n - 1)
    sp2 = np.ascontiguousarray(np.stack([np.interp(src_k, k, row) for row in sp]))
    v = f0 > 0; f02 = f0.copy(); f02[v] = f0[v] * 2 ** (ST / 12)
    y = pw.synthesize(np.ascontiguousarray(f02), sp2, np.ascontiguousarray(ap), fs, frame_period=5.0)
    pk = float(np.abs(y).max()); y = y * (0.95 / pk) if pk > 0.95 else y
    sf.write(f'{dst}/{rid}.wav', y.astype(np.float32), fs, subtype='PCM_16')
    meta['f0'][rid] = {'before': round(float(np.median(f0[v])), 1), 'after': round(float(np.median(f02[v])), 1)}
json.dump(meta, open(f'{dst}/meta.json', 'w'), indent=1)
print('WORLD-DONE', dst, flush=True)
