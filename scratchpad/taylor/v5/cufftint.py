"""Tint near-white cuffs to the pale blue-grey of the originals, keeping shading.
python v5/cufftint.py src dst box1 [box2 ...]   (box = x0,y0,x1,y1)"""
import sys, numpy as np, cv2
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]
im = np.asarray(Image.open(src).convert('RGB')).astype(np.float32); out = im.copy()
ratio = np.array([203, 213, 229], np.float32) / np.array([240, 235, 238], np.float32)
for b in sys.argv[3:]:
    x0, y0, x1, y1 = map(int, b.split(','))
    c = im[y0:y1, x0:x1]
    mx, mn = c.max(-1), c.min(-1); sat = mx - mn
    lum = 0.3 * c[..., 0] + 0.59 * c[..., 1] + 0.11 * c[..., 2]
    core = (sat < 35) & (lum > 140) & ~((np.abs(c - 202) < 7).all(-1))
    core = cv2.morphologyEx(core.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    near = cv2.dilate(core, np.ones((5, 5), np.uint8)) > 0
    grey = near & (sat < 30) & ~((np.abs(c - 202) < 7).all(-1))
    w = np.clip((lum - 40) / (235 - 40), 0, 1) * grey
    f = 1 - w[..., None] * (1 - ratio)
    out[y0:y1, x0:x1] = c * f
    print(b, 'px', int(grey.sum()))
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(dst)
