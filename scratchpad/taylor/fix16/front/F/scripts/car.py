"""car.py - content-aware redistribution of the hair-band warp (F, step 1c).

The thin-plate field moves the hair silhouette to its target while the face band stays
rigid. The hair between them then stretches (image-left) or squeezes (image-right).
A smooth field spreads that evenly, so ink strand lines get wider or packed.

Here, row by row, the field's source path across the hair band is kept (same end
points, same source curve), but the output pixels are re-spaced along it:
  dx/ds = 1 + c * flat(s)
where flat(s) is 1 on flat hair fill (beige, the pale rim) and 0 on ink lines and
edges in v14. So ink lines keep their width and the flat fill takes the change.
c is solved per row so the end points do not move. Nothing is generated: the
pixels are still v14's own, resampled once at 4x by warp.py.
"""
import numpy as np
import cv2
from scipy import ndimage as ndi

from common import CROP, luma


def flatness(src_crop, g0=22.0, floor=4.0):
    """1 = flat fill, 0 = ink line / edge (v14 source crop, float RGB)."""
    G = np.zeros(src_crop.shape[:2])
    for k in range(3):
        c = src_crop[..., k].astype(np.float32)
        gx = cv2.Sobel(c, cv2.CV_32F, 1, 0, ksize=3) / 4.0
        gy = cv2.Sobel(c, cv2.CV_32F, 0, 1, ksize=3) / 4.0
        G = np.maximum(G, np.hypot(gx, gy))
    d = np.clip((G - floor) / g0, 0, 1)
    d = ndi.maximum_filter(d, size=3)
    d = ndi.gaussian_filter(d, (1.5, 0.7))
    return 1.0 - np.clip(d, 0, 1)


def _bilin(a, x, y):
    return ndi.map_coordinates(a, [y, x], order=1, mode='nearest')


CMAX = 1.2          # flat fill may stretch to 2.2x at most; the rest is spread evenly


def redistribute(B, flat, rows, side, outer_src, inner_out, band=8.0, cmin=-0.62, fade=10, log=None):
    """B: backward field over CROP (crop-relative x, image y). Modified in place.
    rows: (y0, y1) output rows. side: 'L' or 'R'.
    outer_src(ys) -> v14 outer-ink x (image coords) at source row ys.
    inner_out(y) -> output x (image coords) where the band ends inside (rigid face side)."""
    x0c = CROP[0]
    H, W = B.shape[:2]
    xs_all = np.arange(W, dtype=np.float64)
    for y in range(rows[0], rows[1] + 1):
        wy = min(1.0, (y - rows[0]) / float(fade), (rows[1] - y) / float(fade))
        if wy <= 0:
            continue
        wy = wy * wy * (3 - 2 * wy)
        sx = xs_all + B[y, :, 0] + x0c            # source x, image coords
        sy = y + B[y, :, 1]
        tx = xs_all + x0c
        ink = np.array([outer_src(v) for v in sy])
        g = sx - (ink + (band if side == 'L' else -band))
        # outline end: the output x where the source path crosses the outline band edge
        xin = inner_out(y)
        if side == 'L':
            cand = np.nonzero((g[:-1] < 0) & (g[1:] >= 0) & (tx[:-1] < xin))[0]
            if not len(cand):
                continue
            j = cand[-1]
            xa = tx[j] + (-g[j]) / (g[j + 1] - g[j])
            i0, i1 = int(np.ceil(xa)), int(np.floor(xin))
        else:
            cand = np.nonzero((g[:-1] < 0) & (g[1:] >= 0) & (tx[1:] > xin))[0]
            if not len(cand):
                continue
            j = cand[0]
            xa = tx[j] + (-g[j]) / (g[j + 1] - g[j])
            i0, i1 = int(np.ceil(xin)), int(np.floor(xa))
        if i1 - i0 < 6:
            continue
        ii = np.arange(i0, i1 + 1) - x0c
        S, SY = sx[ii], sy[ii]
        if np.any(np.diff(S) <= 0):
            continue
        sa, sb = S[0], S[-1]
        n = int(max(8, (sb - sa) * 4))
        s = np.linspace(sa, sb, n + 1)
        syv = np.interp(s, S, SY)
        f = _bilin(flat, s - x0c, syv - CROP[1])
        ds = s[1] - s[0]
        F = np.sum(0.5 * (f[1:] + f[:-1])) * ds
        L_out, L_src = float(i1 - i0), float(sb - sa)
        c = (L_out - L_src) / max(F, 1e-6)
        k = 1.0
        if c < cmin:
            c = cmin
        if c > CMAX:
            c = CMAX
        dxds = 1.0 + c * f
        X = np.concatenate([[0.0], np.cumsum(0.5 * (dxds[1:] + dxds[:-1]) * ds)])
        k = L_out / X[-1]
        X = i0 + X * k
        xo = np.arange(i0, i1 + 1, dtype=np.float64)
        s_new = np.interp(xo, X, s)
        sy_new = np.interp(s_new, s, syv)
        bx_new = s_new - xo
        by_new = sy_new - y
        B[y, ii, 0] = (1 - wy) * B[y, ii, 0] + wy * bx_new
        B[y, ii, 1] = (1 - wy) * B[y, ii, 1] + wy * by_new
        if log is not None and y % 10 == 0:
            log.append(dict(y=y, side=side, seg=[i0, i1], src=[round(sa, 1), round(sb, 1)], c=round(c, 3), k=round(k, 3),
                            ratio=round(L_out / L_src, 3)))
    return B


def invert(B, F0, iters=12):
    """Forward field F (source -> target displacement) from a backward field B by fixed-point
    iteration F(s) = -B(s + F(s)), started at the thin-plate forward field F0."""
    H, W = B.shape[:2]
    gy, gx = np.mgrid[0:H, 0:W].astype(np.float64)
    F = F0.copy()
    for _ in range(iters):
        qx, qy = gx + F[..., 0], gy + F[..., 1]
        F = -np.stack([ndi.map_coordinates(B[..., k], [qy, qx], order=1, mode='nearest') for k in range(2)], -1)
    return F
