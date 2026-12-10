"""Back view: turn the long shirt (white gaps between the hair tips + the red hem) into bare lower back.

python fix_back_hem3.py back__0.png dst.png
Works from the untouched back__0. In the box between the torso outlines (x 689-970) every pixel that is
shirt, hem or hem ink becomes skin; hair, hair outlines and the torso outlines stay. The skin right under
the hair tips is in shade (171,105,81) as in the original under the hem; where the skin below is lit, the
lit tone (226,160,134) comes up to a cast-shadow line parallel to the hair tip above it.
"""
import sys
import cv2, numpy as np
from PIL import Image

src, dst = sys.argv[1:3]
o = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
out = o.copy()
H, W = o.shape[:2]
R, G, B = o[..., 0], o[..., 1], o[..., 2]
Y = 0.3 * R + 0.59 * G + 0.11 * B
gr, br = G / np.maximum(R, 1), B / np.maximum(R, 1)
X0, X1, Y0, Y1 = 689, 971, 700, 874
box = np.zeros((H, W), bool); box[Y0:Y1, X0:X1] = True

hairish = (gr > 0.76) & (br < 0.84) & (R > 150)
n, lab, st, _ = cv2.connectedComponentsWithStats(hairish.astype(np.uint8), connectivity=8)
big = np.zeros(n, bool); big[1:] = st[1:, cv2.CC_STAT_AREA] > 300
hair = big[lab]
dark = (Y < 110) & (R - G < 55)          # ink, not the red/maroon hem
near_hair = cv2.dilate(hair.astype(np.uint8), np.ones((7, 7), np.uint8)).astype(bool)
up = np.zeros_like(dark); dn = np.zeros_like(dark)
for k in range(-2, 3):
    up[4:] |= np.roll(dark, k, 1)[:-4]; dn[:-4] |= np.roll(dark, k, 1)[4:]
vert = up & dn
keep = hair | (dark & (near_hair | vert))
fill = box & ~keep
# stubs of the hem's horizontal ink left beside hair outlines: dark with fill right above and below
for _ in range(2):
    a_ = np.zeros_like(fill); b_ = np.zeros_like(fill)
    for d in (1, 2, 3):
        a_[d:] |= fill[:-d]; b_[:-d] |= fill[d:]
    stub = box & dark & ~hair & a_ & b_ & ~fill
    stub[:822] = False
    fill |= stub

# the strand tip at (775,866) merged with the hem's bottom ink: trim the tip below y 866
tip = np.zeros_like(fill); tip[867:874, 764:786] = True
fill |= tip & dark & ~hair
tip2 = np.zeros_like(fill); tip2[868:876, 958:966] = True   # hem corner stub at the right torso outline
fill |= tip2 & dark
SHADE, LIT = np.array([171, 105, 81], np.float32), np.array([226, 160, 134], np.float32)
yy, xx = np.mgrid[0:H, 0:W]
# cast shadow line under the right hair tip, (895,878) -> (965,840); lit only where the skin below is lit
yl = 878 - (xx - 895) * (38 / 70)
lit_below = np.zeros(W, bool)
for x in range(X0, X1):
    col = o[876:881, x]
    lit_below[x] = (0.3 * col[:, 0] + 0.59 * col[:, 1] + 0.11 * col[:, 2]).mean() > 165
litfill = fill & False                        # the lit area below starts right under the old hem; keep all in shade
out[fill] = SHADE
out[litfill] = LIT
# antialias the fill against kept dark lines a little
edge = fill & cv2.dilate((keep & dark).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
bl = cv2.GaussianBlur(out, (0, 0), 0.6)
out[edge] = bl[edge]
print('filled', int(fill.sum()), 'lit', int(litfill.sum()))
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(dst)
