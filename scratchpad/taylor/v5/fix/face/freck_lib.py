import numpy as np, cv2
from util import *
X0, Y0, X1, Y1 = 725, 265, 915, 340
def skin_median(img, win=9):
    sub = img[Y0:Y1, X0:X1]
    L = lum(sub)
    R, G = sub[..., 0], sub[..., 1]
    skin = (G / np.maximum(R, 1) < 0.80) & (R > 150) & (L > 140)
    h, w = L.shape; r = win // 2
    med = sub.copy()
    for y in range(h):
        for x in range(w):
            ys = slice(max(0, y - r), y + r + 1); xs = slice(max(0, x - r), x + r + 1)
            m = skin[ys, xs]
            if m.sum() >= 5: med[y, x] = np.median(sub[ys, xs][m], axis=0)
    return med, skin
def components(img, med):
    sub = img[Y0:Y1, X0:X1]
    L = lum(sub); d = lum(med) - L
    R, G = sub[..., 0], sub[..., 1]
    cand = (d > 12) & (R > 100) & (R < 235) & (L > 50) & (G / np.maximum(R, 1) < 0.75)
    core = (d > 30) & cand
    n, lab = cv2.connectedComponents(cand.astype(np.uint8), connectivity=8)
    comps = {}
    for i in range(1, n):
        ys, xs = np.where(lab == i)
        if not core[ys, xs].any(): continue
        comps[i] = dict(cx=xs.mean() + X0, cy=ys.mean() + Y0, n=len(xs), ys=ys + Y0, xs=xs + X0,
                        bx0=xs.min() + X0, bx1=xs.max() + X0, by0=ys.min() + Y0, by1=ys.max() + Y0)
    return comps, d
