"""Make the r6 reference set: MX6 refs (24 kHz) + zero-phase high shelf (flat12.shelf, +6 dB, 3->6 kHz); peak guard 0.95.
Also reports the 4-8 kHz band (rel. 0-4 kHz, voiced, acoustics12) before/after. help venv: run12.sh help -I build_nat/scripts/bn_refs.py"""
import json, os, sys
sys.path.insert(0, '/workspace/taylor/voice12/build_nat/scripts')
from bn12 import *
import numpy as np, soundfile as sf
from flat12 import shelf
import acoustics12 as AC
src = REFSETS['r0']; dst = REFSETS['r6']; os.makedirs(dst, exist_ok=True)
rids = sorted(set(PERF_G.values()))
out = {'shelf': SHELF, 'refs': {}}
for rid in rids:
    x, fs = sf.read(f'{src}/{rid}.wav', dtype='float64')
    y = shelf(x, fs, SHELF['gain_db'], SHELF['f_lo'], SHELF['f_hi'])
    sf.write(f'{dst}/{rid}.wav', y.astype(np.float32), fs, subtype='PCM_16')
    a, b = AC.measure(f'{src}/{rid}.wav'), AC.measure(f'{dst}/{rid}.wav')
    out['refs'][rid] = {'sr': fs, 'hiband_before': a.get('hiband_4_8k_rel_0_4k_db_voiced'), 'hiband_after': b.get('hiband_4_8k_rel_0_4k_db_voiced'),
                        'f0_before': a.get('f0_median_hz'), 'f0_after': b.get('f0_median_hz')}
    print('REF', rid, json.dumps(out['refs'][rid]), flush=True)
os.makedirs(f'{BN}/res', exist_ok=True)
json.dump(out, open(f'{BN}/res/refs_r6.json', 'w'), indent=1)
print('REFS-DONE', flush=True)
