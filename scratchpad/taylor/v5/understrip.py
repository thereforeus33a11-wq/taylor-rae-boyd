"""Pale underbust tan strip under the crop-top hem from explicit hem-bottom points.
python v5/understrip.py src dst hmax 'x:y,x:y,...' xl xc xr"""
import sys, numpy as np
from PIL import Image
src, dst, hmax = sys.argv[1], sys.argv[2], float(sys.argv[3])
pts = np.array([list(map(float, p.split(':'))) for p in sys.argv[4].split(',')])
xl, xc, xr = map(float, sys.argv[5:8])
im = np.asarray(Image.open(src).convert('RGB')).astype(np.float32); out = im.copy()
R, G, B = im[..., 0], im[..., 1], im[..., 2]; lum = 0.3 * R + 0.59 * G + 0.11 * B
skin = (R - B > 30) & (R > 110) & (lum > 85) & ~((G < 90) & (R > G + 50))
D = np.array([16, 44, 38], np.float32)
o = np.argsort(pts[:, 0]); px, py = pts[o, 0], pts[o, 1]
for x in range(int(xl), int(xr) + 1):
    y0 = np.interp(x, px, py)
    side = (x - xl) / (xc - xl) if x < xc else (xr - x) / (xr - xc)
    h = hmax * np.clip(1 - side, 0, 1) ** 0.8 * np.clip(side * 5, 0, 1)
    if h < 0.6: continue
    for y in range(int(np.floor(y0)) - 1, int(np.ceil(y0 + h)) + 1):
        if not skin[y, x]:
            if lum[y, x] < 85 and y > y0 + 1: break
            continue
        cov = np.clip(y0 + h - y, 0, 1) * np.clip(y + 1 - y0, 0, 1)
        out[y, x] = im[y, x] + D * cov
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(dst)
