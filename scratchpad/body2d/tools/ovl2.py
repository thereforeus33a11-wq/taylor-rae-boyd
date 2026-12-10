"""ovl2.py LABELS.npy PAL.npy JPG OUT x0 y0 x1 y1 scale: label colours blended over the picture, label edges drawn."""
import sys, numpy as np, cv2
from PIL import Image
lab = np.load(sys.argv[1]); pal = np.load(sys.argv[2])
j = np.asarray(Image.open(sys.argv[3]).convert('RGB')).astype(float)
x0, y0, x1, y1, s = map(int, sys.argv[5:10])
l = lab[y0:y1, x0:x1]; im = j[y0:y1, x0:x1]
c = pal[l].astype(float)
o = im * 0.55 + c * 0.45
o = cv2.resize(o, ((x1 - x0) * s, (y1 - y0) * s), interpolation=cv2.INTER_NEAREST)
lu = cv2.resize(l, ((x1 - x0) * s, (y1 - y0) * s), interpolation=cv2.INTER_NEAREST)
e = (cv2.dilate(lu, np.ones((2, 2), np.uint8)) != cv2.erode(lu, np.ones((2, 2), np.uint8)))
o[e] = (0, 0, 0)
raw = cv2.resize(im, ((x1 - x0) * s, (y1 - y0) * s), interpolation=cv2.INTER_NEAREST)
out = np.concatenate([raw, o], 1)
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(sys.argv[4])
