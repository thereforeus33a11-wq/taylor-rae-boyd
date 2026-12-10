import numpy as np, sys
from util import *
from hairlib import *
img = load('s5c_outL.png'); orig = img.copy()
H, W = img.shape[:2]
Ys = [782, 788, 794, 800, 806, 812, 818, 824, 830, 836, 842, 848, 854, 860, 866, 872, 878, 884, 890, 896, 902, 908, 914, 920, 926, 932, 938, 944, 950, 956, 962, 968, 974, 980, 986, 992, 998, 1004]
ACx = [670, 667.5, 665.5, 663.5, 661.5, 659.5, 658, 656.5, 655.5, 653.5, 652.5, 650.5, 648, 645.5, 642.5, 639, 636, 633, 629, 626, 623, 619, 616, 612, 608.5, 605, 601, 597, 593.5, 589.5, 586, 582, 578, 575, 571, 567, 563.5, 561]
TCx = [676.5, 675.5, 675.5, 675, 674.5, 673.5, 672.5, 671.5, 669.5, 668.5, 666.5, 665.5, 663.5, 662, 660, 657.5, 654.5, 651.5, 648.5, 646, 643, 640, 637, 634.5, 631.5, 629, 626, 623.5, 621.5, 619, 617, 615, 613, 611, 609, 607, 604, 602]
lc = interp_fn(Ys, ACx); rc = interp_fn(Ys, TCx)
Y0, Y1 = 838, 994
gm, info = gap_mask(img, Y0, Y1, lc, rc, lclip=3, rclip=3)
edges = [
    ([(650.5, 845), (652.3, 850.5), (654.3, 855.5), (656.3, 859)], [2.0, 1.8, 1.1, 0.3]),
    ([(656.3, 859), (658.6, 855), (661.3, 851), (664.5, 847.5)], [0.3, 1.2, 1.9, 2.1]),
]
bpts = []
for c, w in edges:
    seg = catmull(c, 14)
    bpts.extend([tuple(p) for p in (seg if not bpts else seg[1:])])
poly = [(640, 843)] + bpts + [(672, 845), (640, 995.5), (540, 995.5)]
cv = Canvas(530, 830, 700, 1012)
cv.poly(poly)
acut = cv.alpha_box() * gm[cv.y0:cv.y1, cv.x0:cv.x1]
bgn = bg_noise(img, cv.y1 - cv.y0, cv.x1 - cv.x0)
sl = img[cv.y0:cv.y1, cv.x0:cv.x1]
img[cv.y0:cv.y1, cv.x0:cv.x1] = sl * (1 - acut[..., None]) + bgn * acut[..., None]
unmix_contour_edges(img, orig, info, acut, cv, Y0, Y1)
cv2_ = Canvas(600, 830, 700, 880)
for c, w in edges:
    cv2_.stroke(c, w, n=14)
comp(img, cv2_, hexc('140B0E'), region=gm[cv2_.y0:cv2_.y1, cv2_.x0:cv2_.x1].astype(np.float32))
# clean the contours where hair-lock outlines had merged into them (rows 930-994)
cm = np.zeros((H, W), bool); cm[930:995, 540:640] = True
armink = orig[880:900, 625:640].reshape(-1, 3)[np.argmin(lum(orig[880:900, 625:640].reshape(-1, 3)))]
torink = orig[880:900, 645:660].reshape(-1, 3)[np.argmin(lum(orig[880:900, 645:660].reshape(-1, 3)))]
gm2 = gm | np.roll(gm, 1, 1) | np.roll(gm, -1, 1)
redraw_half(img, orig, lc, 930, 994, +1, 4.8, armink, clearmask=gm2 & cm)
redraw_half(img, orig, rc, 930, 994, -1, 4.8, torink, clearmask=gm2 & cm)
save(img, 's5d_gapL.png')
np.save('mask_gapL.npy', gm)
d = np.abs(img - orig).max(2) > 0.5
ys, xs = np.where(d); print('changed', d.sum(), 'bbox', xs.min(), xs.max(), ys.min(), ys.max())
