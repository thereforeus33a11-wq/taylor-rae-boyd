"""Thin pale sliver under the inner slanted edge of a leg opening.
python v5/legsliver.py src dst hmax 'x:y,...'(ink edge, roughly) xa xc   (xa = cuff end where widest, xc = crotch where 0)"""
import sys, numpy as np
from PIL import Image
src, dst, hmax = sys.argv[1], sys.argv[2], float(sys.argv[3])
pts = np.array([list(map(float, p.split(':'))) for p in sys.argv[4].split(',')]); o = np.argsort(pts[:, 0])
xa, xc = float(sys.argv[5]), float(sys.argv[6])
im = np.asarray(Image.open(src).convert('RGB')).astype(np.float32); out = im.copy()
R, G, B = im[..., 0], im[..., 1], im[..., 2]; lum = 0.3 * R + 0.59 * G + 0.11 * B
skin = (R - B > 30) & (R > 110) & (lum > 85)
D = np.array([16, 44, 38], np.float32)
lo, hi = int(min(xa, xc)), int(max(xa, xc))
for x in range(lo, hi + 1):
    s = abs(x - xa) / abs(xc - xa)
    h = hmax * (1 - s) ** 1.3 * np.clip((1 - abs(x - xa) / 1e9) * (abs(x - xa) + 1.5) / 5, 0, 1)
    if h < 0.5: continue
    y = int(np.interp(x, pts[o, 0], pts[o, 1])) - 5
    while not skin[y, x]: y += 1
    lskin = lum[y + 2, x]
    a = np.clip((lum[y - 1, x] - 30) / max(lskin - 30, 1), 0, 1)
    out[y - 1, x] = im[y - 1, x] + D * a
    top = y - 0.5
    for yy in range(y, int(np.ceil(top + h)) + 1):
        if not skin[yy, x]: break
        cov = np.clip(top + h - yy, 0, 1)
        out[yy, x] = im[yy, x] + D * cov
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(dst)
