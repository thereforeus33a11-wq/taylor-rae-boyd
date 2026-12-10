"""s7_chin.py - chin cast shadow at r2's thinner weight (~0.62 of r1's thickness in the middle, full weight where it
meets the neck lines), with a crisp smooth (vector, 1 px AA) lower edge; the freed band is refilled from the neck skin.
Usage: s7_chin.py IN.png OUT.png
"""
import os
import sys

import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dr

X0, X1 = 752, 848


def run(inp, out):
    img = dr.load_rgb(inp)
    Y = dr.luma(img)
    H, W = Y.shape
    xs = np.arange(X0, X1 + 1)
    top = np.full(len(xs), np.nan)
    bot = np.full(len(xs), np.nan)
    for i, x in enumerate(xs):
        col = Y[380:450, x] < 90
        # the run that contains the chin band: the lowest dark run that starts below the jaw (y >= 385)
        runs = []
        y = 0
        while y < len(col):
            if col[y]:
                s = y
                while y < len(col) and col[y]:
                    y += 1
                runs.append((s + 380, y - 1 + 380))
            y += 1
        runs = [r for r in runs if r[1] - r[0] >= 4]
        if runs:
            r = max(runs, key=lambda r: r[1] - r[0])
            top[i], bot[i] = r
    ok = ~np.isnan(top)
    top = np.interp(xs, xs[ok], top[ok])
    bot = np.interp(xs, xs[ok], bot[ok])
    shade = np.median(img[(Y < 40) & (np.abs(np.arange(H)[:, None] - 415) < 8) & (np.abs(np.arange(W)[None, :] - 800) < 20)], 0)
    ts = ndi.gaussian_filter1d(top, 1.0, mode='nearest')
    T = lambda x: float(np.interp(x, xs, ts))
    B = lambda x: float(np.interp(x, xs, bot))
    # new lower edge (r2 weight): ~11 px at the chin point, ~9 px on the sides, full weight into the neck lines
    ctrl = [(X0, B(X0) + 0.5), (760, T(760) + 11.5), (772, T(772) + 9.2), (786, T(786) + 9.6), (800, T(800) + 11.2),
            (814, T(814) + 9.6), (828, T(828) + 9.2), (840, T(840) + 11.5), (X1, B(X1) + 0.5)]
    lower = dr.resample(dr.catmull(ctrl, step=0.25), 0.3)
    upper = np.stack([xs.astype(float), ts + 1.5], 1)
    poly = np.vstack([upper, lower[::-1]])
    a_sh = dr.poly_alpha(poly, ss=6, sigma=0.3)
    # clear the old band below the new edge, refill from the neck skin
    yy = np.arange(H)[:, None].astype(np.float64)
    lowf = np.full(W, 1e9)
    lowf[X0:X1 + 1] = np.interp(np.arange(X0, X1 + 1), lower[:, 0], lower[:, 1])
    botf = np.full(W, -1.0)
    botf[X0:X1 + 1] = bot
    hole = (yy > lowf[None, :] - 1.0) & (yy <= botf[None, :] + 2) & (Y < 200)
    hole[:, :X0 + 3] = False
    hole[:, X1 - 2:] = False
    known = (yy > botf[None, :] + 2) & (yy < botf[None, :] + 16) & (Y > 90)
    filled = dr.fill_from(img, hole, known & ~hole)
    res = dr.over(filled.copy(), a_sh, shade)
    dr.save_rgb(out, res)
    return res


if __name__ == '__main__':
    run(sys.argv[1], sys.argv[2])
