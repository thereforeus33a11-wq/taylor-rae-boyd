"""Iris colour toward the OG and a soft aqua glow spill (shared by clothed and bare).
- iris pixels (aqua, not the white star, not the dark teal ring) get shifted so their median goes from about (13,224,199) by this mask (about 12,214,187 by the reviewer mask) to
  a value that puts the reviewer-style median near the OG (22,233,210);
- a soft glow: the iris mask blurred (sigma 3 px), screen-blended in aqua at up to 38% onto the sclera and the lid skin
  within ~7 px of the iris; the black liner and lashes get at most 8% so the ink stays black."""
import numpy as np, cv2
from scipy import ndimage as ndi

TARGET = np.array([24., 240., 218.])
GLOW = np.array([60., 245., 225.])
BOXES = [(712, 252, 782, 292), (818, 252, 888, 292)]

def apply(a):
    a = a.astype(np.float32)
    out = a.copy()
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    H, W = a.shape[:2]
    box = np.zeros((H, W), bool)
    for x0, y0, x1, y1 in BOXES: box[y0:y1, x0:x1] = True
    aqua = box & (G > 120) & (B > 100) & (R < 140) & (G - R > 60)
    star = box & (R > 200) & (G > 200) & (B > 200)
    iris = ndi.binary_fill_holes(ndi.binary_closing(aqua, np.ones((3, 3)))) & box
    med = np.median(a[aqua & ~star & (G > 180)], 0)
    # weight by aqua-ness so the dark ring and AA move proportionally
    wgt = np.clip((G - R - 60) / 120, 0, 1) * aqua
    shift = TARGET - med
    out += wgt[..., None] * shift
    # glow
    m = cv2.GaussianBlur(iris.astype(np.float32), (0, 0), 3.0)
    near = cv2.dilate(iris.astype(np.uint8), np.ones((17, 17), np.uint8)) > 0
    lum = 0.299 * R + 0.587 * G + 0.114 * B
    k = np.clip(m * 0.42, 0, 0.38)
    k = np.where(lum < 70, np.minimum(k, 0.08), k) * (near & ~iris)
    scr = 255 - (255 - out) * (255 - GLOW) / 255
    out = out * (1 - k[..., None]) + scr * k[..., None]
    out = np.clip(out, 0, 255)
    new_med = np.median(out[aqua & ~star & (G > 180)], 0)
    return out, dict(before=med, after=new_med, iris_px=int(iris.sum()))
