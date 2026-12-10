"""Smooth the untanned area's edges in a zone (leg openings, hips): no notches or steps, round curves.
python smooth_tan.py in.png out.png x0 y0 x1 y1 [r_open r_close sigma]
Inside the box: P = pale skin, opened then closed with a disk, then blurred and thresholded. Tan skin that falls
inside P becomes pale (tan->pale map), pale skin outside P becomes tan (inverse map); ink, hair and pink
features are left alone."""
import sys
import numpy as np, cv2
from PIL import Image
src, dst = sys.argv[1:3]
x0, y0, x1, y1 = map(int, sys.argv[3:7])
ro = int(sys.argv[7]) if len(sys.argv) > 7 else 9
rc = int(sys.argv[8]) if len(sys.argv) > 8 else 21
sg = float(sys.argv[9]) if len(sys.argv) > 9 else 5
a = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
R, G, B = a[..., 0], a[..., 1], a[..., 2]
Y = 0.3 * R + 0.59 * G + 0.11 * B
gr = G / np.maximum(R, 1); bgr = B / np.maximum(G, 1)
K = np.array([33 / 40, 36 / 46, 36 / 48], np.float32)
C = np.array([210, 168, 136], np.float32) - K * np.array([188, 116, 90], np.float32)
hair = ((gr > 0.865) | ((bgr < 0.775) & (gr > 0.74) & (Y > 110))) & (R > 150)
pink = (bgr > 0.9) & (R - G > 30)
skin = (R - B > 30) & (R > 110) & (Y > 80) & ~hair & ~pink
box = np.zeros(Y.shape, bool); box[y0:y1, x0:x1] = True
pale = skin & (gr > 0.765) & box
d = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
# ink lines inside the pale area must not split it: count dark pixels surrounded by pale as pale
P = pale | (box & ~skin & (cv2.dilate(pale.astype(np.uint8), d(3)) > 0) & (cv2.erode(cv2.dilate(pale.astype(np.uint8), d(3)), d(3)) > 0))
# fill holes (the tuft, labia, navel ...) enclosed by the pale area
inv = (~P & box).astype(np.uint8)
n_, lab_ = cv2.connectedComponents(inv, connectivity=4)
edge_l = np.unique(np.r_[lab_[y0, x0:x1], lab_[y1 - 1, x0:x1], lab_[y0:y1, x0], lab_[y0:y1, x1 - 1]])
hole = (inv > 0) & ~np.isin(lab_, edge_l)
P = P | hole
P = cv2.morphologyEx(P.astype(np.uint8), cv2.MORPH_OPEN, d(ro))
P = cv2.morphologyEx(P, cv2.MORPH_CLOSE, d(rc))
Pf = cv2.GaussianBlur(P.astype(np.float32), (0, 0), sg)
Pm = Pf > 0.5
pa = np.clip((cv2.GaussianBlur(Pm.astype(np.float32), (0, 0), 0.7) - 0.5) * 1.6 + 0.5, 0, 1)   # AA edge
out = a.copy()
to_pale = skin & box & ~(gr > 0.765)
to_tan = skin & box & (gr > 0.765)
tp = np.clip(a * K + C, 0, 255); tt = np.clip((a - C) / K, 0, 255)
w = pa[..., None]
out[to_pale] = (a * (1 - w) + tp * w)[to_pale]
out[to_tan] = (tt * (1 - w) + a * w)[to_tan]
print('to pale', int((to_pale & (pa > 0.5)).sum()), 'to tan', int((to_tan & (pa < 0.5)).sum()))
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(dst)
