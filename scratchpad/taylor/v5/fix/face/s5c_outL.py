import numpy as np, sys
from util import *
from hairlib import bg_noise
img = load('s5b_outR.png'); orig = img.copy()
H, W = img.shape[:2]
ac = lambda y: float(np.interp(y, [840, 860, 880, 900, 920, 940, 960], [556.5, 549.1, 541.2, 534.6, 528.5, 521.5, 515.0]))
YT, YB = 815, 926
Lp = [(511.6, 815), (511.0, 822), (510.5, 830), (510.4, 838), (511.0, 845), (512.5, 850.5), (514.6, 854.8), (516.3, 857.5)]
Rp = [(522.2, 815), (521.1, 820), (520.0, 826), (519.0, 833), (518.3, 840), (517.8, 846), (517.3, 851), (516.8, 855), (516.3, 857.5)]
Lc = catmull(Lp, 12); Rc = catmull(Rp, 12)
X0, X1 = 495, 560
cv = Canvas(X0, YT, X1, YB)
cv.poly([tuple(p) for p in Lc] + [tuple(p) for p in Rc[::-1]])
a = cv.alpha_box(); a[:2] = 1.0
# region allowed to change: left of the arm contour (rows >= 845), x <= 546 above
allow = np.zeros((YB - YT, X1 - X0), bool)
for y in range(YT, YB):
    xmax = 546 if y < 845 else int(np.floor(ac(y) - 3.0))
    allow[y - YT, : xmax - X0 + 1] = True
bgn = bg_noise(img, YB - YT, X1 - X0)
keep = np.where(allow, a, 1.0)
img[YT:YB, X0:X1] = img[YT:YB, X0:X1] * keep[..., None] + bgn * (1 - keep[..., None])
# arm outer contour, rows 898-926: the lock tip had merged into it -> clear and redraw its left half cleanly
for y in range(898, 927):
    c = ac(y)
    for x in range(int(c) - 8, int(np.floor(c - 1.0))):
        img[y, x] = bg_noise(img, 1, 1)[0, 0]
cva = Canvas(505, 885, 560, 940)
ys_ = np.arange(888, 938, 3)
cva.stroke([(ac(y), y) for y in ys_], [4.6] * len(ys_), n=6)
aa = cva.alpha_box()
xx = np.arange(cva.x0, cva.x1)[None, :]; yy = np.arange(cva.y0, cva.y1)[:, None]
left = (xx < np.vectorize(ac)(yy)) & (yy >= 898) & (yy <= 926)
armink = orig[880:900, 535:545].reshape(-1, 3)[np.argmin(lum(orig[880:900, 535:545].reshape(-1, 3)))]
comp(img, cva, armink, alpha=np.where(left, aa, 0))
# new outlines for the lock tip
ink = hexc('08090B')
cvo = Canvas(X0, YT - 2, X1, YB)
cvo.stroke(Lp, [1.6, 1.6, 1.6, 1.6, 1.5, 1.1, 0.6, 0.2], n=12)
cvo.stroke(Rp, [1.5, 1.5, 1.5, 1.5, 1.4, 1.2, 0.9, 0.5, 0.2], n=12)
ao = cvo.alpha_box(); ao[:4] = 0
ramp = np.clip((np.arange(cvo.y0, cvo.y1) - 815) / 3.0, 0, 1)[:, None]
comp(img, cvo, ink, alpha=ao * ramp)
save(img, 's5c_outL.png')
d = np.abs(img - orig).max(2) > 0.5
ys, xs = np.where(d); print('changed', d.sum(), 'bbox', xs.min(), xs.max(), ys.min(), ys.max())
