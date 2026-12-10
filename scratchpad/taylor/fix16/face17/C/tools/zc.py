"""zc.py OUT X0 Y0 X1 Y1 SCALE MASK img1 img2 ... - zoom crops side by side (stacked vertically) with mask contour in green."""
import sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
out, x0, y0, x1, y1, s, maskp = sys.argv[1], *map(int, sys.argv[2:7]), sys.argv[7]
imgs = sys.argv[8:]
m = np.asarray(Image.open(maskp).convert('L'))[y0:y1, x0:x1] > 127 if maskp != '-' else None
tiles = []
for p in imgs:
    a = np.asarray(Image.open(p).convert('RGB'))[y0:y1, x0:x1]
    t = np.asarray(Image.fromarray(a).resize(((x1 - x0) * s, (y1 - y0) * s), Image.NEAREST)).copy()
    if m is not None:
        e = m ^ ndi.binary_erosion(m)
        ee = np.kron(e, np.ones((s, s), bool))
        t[ee] = (0.5 * t[ee] + 0.5 * np.array([0, 255, 0])).astype(np.uint8)
    im = Image.fromarray(t)
    d = ImageDraw.Draw(im)
    for k in range(0, x1 - x0, 10):
        d.line([(k * s, 0), (k * s, 4)], fill=(255, 0, 255))
    for k in range(0, y1 - y0, 10):
        d.line([(0, k * s), (4, k * s)], fill=(255, 0, 255))
    d.text((6, 6), p.split('/')[-1][:24], fill=(255, 0, 255))
    tiles.append(np.asarray(im))
Image.fromarray(np.vstack(tiles) if (x1 - x0) > (y1 - y0) else np.hstack(tiles)).save(out)
