"""S0 only: P_flat's melody flattening (flat12.flatten keep 0.6, mode 'all') on every take of SRC into DST (help venv, CPU).
Usage: flat13.py SRC_DIR DST_DIR ; meta.json (spoken text) copied so measure13 can score the flattened takes."""
import json, os, sys, glob, shutil
sys.path.insert(0, '/workspace/taylor/voice13/tools')
from flat12 import flatten
import numpy as np, soundfile as sf
src, dst = sys.argv[1], sys.argv[2]; os.makedirs(dst, exist_ok=True)
for p in sorted(glob.glob(f'{src}/l*_t*.wav')):
    o = f'{dst}/{os.path.basename(p)}'
    if os.path.exists(o): continue
    x, fs = sf.read(p, dtype='float64'); y, _ = flatten(x, fs, keep=0.6, mode='all')
    pk = float(np.abs(y).max()); y = y * (0.95 / pk) if pk > 0.95 else y
    sf.write(o, y.astype(np.float32), fs, subtype='PCM_16')
shutil.copy(f'{src}/meta.json', f'{dst}/meta.json')
print('FLAT13-DONE', dst, flush=True)
