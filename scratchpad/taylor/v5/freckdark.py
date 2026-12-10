"""Darken existing face freckles toward the originals' dark brown.
python v5/freckdark.py src dst x0 y0 x1 y1 [dref] [gain]"""
import sys, numpy as np, cv2
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]; x0, y0, x1, y1 = map(int, sys.argv[3:7])
dref = float(sys.argv[7]) if len(sys.argv) > 7 else 22; gain = float(sys.argv[8]) if len(sys.argv) > 8 else 0.85
im = np.asarray(Image.open(src).convert('RGB')).astype(np.float32); out = im.copy()
c = im[y0:y1, x0:x1]
bg = cv2.medianBlur(np.clip(c, 0, 255).astype(np.uint8), 9).astype(np.float32)
lum = lambda a: 0.3 * a[..., 0] + 0.59 * a[..., 1] + 0.11 * a[..., 2]
L, LB = lum(c), lum(bg)
d = LB - L
skinbg = (bg[..., 0] - bg[..., 2] > 30) & (LB > 100)
ink = cv2.dilate((L < 75).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
cand = (d > 5) & skinbg & ~ink
n, lab, st, _ = cv2.connectedComponentsWithStats(cand.astype(np.uint8), 8)
keep = np.zeros_like(cand)
for i in range(1, n):
    x, y, w, h, a = st[i]
    if a <= 30 and max(w, h) <= 7 and max(w, h) / max(1, min(w, h)) < 3: keep |= lab == i
T = np.array([0x6A, 0x3A, 0x30], np.float32)
al = (np.clip(d / dref, 0, 1) ** 0.7 * gain)[..., None] * keep[..., None]
c2 = c * (1 - al) + T * al
out[y0:y1, x0:x1] = c2
print('dots', n - 1, 'kept px', int(keep.sum()))
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(dst)
