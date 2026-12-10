"""post_world.py SRC_CFG LEVEL: the same light WORLD change as mkrefs_light.py, applied to the ENGINE OUTPUT instead of the
reference (the engine re-performs from her unmodified refs, which keeps her accent; the timbre change comes after).
takes/<SRC_CFG>/vox_full/*.wav -> takes/post_<LEVEL>/vox_full/*.wav (help venv, CPU)."""
import glob, json, os, sys
import numpy as np, pyworld as pw, soundfile as sf
sys.path.insert(0, '/workspace/taylor/voice9/build_light/pod')
from bl import LEVELS, TK


def world(src, dst, lv):
    x, fs = sf.read(src, dtype='float64')
    if x.ndim > 1: x = x.mean(1)
    x = np.ascontiguousarray(x)
    f0, t = pw.harvest(x, fs, f0_floor=75.0, f0_ceil=600.0, frame_period=5.0)
    sp = pw.cheaptrick(x, f0, t, fs); ap = pw.d4c(x, f0, t, fs)
    n = sp.shape[1]; k = np.arange(n)
    sp2 = np.ascontiguousarray(np.stack([np.interp(np.clip(k / lv['formant'], 0, n - 1), k, row) for row in sp]))
    v = f0 > 0; med = np.median(f0[v]); f02 = f0.copy()
    f02[v] = np.exp(np.log(med) + lv['range'] * (np.log(f0[v]) - np.log(med)) + lv['pitch_st'] * np.log(2) / 12)
    y = pw.synthesize(np.ascontiguousarray(f02), sp2, np.ascontiguousarray(np.clip(ap, 1e-6, 1.0) ** lv['ap_gamma']), fs, frame_period=5.0)[:len(x)]
    rx, ry = np.sqrt(np.mean(x ** 2)), np.sqrt(np.mean(y ** 2))
    if ry > 0: y = y * (rx / ry)
    pk = float(np.abs(y).max()); y = y * (0.95 / pk) if pk > 0.95 else y
    sf.write(dst, y.astype(np.float32), fs, subtype='PCM_16')


src, lvk = sys.argv[1], sys.argv[2]; lv = LEVELS[lvk]
d = f'{TK}/post_{lvk}/vox_full'; os.makedirs(d, exist_ok=True)
meta = json.load(open(f'{TK}/{src}/vox_full/meta.json'))
for p in sorted(glob.glob(f'{TK}/{src}/vox_full/l*_t*.wav')):
    b = os.path.basename(p); world(p, f'{d}/{b}', lv)
    meta[b[:-4]]['post_world'] = {'level': lvk, **lv, 'source_take': p}
json.dump(meta, open(f'{d}/meta.json', 'w'), indent=1)
print('POST-DONE', lvk, flush=True)
