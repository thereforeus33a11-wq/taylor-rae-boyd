"""Pale tan band directly under a red sleeve band.
python v5/armband.py src dst h x0 x1 'x:y,...'  (y = a point inside the red band for that column)"""
import sys, numpy as np
from PIL import Image
src, dst, h = sys.argv[1], sys.argv[2], float(sys.argv[3]); x0, x1 = int(sys.argv[4]), int(sys.argv[5])
pts = np.array([list(map(float, p.split(':'))) for p in sys.argv[6].split(',')]); o = np.argsort(pts[:, 0])
im = np.asarray(Image.open(src).convert('RGB')).astype(np.float32); out = im.copy()
R, G, B = im[..., 0], im[..., 1], im[..., 2]; lum = 0.3 * R + 0.59 * G + 0.11 * B
skin = (R - B > 30) & (R > 110) & (lum > 85) & ~((R > 150) & (G < 90))
D = np.array([16, 44, 38], np.float32)
tops = []
for x in range(x0, x1 + 1):
    y = int(np.interp(x, pts[o, 0], pts[o, 1]))
    n = 0
    while not skin[y, x] and n < 30: y += 1; n += 1
    tops.append(y if n < 30 else np.nan)
tops = np.array(tops, float); X = np.arange(x0, x1 + 1)
ok = ~np.isnan(tops)
# robust smooth: median of 7 then use
t2 = np.interp(X, X[ok], tops[ok])
tm = np.array([np.median(t2[max(0, i - 3):i + 4]) for i in range(len(t2))])
for i, x in enumerate(X):
    y = int(round(tm[i]))
    if not skin[y, x]:
        # nudge down a little if the smoothed top lands on ink
        k = 0
        while not skin[y, x] and k < 3: y += 1; k += 1
        if not skin[y, x]: continue
    lskin = lum[min(y + 2, im.shape[0] - 1), x]
    a = np.clip((lum[y - 1, x] - 30) / max(lskin - 30, 1), 0, 1)
    if not ((R[y - 1, x] > 150) & (G[y - 1, x] < 90)):
        out[y - 1, x] = im[y - 1, x] + D * a
    top = y - 0.5
    for yy in range(y, int(np.ceil(top + h)) + 1):
        if not skin[yy, x]: break
        out[yy, x] = im[yy, x] + D * np.clip(top + h - yy, 0, 1)
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(dst)
