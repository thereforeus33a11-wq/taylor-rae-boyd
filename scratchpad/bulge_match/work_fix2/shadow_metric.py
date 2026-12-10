"""Contact-shadow metric (used by fix v2 and proof v2).
contact(img, hand) -> dict. img: RGB float (frame where the figure faces image-left), hand: bool mask of the hand
(glove, thumb, fingers, nails and their outline) on rows >= 1205.
- front of fingers: rows 1400-1458, per row the hand's front-most px x_f; denim px at x_f-8..x_f-2 ('near') against
  x_f-25..x_f-12 ('far'); denim = luma < 120 and not skin.
- under the thumb: the thumb = hand px on rows 1340-1395 in front of the glove's front edge at row 1340 - 2;
  per thumb column the thumb's lowest px y_b; 'near' = rows y_b+2..y_b+8, 'far' = y_b+12..y_b+25, same denim rule.
Value = mean(near) - mean(far) in luma (per-row/column pairs, then averaged)."""
import numpy as np
from scipy import ndimage as ndi

LW = np.array([0.299, 0.587, 0.114])


def denim(img):
    L = img @ LW
    skin = (img[..., 0] > 105) & (img[..., 0] - img[..., 1] > 12) & (L > 75)
    return (L < 120) & ~skin


def contact(img, hand):
    L = img @ LW
    dn = denim(img) & ~ndi.binary_dilation(hand, iterations=1)
    fr = []
    for y in range(1400, 1459):
        xs = np.where(hand[y])[0]
        if len(xs) == 0:
            continue
        xf = xs.min()
        n_ = [L[y, x] for x in range(xf - 8, xf - 1) if dn[y, x]]
        f_ = [L[y, x] for x in range(xf - 25, xf - 11) if dn[y, x]]
        if len(n_) >= 3 and len(f_) >= 6:
            fr.append(np.mean(n_) - np.mean(f_))
    # thumb: hand px on rows 1330-1400 in front of the glove's front edge
    th = []
    gl_front = np.where(hand[1330])[0].min() if hand[1330].any() else None
    cols = []
    for x in range(700, 1000):
        ys = np.where(hand[1330:1400, x])[0]
        if len(ys) and gl_front is not None and x < gl_front - 2:
            cols.append((x, 1330 + ys.max()))
    for x, yb in cols:
        n_ = [L[y, x] for y in range(yb + 2, yb + 9) if dn[y, x]]
        f_ = [L[y, x] for y in range(yb + 12, yb + 26) if dn[y, x]]
        if len(n_) >= 3 and len(f_) >= 6:
            th.append(np.mean(n_) - np.mean(f_))
    return {'front_of_fingers': round(float(np.mean(fr)), 1) if fr else None, 'rows_used': len(fr),
            'under_thumb': round(float(np.mean(th)), 1) if th else None, 'thumb_cols_used': len(th),
            'thumb_cols': [cols[0][0], cols[-1][0]] if cols else None}
