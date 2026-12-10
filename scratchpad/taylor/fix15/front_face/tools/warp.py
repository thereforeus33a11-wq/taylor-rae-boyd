"""Thin-plate warp of the placed head layer so its neck base and shoulder joins land on v14's lines.
python warp.py placed_full.png out_full.png
Control points are (v14 point) <- (placed-gen point). Points at y <= 395 are fixed (identity): the face and upper
hair are not moved. Only the neck base, hair bottoms and shoulder tops are pulled onto v14's geometry."""
import sys, json, numpy as np, cv2
from PIL import Image
from scipy.interpolate import RBFInterpolator

src, out = sys.argv[1], sys.argv[2]
P = [  # (v14 x, v14 y) <- (gen x, gen y)
    # shoulder tops
    ((585, 450), (585, 470)), ((600, 441.5), (600, 461)), ((615, 439), (615, 457.5)), ((630, 438.5), (630, 456.5)),
    ((645, 441), (645, 457)), ((955, 439.5), (955, 459.5)), ((970, 438.5), (970, 459.5)), ((985, 439), (985, 461.5)),
    ((1000, 441.5), (1000, 466)), ((1015, 447), (1015, 474)),
    # hair bottoms over the trapezius
    ((700, 447.5), (700, 457)), ((720, 447), (720, 453)), ((870, 444), (870, 452)), ((890, 447.5), (890, 457)),
    # collarbone / neck-base line
    ((720, 468), (720, 471)), ((745, 473.5), (745, 474.5)), ((765, 479.5), (765, 477.5)), ((835, 479.5), (835, 477.5)),
    ((855, 473.5), (855, 475.5)), ((870, 470), (870, 473.5)), ((890, 465), (890, 470.5)),
    # notch
    ((800, 487), (800, 489)),
]
fixed = [(x, y) for y in (0, 120, 250, 330, 395) for x in range(450, 1151, 70)]
fixed += [(x, 395) for x in (735, 765, 835, 865)]
# far below: follow the body offset roughly (not used for pixels, keeps the spline sane)
below = [((x, 600), (x, 610)) for x in range(450, 1151, 100)]
dst = np.array([p[0] for p in P] + fixed + [b[0] for b in below], float)
srcp = np.array([p[1] for p in P] + fixed + [b[1] for b in below], float)
rbf = RBFInterpolator(dst, srcp - dst, kernel='thin_plate_spline', smoothing=0.5)
X0, Y0, X1, Y1 = 450, 0, 1150, 650
yy, xx = np.mgrid[Y0:Y1, X0:X1]
pts = np.stack([xx.ravel(), yy.ravel()], 1).astype(float)
disp = rbf(pts).reshape(Y1 - Y0, X1 - X0, 2)
# keep the top strictly fixed
w = np.clip((yy - 380) / 30.0, 0, 1)[..., None]
disp = disp * w
mapx = (xx + disp[..., 0]).astype(np.float32); mapy = (yy + disp[..., 1]).astype(np.float32)
im = np.asarray(Image.open(src).convert('RGB'))
# supersampled remap for quality
im2 = cv2.resize(im, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
mx2 = cv2.resize(mapx * 2 + 0.5, ((X1 - X0) * 2, (Y1 - Y0) * 2), interpolation=cv2.INTER_LINEAR)
my2 = cv2.resize(mapy * 2 + 0.5, ((X1 - X0) * 2, (Y1 - Y0) * 2), interpolation=cv2.INTER_LINEAR)
r = cv2.remap(im2, mx2, my2, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
r = cv2.resize(r, (X1 - X0, Y1 - Y0), interpolation=cv2.INTER_AREA)
o = im.copy(); o[Y0:Y1, X0:X1] = r
Image.fromarray(o).save(out)
np.save(out.replace('.png', '_disp.npy'), disp.astype(np.float32))
print('max disp', np.abs(disp).max(axis=(0, 1)))
