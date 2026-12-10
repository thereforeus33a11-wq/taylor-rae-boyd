"""Landmark measurements for RULES_V15 on the v14 images (read-only on the inputs).

usage: python3 measure_v14.py
Prints, per view, the clothed garment edges (denim top/bottom per column, red trim bottoms) and the bare
tan lines (pale-run ends per column), as y and as height above the bare sole (h = sole - y).
"""
import numpy as np
from PIL import Image
from probe import classes, crown_sole, runs

# frozen v15 inputs (copies of the clean v14 images; see RULES_V15.md section 1)
S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/inputs'
FILES = {v: (f'{v}/clothed_v14clean.png', f'{v}/bare_v14clean.png') for v in ('front', 'back', 'herleft', 'herright')}


def ld(p):
    return np.asarray(Image.open(S + '/' + p).convert('RGB')).astype(float)


def denim(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    return (b > r + 15) & (b > g) & (r < 150)


def red(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    return (r > 140) & (g < 90) & (b < 90) & (r - g > 80)


def col_runs(mask, x, y0, y1, minlen=3):
    return runs(mask[y0:y1, x], y0, minlen)


def report(view, xs, y0, y1):
    c, b = (ld(p) for p in FILES[view])
    pale, tan, ink, fg = classes(b)
    _, sole = crown_sole(fg)
    dc = denim(c)
    rc = red(c)
    print(f'== {view} bare sole {sole}')
    for x in xs:
        dr = col_runs(dc, x, y0, y1, 4)
        pr = col_runs(pale, x, y0, y1, 4)
        rr = col_runs(rc, x, 450, 760, 2)
        print(f' x {x}: denim {dr} | pale {pr} | red {rr}')
    return sole


if __name__ == '__main__':
    import sys
    v = sys.argv[1]
    xs = [int(t) for t in sys.argv[2].split(',')]
    report(v, xs, int(sys.argv[3]), int(sys.argv[4]))
