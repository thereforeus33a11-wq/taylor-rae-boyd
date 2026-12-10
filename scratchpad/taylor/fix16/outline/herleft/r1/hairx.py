"""hair exclusion polygon right of the arm-back / shoulder line (from the bare image's line positions)"""
import numpy as np
import sys
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/tools')
from common import luma, poly_mask


def hair_poly(img_bare, shape):
    L = luma(img_bare)
    pts = []
    for y in range(452, 912, 2):
        row = L[y, 905:1010]
        xs = np.nonzero(row < 60)[0]
        if not len(xs):
            continue
        st = xs[0]
        e = st
        for x in xs[1:]:
            if x != e + 1:
                break
            e = x
        pts.append((905 + e + 1.6, y))
    P = [(x, y) for x, y in pts] + [(1135, 911), (1135, 440), (pts[0][0], 440)]
    return poly_mask(shape, np.array(P, float))
