"""Add a second her-anchor clip (the build stage's her_anchor.wav = her own clean speech) as a blind clip."""
import json, random, sys
import numpy as np, soundfile as sf
sys.argv = ['x']
S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
J = f'{S}/voice9/judge'; SR = 24000
w, sr = sf.read(f'{S}/voice9/build_light/anchor/her_anchor.wav', dtype='float32')
assert sr == SR and w.ndim == 1
fr = int(0.02 * SR); n = len(w) // fr
e = 10 * np.log10(np.mean(w[:n * fr].reshape(n, fr) ** 2, 1) + 1e-12); act = e[e > e.max() - 35]
w = w * 10 ** ((-23.0 - 10 * np.log10(np.mean(10 ** (act / 10)))) / 20); pk = np.abs(w).max()
if pk > 0.89: w = w * (0.89 / pk)
key = json.load(open(f'{J}/unblind.json'))
rng = random.Random(77123)
c = 'clip_' + ''.join(rng.choice('ABCDEFGHJKMNPQRSTUVWXYZ23456789') for _ in range(5))
assert c not in key
sf.write(f'{J}/clips/{c}.wav', w, SR, subtype='PCM_16')
key[c] = {'subject': 'anchor_her2|full', 'dur_s': round(len(w) / SR, 2)}
json.dump(key, open(f'{J}/unblind.json', 'w'), indent=1)
json.dump({'seed': 991, 'jobs': [{'clip': c, 'wav': f'{J}/clips/{c}.wav', 'set': 'age'}, {'clip': c, 'wav': f'{J}/clips/{c}.wav', 'set': 'accent'}]},
          open(f'{J}/plan2.json', 'w'), indent=1)
print(c, key[c])
