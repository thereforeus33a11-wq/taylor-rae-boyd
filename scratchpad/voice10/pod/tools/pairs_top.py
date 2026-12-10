"""Top stranger pairs by full-centroid cosine (ECAPA, WavLM) from people_v10.json + emb_cache.npz."""
import json, os, sys
import numpy as np
D = '/workspace/taylor/voice10/strangers'
P = json.load(open(f'{D}/people_v10.json'))
z = np.load(f'{D}/emb_cache.npz'); idx = {str(k).rsplit('|', 1)[0]: i for i, k in enumerate(z['keys'])}
C = {}
for M in ('ecapa', 'wavlm'):
    for s, ps in P.items():
        v = z[M][[idx[p] for p in ps]].mean(0); C[(M, s)] = v / np.linalg.norm(v)
S = [s for s in P if s != 'HER']
for M in ('ecapa', 'wavlm'):
    pr = sorted(((float(C[(M, a)] @ C[(M, b)]), a, b) for i, a in enumerate(S) for b in S[i + 1:]), reverse=True)[:12]
    print(M); [print(' ', round(v, 4), a, b) for v, a, b in pr]
