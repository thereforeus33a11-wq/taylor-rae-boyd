"""Put the pubic tuft's strand tips (as drawn in front_v6) back over the current front.

python restore_tuft.py v6.png cur.png dst.png
Strand coverage in v6 comes from G/R (cream strands ~0.9 over tan skin ~0.63); the strands are
re-laid in one cream tone with that coverage, so their AA edges stay soft over the pale band.
"""
import sys
import cv2, numpy as np
from PIL import Image
v6p, curp, dstp = sys.argv[1:4]
v = np.asarray(Image.open(v6p).convert('RGB')).astype(np.float32)
c = np.asarray(Image.open(curp).convert('RGB')).astype(np.float32)
X0, Y0, X1, Y1 = 755, 998, 795, 1012          # only the tips above the current strands
R, G, B = v[..., 0], v[..., 1], v[..., 2]
gr = G / np.maximum(R, 1)
box = np.zeros(gr.shape, bool); box[Y0:Y1, X0:X1] = True
# v6 tips are thin AA strands (G/R 0.75-0.9 over tan 0.63); the faint haze below 0.75 is left out
alpha = np.where(box, np.clip((gr - 0.75) / (0.88 - 0.75), 0, 1), 0)
core = alpha > 0.5
cream = np.array([237, 215, 174], np.float32)      # the current strands' cream
print('cream', cream.astype(int), 'strand px', int(core.sum()))
out = c.copy()
a = alpha[..., None]
out = out * (1 - a) + cream * a
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(dstp)
