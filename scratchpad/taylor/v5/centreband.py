"""Continue the pale waistband tan strip through the centre, under/behind the tuft hairs.
python v5/centreband.py src dst ywfile x0 x1 hc hl hr"""
import sys, numpy as np
from PIL import Image
src, dst, ywf = sys.argv[1:4]; x0, x1 = int(sys.argv[4]), int(sys.argv[5]); hc, hl, hr = map(float, sys.argv[6:9])
a = np.asarray(Image.open(src).convert('RGB')).astype(np.float32); out = a.copy()
X, yw = np.load(ywf)
R, G, B = a[..., 0], a[..., 1], a[..., 2]; L = 0.3 * R + 0.59 * G + 0.11 * B; gr = G / np.maximum(R, 1)
skin = (R - B > 30) & (R > 110) & (L > 80) & (gr < 0.8)
hair = (gr > 0.8) & (R > 140)
D = np.array([16, 44, 38], np.float32)
n = 0
for x in range(x0, x1 + 1):
    h = hc + (hl - hc) * np.clip((x0 + 25 - x) / 25, 0, 1) + (hr - hc) * np.clip((x - (x1 - 25)) / 25, 0, 1)
    y = int(np.interp(x, X, yw)) + 6
    # climb from inside the waistband to the first non-denim/non-ink pixel = skin bottom edge
    k = 0
    while k < 25 and not (skin[y, x] or hair[y, x]): y -= 1; k += 1
    if k >= 25: continue
    ybot = y + 0.5
    # anti-aliased pixel just below (between ink and skin)
    lb = L[y + 1, x]
    if 60 < lb < 150 and not hair[y + 1, x] and R[y + 1, x] > B[y + 1, x]:
        out[y + 1, x] = a[y + 1, x] + D * np.clip((lb - 40) / 120, 0, 1)
    for yy in range(y, int(np.floor(ybot - h)) - 1, -1):
        cov = np.clip(yy + 1 - (ybot - h), 0, 1)
        if cov <= 0: break
        if hair[yy, x] or not skin[yy, x]: continue
        if gr[yy, x] > 0.76: continue          # already pale (existing wedge)
        out[yy, x] = a[yy, x] + D * cov; n += 1
print('px', n)
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(dst)
