"""Find skin-hued blobs enclosed by hair and fill them with surrounding hair colour.
python v5/hairblob.py src dst [apply]"""
import sys, numpy as np, cv2
from PIL import Image
a = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32)
R, G, B = a[..., 0], a[..., 1], a[..., 2]; L = 0.3 * R + 0.59 * G + 0.11 * B; gr = G / np.maximum(R, 1)
skin = (R - B > 35) & (R > 110) & (gr < 0.76) & (L > 80)
hair = (gr > 0.8) & (R > 140) & (R - B > 20)
n, lab, st, cen = cv2.connectedComponentsWithStats(skin.astype(np.uint8), 8)
fix = np.zeros(skin.shape, bool)
for i in range(1, n):
    x, y, w, h, ar = st[i]
    if ar > 6000 or ar < 15: continue
    m = (lab[max(0, y - 6):y + h + 6, max(0, x - 6):x + w + 6] == i).astype(np.uint8)
    ring = cv2.dilate(m, np.ones((7, 7), np.uint8)).astype(bool) & ~m.astype(bool)
    hh = hair[max(0, y - 6):y + h + 6, max(0, x - 6):x + w + 6][ring].mean()
    sk = skin[max(0, y - 6):y + h + 6, max(0, x - 6):x + w + 6][ring].mean()
    if hh > 0.6 and sk < 0.1:
        print('blob', i, 'bbox', (x, y, w, h), 'area', ar, 'hair ring', round(hh, 2))
        fix |= lab == i
if len(sys.argv) > 3:
    fixd = cv2.dilate(fix.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
    keep = hair & ~fixd
    kf = keep.astype(np.float32)
    num = cv2.GaussianBlur(a * kf[..., None], (0, 0), 5); den = cv2.GaussianBlur(kf, (0, 0), 5)[..., None]
    fill = num / np.maximum(den, 1e-3)
    out = a.copy(); out[fixd] = fill[fixd]
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(sys.argv[2])
