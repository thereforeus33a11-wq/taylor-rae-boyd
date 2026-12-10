"""frk_targets.py - freckle targets for candidate A run 2: the 85 v14 dots mapped into r1's band (register.py
transforms, as freckles.py --layout v14map computes them) plus extra positions jittered 5-9 px off random mapped
dots, inside the same band, at least 4 px from every other target. The extra positions take other v14 sprites
(freckles.py --layout targets: closest area, never mirrored)."""
import json, os, sys
import numpy as np
RUN = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
d = json.load(open(os.path.join(RUN, 'work', 'frk_clothed_placed.json')))
T = np.array([[t['x'], t['y']] for t in d['dots']])
rng = np.random.default_rng(int(sys.argv[2]) if len(sys.argv) > 2 else 5)
n_extra = int(sys.argv[1]) if len(sys.argv) > 1 else 28
from scipy.spatial import Delaunay
hull = Delaunay(T)
out = [list(p) for p in T]
tries = 0
while len(out) < len(T) + n_extra and tries < 20000:
    tries += 1
    p = T[rng.integers(len(T))] + rng.normal(0, 1, 2) / 1.0 * 0 + (lambda a, r: np.array([np.cos(a), np.sin(a)]) * r)(
        rng.uniform(0, 2 * np.pi), rng.uniform(5, 9))
    if hull.find_simplex(p) < 0:
        continue
    if np.min(np.linalg.norm(np.array(out) - p, axis=1)) < 4.0:
        continue
    out.append(list(p))
json.dump([{'x': float(x), 'y': float(y)} for x, y in out], open(os.path.join(RUN, 'work', 'frk_targets.json'), 'w'))
print('targets', len(out))
