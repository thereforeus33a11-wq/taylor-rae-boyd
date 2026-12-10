"""Melody flattening of rendered takes (help venv, CPU, parallel). Each take is resampled to 24 kHz (soxr_vhq), then
flat12.flatten(keep, mode='all'): WORLD (harvest 60-500 Hz, CheapTrick, D4C, 5 ms), every voiced frame's log-F0
deviation from the line median x KEEP, envelope and aperiodicity untouched, median kept, RMS matched.
Usage: run12.sh help -I build_gruff/scripts/gflat.py KEEP[,KEEP] DIR [DIR ...]   (DIR relative to build_gruff)
Writes <DIR>_k<KEEP*100>/l<i>_t<k>.wav (24 kHz) + flat.json."""
import glob, json, os, sys
sys.path.insert(0, '/workspace/taylor/voice12/build_gruff/scripts')
from g12 import *
import numpy as np, soundfile as sf, librosa
from multiprocessing import Pool
from flat12 import flatten


def job(a):
    src, dst, keep = a
    if os.path.exists(dst): return dst, None
    x, fs = sf.read(src, dtype='float64')
    if x.ndim > 1: x = x.mean(1)
    if fs != 24000: x = librosa.resample(x, orig_sr=fs, target_sr=24000, res_type='soxr_vhq'); fs = 24000
    y, info = flatten(x, fs, keep, 'all')
    sf.write(dst, y.astype(np.float32), fs, subtype='PCM_16')
    return dst, info


keeps = [float(k) for k in sys.argv[1].split(',')]
jobs = []
for d in sys.argv[2:]:
    for keep in keeps:
        od = f'{G}/{d}_k{int(round(keep * 100)):03d}'; os.makedirs(od, exist_ok=True)
        for p in sorted(glob.glob(f'{G}/{d}/l*_t*.wav')):
            jobs.append((p, f'{od}/{os.path.basename(p)}', keep))
with Pool(min(8, max(1, len(jobs)))) as pool:
    res = pool.map(job, jobs)
by = {}
for (src, dst, keep), (_, info) in zip(jobs, res):
    if info is not None: by.setdefault(os.path.dirname(dst), {})[os.path.basename(dst)] = dict(info, src=src)
for od, recs in by.items():
    p = f'{od}/flat.json'; old = json.load(open(p)) if os.path.exists(p) else {}
    old.update(recs); json.dump(old, open(p, 'w'), indent=1)
print('GFLAT-DONE', len(jobs), flush=True)
