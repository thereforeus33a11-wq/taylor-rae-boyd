"""Measure areola and nipple position/size on a bare image near a rough centre.

usage: python3 measure_nipples.py <bare.png> x y [x y ...]
Areola = pixels whose Lab a* exceeds the local skin (annulus 22-34 px) median by > 4 and L not ink.
Nipple = the darkest compact core inside the areola (L below areola median by > 6).
Prints bbox, centre and width/height of each, in the image's own pixels.
"""
import sys
import numpy as np
import cv2


def measure(img_bgr, cx, cy, R=30):
    lab = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2LAB).astype(float)
    L, A = lab[..., 0] * 100 / 255, lab[..., 1] - 128
    H, W = L.shape
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.hypot(xx - cx, yy - cy)
    ann = (d > 22) & (d < 34) & (L > 45)
    a0, L0 = np.median(A[ann]), np.median(L[ann])
    near = d < R
    are = near & (A > a0 + 4) & (L > 40)
    n, lab_cc, st, cen = cv2.connectedComponentsWithStats(are.astype(np.uint8))
    if n < 2:
        return None
    # component closest to the guess
    k = 1 + int(np.argmin([np.hypot(*(cen[i] - [cx, cy])) for i in range(1, n)]))
    am = lab_cc == k
    ys, xs = np.where(am)
    out = dict(areola=dict(x0=int(xs.min()), x1=int(xs.max()), y0=int(ys.min()), y1=int(ys.max()),
                           w=int(xs.max() - xs.min() + 1), h=int(ys.max() - ys.min() + 1),
                           c=(round(float(xs.mean()), 1), round(float(ys.mean()), 1)),
                           L=round(float(np.median(L[am])), 1), a=round(float(np.median(A[am])), 1)),
               skin=dict(L=round(float(L0), 1), a=round(float(a0), 1)))
    Lm = np.median(L[am])
    core = am & (L < Lm - 6)
    if core.sum() > 3:
        n2, l2, st2, c2 = cv2.connectedComponentsWithStats(core.astype(np.uint8))
        k2 = 1 + int(np.argmax(st2[1:, cv2.CC_STAT_AREA]))
        cm = l2 == k2
        ys, xs = np.where(cm)
        out['nipple'] = dict(x0=int(xs.min()), x1=int(xs.max()), y0=int(ys.min()), y1=int(ys.max()),
                             w=int(xs.max() - xs.min() + 1), h=int(ys.max() - ys.min() + 1),
                             c=(round(float(xs.mean()), 1), round(float(ys.mean()), 1)),
                             rgb=tuple(int(v) for v in np.median(img_bgr[cm][:, ::-1], 0)))
    return out


if __name__ == '__main__':
    img = cv2.imread(sys.argv[1])
    vals = list(map(float, sys.argv[2:]))
    for i in range(0, len(vals), 2):
        print(sys.argv[1].split('/')[-1], (vals[i], vals[i + 1]), measure(img, vals[i], vals[i + 1]))
