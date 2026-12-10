"""Where are the wide ink edges? Same algorithm as qgate a1/a2, with positions."""
import sys, numpy as np, cv2
sys.path.insert(0, '../tools')
import qgate_chest as q
from scipy import ndimage as ndi
from geomC import *
cand = load(sys.argv[1]); M = allowed(); region = ndi.binary_dilation(M, iterations=3)
# monkeypatch: re-run ink_edges internals to keep positions
def edges_pos(rgb, region, ink_max=70.0, min_contrast=60.0, gmin=12.0, half=6.0, step=0.1, tol=0.6):
    x0, y0, x1, y1 = q.bbox(region, int(half) + 4)
    Y = q.luma(rgb[y0:y1, x0:x1]); R = region[y0:y1, x0:x1]
    gx = cv2.Sobel(Y, cv2.CV_64F, 1, 0, ksize=3) / 8.0; gy = cv2.Sobel(Y, cv2.CV_64F, 0, 1, ksize=3) / 8.0
    mag = np.hypot(gx, gy); ang = (np.rad2deg(np.arctan2(gy, gx)) + 180.0) % 180.0
    qq = np.zeros_like(mag, dtype=np.int8)
    qq[(ang >= 22.5) & (ang < 67.5)] = 1; qq[(ang >= 67.5) & (ang < 112.5)] = 2; qq[(ang >= 112.5) & (ang < 157.5)] = 3
    m = np.pad(mag, 1, mode='edge'); c = m[1:-1, 1:-1]
    nb = {0: (m[1:-1, 2:], m[1:-1, :-2]), 1: (m[2:, 2:], m[:-2, :-2]), 2: (m[2:, 1:-1], m[:-2, 1:-1]), 3: (m[2:, :-2], m[:-2, 2:])}
    keep = np.zeros_like(mag, dtype=bool)
    for k, (a, b) in nb.items():
        sel = qq == k; keep |= sel & (c >= a) & (c >= b)
    keep &= (mag >= gmin) & R
    ys, xs = np.nonzero(keep)
    nx = gx[ys, xs] / mag[ys, xs]; ny = gy[ys, xs] / mag[ys, xs]
    t = np.arange(-half, half + step / 2, step); T_ = len(t); ci = int(round(half / step))
    px = xs[:, None] + t[None, :] * nx[:, None]; py = ys[:, None] + t[None, :] * ny[:, None]
    prof = ndi.map_coordinates(Y, [py.ravel(), px.ravel()], order=1, mode='nearest').reshape(len(ys), T_)
    left = prof[:, :ci + 1][:, ::-1]; dl = left[:, 1:] - left[:, :-1]; badl = dl > tol
    nl = np.where(badl.any(1), badl.argmax(1), dl.shape[1])
    right = prof[:, ci:]; dr = right[:, 1:] - right[:, :-1]; badr = dr < -tol
    nr = np.where(badr.any(1), badr.argmax(1), dr.shape[1])
    kL, kR = ci - nl, ci + nr; idx = np.arange(T_)[None, :]
    seg = (idx >= kL[:, None]) & (idx <= kR[:, None])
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
E = edges_pos(cand, region)
print('n', len(E), 'median %.3f p75 %.3f' % (np.median(E[:, 2]), np.percentile(E[:, 2], 75)))
wide = E[E[:, 2] > 2.0]
# cluster by 20px cells
cells = {}
for x, y, w in wide:
    k = (int(x // 20) * 20, int(y // 20) * 20); cells[k] = cells.get(k, 0) + 1
for k, v in sorted(cells.items(), key=lambda kv: -kv[1])[:25]: print(k, v)
np.save(sys.argv[2] if len(sys.argv) > 2 else 'work/edges.npy', E)
