"""Small post-fixes on a base image: inpaint non-hair dark remnants in boxes, and glove-coloured remnants.
python cleanup.py in.png out.png cfg.json   cfg = {"lines": [[x0,y0,x1,y1],...], "maroon": [[x0,y0,x1,y1],...]}"""
import sys, json
import numpy as np, cv2
from PIL import Image
a = np.asarray(Image.open(sys.argv[1]).convert('RGB')).copy()
cfg = json.load(open(sys.argv[3]))
f = a.astype(np.float32); R, G, B = f[..., 0], f[..., 1], f[..., 2]
Y = 0.3 * R + 0.59 * G + 0.11 * B; gr = G / np.maximum(R, 1); bgr = B / np.maximum(G, 1)
hair = ((gr > 0.865) | ((bgr < 0.775) & (gr > 0.74) & (Y > 110))) & (R > 150)
m = np.zeros(Y.shape, bool)
for x0, y0, x1, y1 in cfg.get('lines', []):
    bx = np.zeros_like(m); bx[y0:y1, x0:x1] = True
    yloc = cv2.dilate(Y, np.ones((9, 9), np.uint8))
    m |= bx & ~hair & (Y < yloc - 14)
for x0, y0, x1, y1 in cfg.get('plum', []):
    bx = np.zeros_like(m); bx[y0:y1, x0:x1] = True
    m |= bx & (R - G > 14) & (B - G > 4) & (Y < 110) & (R > 45)
m = cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8))
print('inpaint px', int(m.sum()))
o = cv2.inpaint(a[..., ::-1].copy(), m, 5, cv2.INPAINT_TELEA)[..., ::-1]
# glove scraps: untanned shade colour (not inpainted, which drags ink in)
mm = np.zeros(Y.shape, bool)
for x0, y0, x1, y1 in cfg.get('maroon', []):
    bx = np.zeros_like(mm); bx[y0:y1, x0:x1] = True
    mm |= bx & (R > 60) & (G < 0.45 * R) & (B < 0.8 * R)
mm = cv2.dilate(mm.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32)
mm = cv2.GaussianBlur(mm, (0, 0), 0.7)[..., None]
o = (o.astype(np.float32) * (1 - mm) + np.array([210, 168, 136], np.float32) * mm).clip(0, 255).astype(np.uint8)
print('glove scrap px', int((mm > 0.5).sum()))
Image.fromarray(o).save(sys.argv[2])
