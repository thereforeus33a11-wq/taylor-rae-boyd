"""fieldstats.py field.npz - Jacobian of the backward field over non-background source content."""
import sys, os
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from common import *


def stats(path, boxes=None):
    f = np.load(path); B = f['back']; x0, y0, x1, y1 = CROP
    dsx = 1 + np.gradient(B[..., 0], axis=1); dsy = 1 + np.gradient(B[..., 1], axis=0)
    dxy = np.gradient(B[..., 0], axis=0); dyx = np.gradient(B[..., 1], axis=1)
    J = dsx * dsy - dxy * dyx
    a = load(V14B)[y0:y1, x0:x1]
    H, W = J.shape
    gy, gx = np.mgrid[0:H, 0:W]
    sx = np.clip(np.round(gx + B[..., 0]).astype(int), 0, W - 1); sy = np.clip(np.round(gy + B[..., 1]).astype(int), 0, H - 1)
    bg = np.abs(a - 201.4).max(-1) <= 7
    M = mask()[y0:y1, x0:x1]
    hair = M & ~bg[sy, sx]
    out = {}
    for name, (bx0, by0, bx1, by1) in (boxes or {}).items():
        m = np.zeros_like(hair); m[by0 - y0:by1 - y0, bx0 - x0:bx1 - x0] = True
        m &= hair
        sc = 1 / dsx[m]
        out[name] = dict(J_min=round(float(J[m].min()), 3), J_max=round(float(J[m].max()), 3),
                         hscale_min=round(float(sc.min()), 3), hscale_max=round(float(sc.max()), 3),
                         hscale_p5=round(float(np.percentile(sc, 5)), 3), hscale_p95=round(float(np.percentile(sc, 95)), 3))
    return out


BOXES = dict(Lhair=(640, 170, 705, 330), Rhair=(895, 160, 1000, 420), Rcheek=(840, 290, 895, 360),
             crown=(660, 40, 960, 170), lowface=(740, 330, 860, 420))

if __name__ == '__main__':
    for p in sys.argv[1:]:
        print(p)
        for k, v in stats(p, BOXES).items():
            print('  ', k, v)
