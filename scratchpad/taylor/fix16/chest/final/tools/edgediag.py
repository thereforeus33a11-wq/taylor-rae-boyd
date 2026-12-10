#!/usr/bin/env python3
"""edgediag.py img [ref] - qgate a1/a2 ink edge widths with positions; histogram of wide
edges by 20 px cell (left half)."""
import sys, os
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import cv2
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools'))
import qgate_chest as Q
src = Q.ink_edges.__code__
def ink_edges_pos(rgb, region, ink_max=70.0, min_contrast=60.0, gmin=12.0, half=6.0, step=0.1, tol=0.6):
    x0, y0, x1, y1 = Q.bbox(region, int(half) + 4)
    Y = Q.luma(rgb[y0:y1, x0:x1]); R = region[y0:y1, x0:x1]
    gx = cv2.Sobel(Y, cv2.CV_64F, 1, 0, ksize=3) / 8.0; gy = cv2.Sobel(Y, cv2.CV_64F, 0, 1, ksize=3) / 8.0
    mag = np.hypot(gx, gy); ang = (np.rad2deg(np.arctan2(gy, gx)) + 180.0) % 180.0
    q = np.zeros_like(mag, dtype=np.int8)
    q[(ang >= 22.5) & (ang < 67.5)] = 1; q[(ang >= 67.5) & (ang < 112.5)] = 2; q[(ang >= 112.5) & (ang < 157.5)] = 3
    m = np.pad(mag, 1, mode='edge'); c = m[1:-1, 1:-1]
    nb = {0: (m[1:-1, 2:], m[1:-1, :-2]), 1: (m[2:, 2:], m[:-2, :-2]), 2: (m[2:, 1:-1], m[:-2, 1:-1]), 3: (m[2:, :-2], m[:-2, 2:])}
    keep = np.zeros_like(mag, dtype=bool)
    for k, (a, b) in nb.items():
        sel = q == k; keep |= sel & (c >= a) & (c >= b)
    keep &= (mag >= gmin) & R
    ys, xs = np.nonzero(keep)
    nx = gx[ys, xs] / mag[ys, xs]; ny = gy[ys, xs] / mag[ys, xs]
    t = np.arange(-half, half + step / 2, step); T = len(t); ci = int(round(half / step))
    px = xs[:, None] + t[None, :] * nx[:, None]; py = ys[:, None] + t[None, :] * ny[:, None]
    prof = ndi.map_coordinates(Y, [py.ravel(), px.ravel()], order=1, mode='nearest').reshape(len(ys), T)
    left = prof[:, :ci + 1][:, ::-1]; dl = left[:, 1:] - left[:, :-1]; badl = dl > tol
    nl = np.where(badl.any(1), badl.argmax(1), dl.shape[1])
    right = prof[:, ci:]; dr = right[:, 1:] - right[:, :-1]; badr = dr < -tol
    nr = np.where(badr.any(1), badr.argmax(1), dr.shape[1])
    kL, kR = ci - nl, ci + nr
    idx = np.arange(T)[None, :]; seg = (idx >= kL[:, None]) & (idx <= kR[:, None])
    lo = np.where(seg, prof, np.inf).min(1); hi = np.where(seg, prof, -np.inf).max(1); C = hi - lo
    ok = (lo <= ink_max) & (C >= min_contrast)
    out = []
    for i in np.nonzero(ok)[0]:
        p = np.maximum.accumulate(prof[i, kL[i]:kR[i] + 1]); tt = t[kL[i]:kR[i] + 1]
        l10, l90 = lo[i] + 0.1 * C[i], lo[i] + 0.9 * C[i]
        if p[-1] < l90 or p[0] > l10: continue
        e = np.arange(len(p)) * 1e-9
        out.append((xs[i] + x0, ys[i] + y0, np.interp(l90, p + e, tt) - np.interp(l10, p + e, tt)))
    return np.array(out)
mask = np.asarray(Image.open(Q.DEF_MASK).convert('L')) > 127
region = Q.region_from_mask(mask, 3)
for p in sys.argv[1:]:
    E = ink_edges_pos(Q.load_rgb(p), region)
    print(p, 'n', len(E), 'median %.3f p75 %.3f' % (np.median(E[:, 2]), np.percentile(E[:, 2], 75)))
    wide = E[E[:, 2] > 2.0]
    H = {}
    for x, y, w in wide:
        k = (int(x // 20) * 20, int(y // 20) * 20); H[k] = H.get(k, 0) + 1
    tot = {}
    for x, y, w in E:
        k = (int(x // 20) * 20, int(y // 20) * 20); tot[k] = tot.get(k, 0) + 1
    print('  cells with wide (>2px) edges [x,y]: count/total')
    print('  ' + ' '.join('%s:%d/%d' % (k, v, tot[k]) for k, v in sorted(H.items(), key=lambda kv: -kv[1])[:24]))
