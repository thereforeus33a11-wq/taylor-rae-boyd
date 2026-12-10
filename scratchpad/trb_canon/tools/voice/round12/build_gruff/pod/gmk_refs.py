"""Make the shelved reference sets (help venv, CPU): a130s6 (MX8 refs + shelf) and t50s6 (conversion output, no WORLD
step, + shelf). Shelf = flat12.shelf(+6 dB, 3->6 kHz). Measures F0 and the 4-8 kHz band before/after.
Usage: run12.sh help -I build_gruff/scripts/gmk_refs.py"""
import json, os, sys
sys.path.insert(0, '/workspace/taylor/voice12/build_gruff/scripts')
from g12 import *
import numpy as np, soundfile as sf
from flat12 import shelf
import acoustics12 as AC
RIDS = sorted(set(PERF_G.values()))
SETS = {'a130s6': (f'{MX_RB}/t50_a130', 6.0), 't50s6': (f'{MX_RB}/t50', 6.0)}
K = ['f0_median_hz', 'f0_range_st_p10_p90', 'hiband_4_8k_rel_0_4k_db_voiced', 'flatness_4_8k_voiced', 'shimmer_local_pct']
res = {}
for name, (src, db) in SETS.items():
    os.makedirs(f'{G}/refs/{name}', exist_ok=True)
    for rid in RIDS:
        p = f'{src}/{rid}.wav'; x, fs = sf.read(p, dtype='float64')
        if x.ndim > 1: x = x.mean(1)
        y = shelf(x, fs, db, 3000, 6000)
        o = f'{G}/refs/{name}/{rid}.wav'; sf.write(o, y.astype(np.float32), fs, subtype='PCM_16')
        b, a = AC.measure(p), AC.measure(o)
        res[f'{name}/{rid}'] = {'src': p, 'shelf_db': db, 'sr': fs, 'before': {k: b.get(k) for k in K}, 'after': {k: a.get(k) for k in K}}
        print(name, rid, json.dumps(res[f'{name}/{rid}']), flush=True)
os.makedirs(f'{G}/res', exist_ok=True)
json.dump(res, open(f'{G}/res/refs.json', 'w'), indent=1)
print('REFS-DONE', flush=True)
