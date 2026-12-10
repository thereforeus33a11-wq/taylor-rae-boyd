"""Step 2: feature-free base B0 from v14 bare.
- find v14's freckle dots (kept as a list with their own pixel deltas),
- cut the features (R eye, R brow, nose, mouth) and remove the old L eye / L brow,
- fill the holes: directional interpolation (continues hair lines), then a
  harmonic (Laplace) fill where the hole is surrounded by skin.
Writes work/B0_bare.png, work/holes.png, work/dots.json, work/featmask_*.png
"""
import sys, json
import numpy as np
import cv2
from scipy import ndimage as ndi
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *
from annot import POLY

B = load(V14B)
H, W = B.shape[:2]
Y = luma(B)
hair, ink, skin = classify(B)

# ---------------------------------------------------------------- freckles
# Freckle dots: small reddish-brown spots darker than the local skin.
FB = (696, 278, 906, 356)          # search box (cheek band and nose)
x0, y0, x1, y1 = FB
pad = 10
sub = B[y0 - pad:y1 + pad, x0 - pad:x1 + pad]
u8 = np.clip(sub, 0, 255).astype(np.uint8)
bg = np.stack([cv2.medianBlur(np.ascontiguousarray(u8[..., k]), 11) for k in range(3)], -1).astype(float)
dY = luma(bg) - luma(sub)
R_, G_, B_ = sub[..., 0], sub[..., 1], sub[..., 2]
bR, bG = bg[..., 0], bg[..., 1]
skin_bg = (bR - bG >= 35) & (bR >= 150) & (luma(bg) >= 110)
skinish = (R_ - G_ >= 25) & (R_ > B_) & (luma(sub) >= 30)
cand = (dY >= 7) & skin_bg & skinish & (R_ > B_)
# exclude the features and hair (cut polygons, lock), they are not freckles
excl = np.zeros((H, W), bool)
for k in ('src_eyeR', 'rm_eyeL', 'src_nose', 'src_mouth', 'lock'):
    excl |= poly_mask((H, W), POLY[k]) > 0
# big ink structures (lines, outlines) and hair are not freckles; small dark
# dots are (their centres can be darker than the ink threshold)
il, inn = ndi.label(ink, structure=np.ones((3, 3)))
big = np.zeros_like(ink)
for j, sl in enumerate(ndi.find_objects(il)):
    mm = il[sl] == j + 1
    if mm.sum() > 30 or max(sl[0].stop - sl[0].start, sl[1].stop - sl[1].start) > 8:
        big[sl] |= mm
excl |= ndi.binary_dilation(hair | big, iterations=1)
cand &= ~excl[y0 - pad:y1 + pad, x0 - pad:x1 + pad]
lab, n = ndi.label(cand, structure=np.ones((3, 3)))
dots = []
fmask = np.zeros((H, W), bool)
for i, sl in enumerate(ndi.find_objects(lab)):
    m = lab[sl] == i + 1
    area = int(m.sum())
    hgt = sl[0].stop - sl[0].start
    wid = sl[1].stop - sl[1].start
    if area > 40 or max(hgt, wid) > 9:
        continue
    yy, xx = np.nonzero(m)
    gy, gx = yy + sl[0].start + y0 - pad, xx + sl[1].start + x0 - pad
    if gy.min() < y0 or gy.max() >= y1 or gx.min() < x0 or gx.max() >= x1:
        continue
    # footprint: the dot pixels plus a 1 px ring (its anti-aliasing)
    fp = np.zeros((H, W), bool)
    fp[gy, gx] = True
    fp = ndi.binary_dilation(fp, iterations=1) & ~excl
    fy, fx = np.nonzero(fp)
    bgv = bg[fy - (y0 - pad), fx - (x0 - pad)]
    delta = B[fy, fx] - bgv
    dots.append(dict(cx=float(gx.mean()), cy=float(gy.mean()), area=area,
                     contrast=float(dY[yy + sl[0].start, xx + sl[1].start].mean()),
                     px=[[int(a), int(b)] for a, b in zip(fx, fy)],
                     delta=delta.round(2).tolist()))
    fmask |= fp
print('freckle dots found:', len(dots))
json.dump(dots, open(os.path.join(WORK, 'dots.json'), 'w'))

# ---------------------------------------------------------------- holes
feat = {}
for k in ('src_eyeR', 'src_browR', 'src_nose', 'src_mouth', 'rm_eyeL', 'rm_browL'):
    feat[k] = poly_mask((H, W), POLY[k]) > 0
    save_mask(feat[k], os.path.join(WORK, 'featmask_%s.png' % k))
hole = fmask.copy()
for k, m in feat.items():
    hole |= m
save_mask(hole, os.path.join(WORK, 'holes.png'))

# ---------------------------------------------------------------- fill
# work in a crop around the face for speed
BX = (660, 190, 940, 420)
X0, Y0, X1, Y1 = BX
crop = B[Y0:Y1, X0:X1].copy()
hc = hole[Y0:Y1, X0:X1]
# hair zones: parts of the holes that lie over hair (brow ends and eye wings
# drawn over the hair). Filled by directional interpolation, which continues
# the hair lines through the gap. Everything else is skin: harmonic fill.
HZ = [  # (polygon, line angle in deg: direction (cos, sin), 90 = vertical)
    ([(874, 243), (906, 243), (906, 287), (880, 287), (882, 262), (875, 252)], 77.5),  # R eye wing / outer wedge
    ([(872, 216), (896, 216), (896, 233), (872, 233)], 67),                            # R brow tail
    ([(805, 220), (816.5, 220), (816.5, 243), (805, 243)], 107),                       # R brow inner tip (lock edge)
    ([(688, 250), (718, 250), (718, 298), (688, 298)], 77),                            # L eye outer part
    ([(698, 222), (744, 222), (744, 249), (698, 249)], 116),                           # L brow outer part
    ([(720, 244), (733, 244), (733, 258), (720, 258)], 121),                           # L window edge under L eye crease
]
hz = np.zeros((H, W), bool)
fd = crop.copy()
for q, th0 in HZ:
    zm = (poly_mask((H, W), q) > 0)[Y0:Y1, X0:X1] & hc & ~hz[Y0:Y1, X0:X1]
    hz[Y0:Y1, X0:X1] |= zm
    if q is HZ[0][0]:
        # R eye wing: the hair behind the wing continues from above along the
        # strand direction (one-sided; the lower side is eye/skin)
        f1, left = directional_extend(fd, hc, th0, sign=-1)
        fd[zm] = f1[zm]
        continue
    angs = np.deg2rad(np.arange(th0 - 10, th0 + 10.1, 2))
    f1, bad1 = directional_fill(fd, zm, angles=angs, maxd=40, known=~hc)
    fd[zm] = f1[zm]
hz_c = hz[Y0:Y1, X0:X1] & hc
bad = np.zeros_like(hz_c)
skin_zone = hc & ~hz_c
sk = skin[Y0:Y1, X0:X1]
fr, fg = fd[..., 0], fd[..., 1]
dir_skin = (fr - fg >= 40) & (luma(fd) > 100)
valid = (~hc & sk) | (hz_c & dir_skin)
fixed = crop.copy()
fixed[hz_c] = fd[hz_c]
out = harmonic_fill(fixed, skin_zone, valid=valid)
# despeckle the hair-zone fills: the directional fill can leave a strand as
# a row of loose dark dots. Small dark specks (<= 6 px, darker than the 5x5
# median by > 25 levels) inside the hair zones take the median colour; longer
# strand lines are kept.
med = np.stack([ndi.median_filter(out[..., k], size=5) for k in range(3)], -1)
spk = (luma(out) < luma(med) - 25) & ndi.binary_dilation(hz_c, iterations=1)
lab_, n_ = ndi.label(spk, structure=np.ones((3, 3)))
if n_:
    sz_ = ndi.sum(spk, lab_, range(1, n_ + 1))
    small = np.isin(lab_, 1 + np.nonzero(sz_ <= 6)[0])
    out[small] = med[small]
    print('despeckled px', int(small.sum()))
B0 = B.copy()
B0[Y0:Y1, X0:X1] = out
save(B0, os.path.join(WORK, 'B0_bare.png'))
save_mask(skin_zone, os.path.join(WORK, 'skin_zone_crop.png'))
print('holes', int(hc.sum()), 'skin zone', int(skin_zone.sum()), 'unfilled', int(bad.sum()))
