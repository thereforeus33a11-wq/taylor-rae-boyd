import numpy as np, sys
from util import *
from hairlib import bg_noise
img = load('s5a_gapR.png'); orig = img.copy()
X0, X1, YT, YB = 1160, 1206, 812, 955
Lp = [(1172.8, 812), (1173.5, 815), (1176.5, 828), (1179.8, 840), (1183, 849), (1186.2, 855), (1188, 858.5)]
Rp = [(1193.0, 812), (1193.4, 815), (1193.7, 824), (1193.2, 833), (1191.8, 842), (1190.1, 849.5), (1188.6, 855.5), (1188, 858.5)]
Lc = catmull(Lp, 12); Rc = catmull(Rp, 12)
# 1) lock shape; everything else in the box (rows >= 815) becomes background
cv = Canvas(X0, YT, X1, YB)
cv.poly([tuple(p) for p in Lc] + [tuple(p) for p in Rc[::-1]])
a = cv.alpha_box()
a[:3] = 1.0  # rows 812-814 untouched
bgn = bg_noise(img, YB - YT, X1 - X0)
img[YT:YB, X0:X1] = img[YT:YB, X0:X1] * a[..., None] + bgn * (1 - a[..., None])
# 2) icy rim band inside the right edge, ~6px at the top tapering to 0 at the tip
icy = img[815:830, 1188:1192].reshape(-1, 3).mean(0)
inner = []
for (x, y) in Rc:
    t = np.clip((y - 824) / (858.5 - 824), 0, 1)
    w = 6.0 * (1 - t) ** 0.9 if y >= 824 else 6.0
    inner.append((x - w, y))
cvi = Canvas(X0, YT, X1, YB)
cvi.poly([tuple(p) for p in Rc] + inner[::-1])
ai = cvi.alpha_box() * a
ai[:8] = 0  # keep original rim above 820
ramp = np.clip((np.arange(YT, YB) - 818) / 6.0, 0, 1)[:, None]
comp(img, cvi, icy, alpha=ai * ramp)
# 3) outlines
ink = hexc('140B0E')
cvo = Canvas(X0, YT - 2, X1, YB)
cvo.stroke(Lp, [1.9, 1.9, 1.9, 1.7, 1.2, 0.6, 0.2], n=12)
cvo.stroke(Rp, [1.9, 1.9, 1.9, 1.9, 1.7, 1.2, 0.6, 0.2], n=12)
ao = cvo.alpha_box()
ao[:3] = 0
ramp2 = np.clip((np.arange(cvo.y0, cvo.y1) - 811) / 3.0, 0, 1)[:, None]
comp(img, cvo, ink, alpha=np.maximum(ao * ramp2, 0))
save(img, 's5b_outR.png')
d = np.abs(img - orig).max(2) > 0.5
ys, xs = np.where(d); print('changed', d.sum(), 'bbox', xs.min(), xs.max(), ys.min(), ys.max())
