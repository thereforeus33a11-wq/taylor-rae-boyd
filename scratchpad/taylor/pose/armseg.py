"""Arm segmentation for a side view: python armseg.py S.png N.png cfg.json out_prefix
S = current view, N = AI version with the near arm removed (pixel-registered).
cfg: {"cut": [[x,y],...]  sleeve-band bottom curve (arm is below it),
      "box": [x0,y0,x1,y1] work box}
Writes <prefix>_arm.png (uint8 alpha 0/255 core incl. outline ink), <prefix>_ring.png (AA ring alpha 0-255),
<prefix>_ov.png overlay.
"""
import sys, json
import numpy as np, cv2
from PIL import Image, ImageDraw
Sp, Np, cfgp, pre = sys.argv[1:5]
cfg = json.load(open(cfgp))
S = np.asarray(Image.open(Sp).convert('RGB')).astype(np.float32)
N = np.asarray(Image.open(Np).convert('RGB')).astype(np.float32)
H, W = S.shape[:2]
x0, y0, x1, y1 = cfg['box']
box = np.zeros((H, W), bool); box[y0:y1, x0:x1] = True
# below the cut curve
cut = cfg['cut']
poly = [tuple(p) for p in cut] + [(cut[-1][0], H), (cut[0][0], H)]
pm = Image.new('L', (W, H), 0); ImageDraw.Draw(pm).polygon(poly, fill=1)
# allow everything below the cut for x outside the cut range too (forearm/hand may swing outside)
below = np.zeros((H, W), bool)
cx = np.array([p[0] for p in cut], float); cy = np.array([p[1] for p in cut], float)
ycut = np.interp(np.arange(W), cx, cy, left=cy[0], right=cy[-1])
below = np.arange(H)[:, None] > ycut[None, :]
diff = np.abs(cv2.GaussianBlur(S, (0, 0), 1.0) - cv2.GaussianBlur(N, (0, 0), 1.0)).max(2)
D = (diff > 22).astype(np.uint8)
D = cv2.morphologyEx(D, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
k, lab, st, _ = cv2.connectedComponentsWithStats(D, 8)
i = 1 + np.argmax(st[1:, 4]); D = (lab == i)
D = cv2.morphologyEx(D.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21)))
ffd = D.copy(); md = np.zeros((H + 2, W + 2), np.uint8); cv2.floodFill(ffd, md, (0, 0), 1); D = (D > 0) | (ffd == 0)
Dz = cv2.dilate(D.astype(np.uint8), np.ones((7, 7), np.uint8)).astype(bool) & box & below
ink = S.max(2) < 80
# outside = non-ink pixels in Dz connected to Dz's border (or to pixels outside Dz)
free = (~ink & Dz).astype(np.uint8)
seedout = (~Dz) & box
fl = free.copy()
# mark pixels connected to the outside: label free components, a component touching the Dz boundary is outside
k2, lab2, st2, _ = cv2.connectedComponentsWithStats(free, 4)
edge = cv2.dilate((~Dz).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & (np.arange(H)[:, None] > ycut[None, :] + 6)
touch = np.unique(lab2[edge & (free > 0)])
outside = np.isin(lab2, touch[touch > 0])
# outside components that differ strongly S vs N are still arm if they are enclosed... keep simple:
arm = Dz & ~outside
# drop ink specks not attached to the main arm body
k3, lab3, st3, _ = cv2.connectedComponentsWithStats(arm.astype(np.uint8), 8)
j = 1 + np.argmax(st3[1:, 4]); arm = lab3 == j
# fill holes
ff = arm.astype(np.uint8).copy(); m2 = np.zeros((H + 2, W + 2), np.uint8); cv2.floodFill(ff, m2, (0, 0), 1)
arm = arm | (ff == 0)
# AA ring: 3 px outside the core, alpha by unmixing S between N (behind) and ink
INK = np.array([22, 12, 14], np.float32)
ring = cv2.dilate(arm.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))).astype(bool) & ~arm & below
v = N - INK; u = N - S
al = np.clip((u * v).sum(2) / np.maximum((v * v).sum(2), 1), 0, 1)
ringa = np.where(ring, al, 0)
Image.fromarray((arm * 255).astype(np.uint8)).save(pre + '_arm.png')
Image.fromarray((ringa * 255).astype(np.uint8)).save(pre + '_ring.png')
ov = S.copy(); ov[arm] = ov[arm] * 0.5 + np.array([0, 255, 0]) * 0.5
ov[ring] = ov[ring] * (1 - ringa[ring][:, None]) + np.array([255, 0, 255]) * ringa[ring][:, None]
ys, xs = np.nonzero(arm)
bx0, by0, bx1, by1 = xs.min() - 30, ys.min() - 30, xs.max() + 30, ys.max() + 30
Image.fromarray(ov[by0:by1, bx0:bx1].astype(np.uint8)).save(pre + '_ov.png')
print('arm px', int(arm.sum()), 'bbox', bx0 + 30, by0 + 30, bx1 - 30, by1 - 30)
