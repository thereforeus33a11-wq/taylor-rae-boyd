"""Embed 24 clips (>= 2.5 s) of each extra GLOBE woman in /workspace/taylor/voice7/judge/globe2 -> res/emb_extra.npz."""
import glob, json, os, sys
import numpy as np
sys.path.insert(0, '/workspace/taylor/voice7/build/pod')
from svemb import embed
ROOT = '/workspace/taylor/voice7/judge'
paths = []
for d in sorted(glob.glob(f'{ROOT}/globe2/S_*')):
    meta = json.load(open(f'{d}/meta.json'))
    ok = [c for c in meta['clips'] if c['duration'] >= 2.5 and os.path.exists(f"{d}/{c['file']}")]
    ok.sort(key=lambda c: (c['shard'], c['row']))
    step = max(1, len(ok) // 24)
    paths += [f"{d}/{c['file']}" for c in ok[::step][:24]]
print('clips', len(paths), flush=True)
E = [embed(p) for p in paths]
np.savez(f'{ROOT}/res/emb_extra.npz', paths=np.array(paths), ecapa=np.stack([e['ecapa'] for e in E]), wavlm=np.stack([e['wavlm'] for e in E]))
print('EXTRA-DONE', flush=True)
