"""Repair-step check (review 1 must-fix 3): dark leftovers of the old iris rim under the iris, outside the _open mask.
python3 -I rimcheck_him.py <rig dir> [<rig dir> ...]
For each eye source (13 plates + eye half/wide) and each eye: take the 1x opening (alpha > 0.5), bridge notches in its
lower edge under the iris (smallest concave curve over the per-column bottoms, same idea as build_rig_him.fix_bottom),
and count plate pixels inside that bridged area but outside the opening that are dark (luma < 150). Those are exactly
the pixels an upward glance uncovers as a dark dash in the white of the eye."""
import sys, json
import numpy as np
from PIL import Image


def upper_hull(xs, ys):
    h = []
    for p in zip(xs, ys):
        while len(h) >= 2 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) >= 0:
            h.pop()
        h.append(p)
    return np.float32([q[0] for q in h]), np.float32([q[1] for q in h])


def check(RD):
    M = json.load(open(RD + '/rig.json'))
    px0, py0 = M['plate_box'][:2]
    r = M['iris']['r']
    srcs = [(e, f'plates/{e}', M['plates'][e]['iris']) for e in M['plates']]
    srcs += [(f'eye_{e}', f'plates/eye_{e}', M['eyes'][e]['iris']) for e in M['eyes'] if e != 'closed']
    neu = np.asarray(Image.open(RD + '/plates/neutral.png').convert('RGBA')).astype(np.float32)
    res = {}
    for name, base, iris in srcs:
        p = np.asarray(Image.open(RD + '/' + base + '.png').convert('RGBA')).astype(np.float32)
        if name.startswith('eye_'):          # eye-state overlay drawn over the neutral plate
            a = p[..., 3:4] / 255
            p = np.dstack([p[..., :3] * a + neu[..., :3] * (1 - a), neu[..., 3:4]])
        op = np.asarray(Image.open(RD + '/' + base + '_open.png'))[..., 3] > 127
        Y = 0.3 * p[..., 0] + 0.59 * p[..., 1] + 0.11 * p[..., 2]
        for k, c in iris.items():
            cx, cy = c[0] - px0, c[1] - py0
            xs, bots = [], []
            for x in range(int(cx - r - 6), int(cx + r + 7)):
                col = np.where(op[:, x])[0]
                col = col[(col > cy - 2 * r) & (col < cy + 2 * r)]
                if len(col):
                    xs.append(x); bots.append(int(col.max()))
            hx, hy = upper_hull(xs, bots)
            bad = 0
            for x, b in zip(xs, bots):
                nb = int(np.floor(np.interp(x, hx, hy) - 0.5))
                for y in range(b + 1, nb + 1):
                    if (x - cx) ** 2 + (y - cy) ** 2 <= (r + 3) ** 2 and not op[y, x] and Y[y, x] < 150:
                        bad += 1
            res[f'{name}:{k}'] = bad
    return res


for RD in sys.argv[1:]:
    res = check(RD)
    print(RD, 'total', sum(res.values()), {k: v for k, v in res.items() if v})
