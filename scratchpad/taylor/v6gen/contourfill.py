"""Erase an object lying across a contour by interpolating along lines parallel to the contour.
python contourfill.py src dst x0 y0 x1 y1 cx0 cx1 'yA0:yA1,yB0:yB1' maskmode
mask = beige band-aid pixels (and their outline) in the box, dilated."""
import sys, numpy as np, cv2
from PIL import Image
src, dst = sys.argv[1:3]; x0, y0, x1, y1, cx0, cx1 = map(int, sys.argv[3:9])
spans = [tuple(map(int, s.split(':'))) for s in sys.argv[9].split(',')]
a = np.asarray(Image.open(src).convert('RGB')).astype(np.float32); out = a.copy()
R, G, B = a[..., 0], a[..., 1], a[..., 2]; L = 0.3 * R + 0.59 * G + 0.11 * B
# contour centre per row from known rows (dark run in [cx0,cx1])
ys, xs = [], []
for (s, e) in spans:
    for y in range(s, e + 1):
        row = L[y, cx0:cx1 + 1]; d = np.where(row < 70)[0]
        if len(d): ys.append(y); xs.append(cx0 + d[:6].mean() if False else cx0 + d[0] + 1.0)
p = np.polyfit(ys, xs, 2); c = lambda y: np.polyval(p, y)
print('contour fit', p, 'c(y0)=%.1f c(y1)=%.1f' % (c(y0), c(y1)))
# band-aid mask
box = np.zeros(L.shape, bool); box[y0:y1 + 1, x0:x1 + 1] = True
beige = box & (R > 150) & (G / np.maximum(R, 1) > 0.78) & (B / np.maximum(R, 1) > 0.62)
n, lab, st, _ = cv2.connectedComponentsWithStats(beige.astype(np.uint8))
big = np.zeros_like(beige)
for i in range(1, n):
    if st[i, cv2.CC_STAT_AREA] > 150: big |= lab == i
mask = cv2.dilate(big.astype(np.uint8), np.ones((3, 3), np.uint8), iterations=3).astype(bool) & box
print('mask px', mask.sum())
H, W = L.shape
yy, xx = np.where(mask)
for y, x in zip(yy, xx):
    d = x - c(y)
    vals = []
    for sgn in (-1, 1):
        k = 1
        while k < 200:
            y2 = y + sgn * k; x2 = c(y2) + d
            xi = int(np.floor(x2)); f = x2 - xi
            if not mask[y2, xi] and not mask[y2, xi + 1]:
                v = a[y2, xi] * (1 - f) + a[y2, xi + 1] * f; vals.append((k, v)); break
            k += 1
    if len(vals) == 2:
        (ka, va), (kb, vb) = vals; out[y, x] = (va * kb + vb * ka) / (ka + kb)
    elif vals: out[y, x] = vals[0][1]
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(dst)
