"""her-right hair exclusion polygon: everything LEFT of the arm-back / shoulder line (rows 452-912), found as the first
dark run scanning leftwards from x 758 on the bare image (the arm's back outline)."""
import sys
import numpy as np
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/tools')
from common import luma, poly_mask


def hair_pts(img_bare, xr=758, xl=653, y0=452, y1=912, step=2):
    L = luma(img_bare)
    pts = []
    for y in range(y0, y1, step):
        row = L[y, xl:xr][::-1]
        xs = np.nonzero(row < 60)[0]
        if not len(xs):
            continue
        st = xs[0]
        e = st
        for x in xs[1:]:
            if x != e + 1:
                break
            e = x
        pts.append((xr - 1 - e + 0.4, y))
    return pts


def hair_poly(img_bare, shape):
    pts = hair_pts(img_bare)
    P = [(x, y) for x, y in pts] + [(528, pts[-1][1]), (528, 440), (pts[0][0], 440)]
    return poly_mask(shape, np.array(P, float))
