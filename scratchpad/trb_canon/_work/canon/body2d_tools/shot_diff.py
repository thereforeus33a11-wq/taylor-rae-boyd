"""shot_diff.py: the frames measure_app.mjs wrote, the layered build against the current app, pose by pose.

    python3 shot_diff.py --shots B2/shots

For each pose with both new_<pose>.frame.png and old_<pose>.frame.png (and the .page.png screenshots): the largest
difference in any channel, the pixels off by 1, by 2 or more and by more than 8, and a heat map
(diff_<pose>.png: black = equal, grey = 1, yellow = 2..8, red = more, over a dimmed copy of the old frame).
Writes diff.json next to the shots.
"""
import argparse
import json
import os

import numpy as np
from PIL import Image


def load(p):
    return np.asarray(Image.open(p).convert('RGB'), dtype=np.int16)


def stats(a, b):
    d = np.abs(a - b).max(axis=2)
    return d, {'max': int(d.max()), 'px1': int((d == 1).sum()), 'px2plus': int((d >= 2).sum()), 'px9plus': int((d > 8).sum()),
               'pixels': int(d.size)}


def heat(old, d):
    base = (old.astype(np.float32) * 0.25).astype(np.uint8)
    out = base.copy()
    out[d == 1] = (110, 110, 110)
    out[(d >= 2) & (d <= 8)] = (255, 210, 0)
    out[d > 8] = (255, 30, 30)
    return Image.fromarray(out)


def bbox(d, t):
    ys, xs = np.nonzero(d >= t)
    if not len(xs):
        return None
    return [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--shots', required=True)
    a = ap.parse_args()
    res = {}
    names = sorted(f[4:-10] for f in os.listdir(a.shots) if f.startswith('new_') and f.endswith('.frame.png'))
    for n in names:
        r = {}
        for kind in ('frame', 'page'):
            pn, po = os.path.join(a.shots, f'new_{n}.{kind}.png'), os.path.join(a.shots, f'old_{n}.{kind}.png')
            if not (os.path.exists(pn) and os.path.exists(po)):
                continue
            A, B = load(pn), load(po)
            if A.shape != B.shape:
                r[kind] = {'shape': [list(A.shape), list(B.shape)]}
                continue
            d, s = stats(A, B)
            s['bbox2plus'] = bbox(d, 2)
            r[kind] = s
            if kind == 'frame':
                heat(B.astype(np.uint8), d).save(os.path.join(a.shots, f'diff_{n}.png'))
        res[n] = r
        print(n, json.dumps(r))
    with open(os.path.join(a.shots, 'diff.json'), 'w') as f:
        json.dump(res, f, indent=1)


if __name__ == '__main__':
    main()
