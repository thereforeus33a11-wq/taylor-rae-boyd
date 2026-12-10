"""PLAN13 11.6 gate-1 fix, done once: formant x1.03 (pitch unchanged) on each packed line of a voice that failed gate 1
(WORLD, c13.world_shift st=0), re-levelled exactly as pick13's pack (-20 LUFS, peak <= -1 dBFS), new halves and montage.
Usage: fix103.py VOICE [...] -> build/<VOICE>_f103/ ; res/cands_fix.json (same partners) for g1_13 with 3 new seeds."""
import json, os, sys
sys.path.insert(0, '/workspace/taylor/voice13/tools')
from c13 import *
import numpy as np, soundfile as sf, pyloudnorm as pyln
C = json.load(open(f'{V13}/res/cands_pod.json')); out = {}
for v in sys.argv[1:]:
    od = f'{BUILD}/{v}_f103'; os.makedirs(od, exist_ok=True); m = pyln.Meter(24000); mont = []; hv = {0: [], 1: []}
    for i in range(10):
        x, sr = sf.read(f'{BUILD}/{v}/l{i}.wav', dtype='float64'); assert sr == 24000
        y = world_shift(x, sr, 0.0, 1.03); g = -20.0 - m.integrated_loudness(y); y = y * 10 ** (g / 20)
        pk = float(np.abs(y).max()); y = (y * (0.891 / pk) if pk > 0.891 else y).astype(np.float32)
        sf.write(f'{od}/l{i}.wav', y, 24000, subtype='PCM_16'); gap = np.zeros(int(0.6 * 24000), np.float32)
        mont += [y, gap]; hv[0 if i < 5 else 1] += [y, gap]
    sf.write(f'{od}/montage_all10.wav', np.concatenate(mont[:-1]), 24000, subtype='PCM_16')
    sf.write(f'{od}/half_1to5.wav', np.concatenate(hv[0][:-1]), 24000, subtype='PCM_16')
    sf.write(f'{od}/half_6to10.wav', np.concatenate(hv[1][:-1]), 24000, subtype='PCM_16')
    pj = json.load(open(f'{BUILD}/{v}/pick.json')); pj['g1_fix'] = 'formant x1.03 on each packed line (pitch unchanged), once, PLAN13 11.6'
    json.dump(pj, open(f'{od}/pick.json', 'w'), indent=1, ensure_ascii=False)
    out[f'{v}_f103'] = {'files': [f'{od}/l{i}.wav' for i in range(10)], 'partners': C[v]['partners']}
    print('FIX103', v, flush=True)
json.dump(out, open(f'{RES}/cands_fix.json', 'w'), indent=1)
