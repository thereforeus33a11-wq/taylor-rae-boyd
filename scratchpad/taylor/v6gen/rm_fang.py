"""Remove the fang from a closed mouth (user, Dec 4: no fang when the mouth is closed).
python rm_fang.py src dst x0 y0 x1 y1 ycut
In the box: light (white tooth) pixels anywhere, and any non-skin pixel at or below ycut (the tooth's outline
under the mouth line) are inpainted from the surrounding skin; the mouth line above ycut stays."""
import sys, cv2, numpy as np
from PIL import Image
src, dst = sys.argv[1:3]; x0, y0, x1, y1, ycut = map(int, sys.argv[3:8])
a = np.asarray(Image.open(src).convert('RGB'))
f = a.astype(np.float32); R, G, B = f[..., 0], f[..., 1], f[..., 2]
Y = 0.3 * R + 0.59 * G + 0.11 * B
light = (Y > 190) & (G / np.maximum(R, 1) > 0.8)
skin = (R - B > 60) & (G / np.maximum(R, 1) < 0.76) & (Y > 140)
yy = np.arange(a.shape[0])[:, None]
box = np.zeros(a.shape[:2], bool); box[y0:y1, x0:x1] = True
m = box & (light | ((yy >= ycut) & ~skin))
m = cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)) & box.astype(np.uint8)
m[:ycut - 1] &= light[:ycut - 1].astype(np.uint8) | 0  # above the cut only the white itself
m[:ycut - 1] = (box & light)[:ycut - 1].astype(np.uint8)
out = cv2.inpaint(a[..., ::-1].copy(), m, 3, cv2.INPAINT_TELEA)[..., ::-1]
print('px', int(m.sum()))
Image.fromarray(out).save(dst)
