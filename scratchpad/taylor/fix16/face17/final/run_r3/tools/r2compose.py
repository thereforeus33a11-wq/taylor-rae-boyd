"""r2compose.py - fix round 2 parts drawn by compose.py on the full-frame composite (head crop coordinates).

All new pixels are vector strokes / polygons (4x supersampled, edge sigma 0.35), flat palette fills, or v14's own
pixels. No image-model pixels.
"""
import numpy as np
from scipy import ndimage as ndi

import a2
from a2 import AX, XX, YY, INK, catmull, fillc, strokec, over, mul, luma
import r1parts as R1

POCKET = np.array([181.0, 149.0, 119.0])        # b59577, the right pocket / back-hair tone
BACK_HAIR = R1.BACK_HAIR

# ---------------------------------------------------------------- R5 + R6: right hair-bottom line, lock-1 tip
SR_PTS = [(844.5, 440.3), (848.0, 441.1), (852.0, 441.9), (856.0, 442.7), (860.0, 443.4), (864.0, 444.0),
          (868.0, 444.5), (872.0, 445.0), (876.0, 445.9), (880.0, 446.6), (884.0, 447.1), (890.0, 447.35),
          (898.0, 447.4), (906.0, 447.3), (912.0, 447.0), (917.0, 446.4), (921.0, 445.5), (925.0, 444.2),
          (928.5, 442.7), (932.0, 441.4), (936.0, 441.0), (940.0, 441.2), (944.0, 441.4)]
SR_W = [(0.0, 2.6), (0.08, 3.0), (0.4, 3.1), (0.65, 2.9), (0.85, 2.9), (1.0, 2.6)]
L1_PTS = [(909.1, 418.0), (916.5, 426.0), (923.8, 432.2), (930.0, 436.2), (935.2, 437.8)]


def _line_y(C, x):
    return np.interp(x, C[:, 0], C[:, 1])


def right_bottom(cr, v14cr):
    """R5: the skin beads left above the right pocket's hair-bottom line are filled with the pocket tone.
    R6: the line runs as one stroke from the neck contour through the lock-1 tip to v14's line at the strap;
    lock 1 now closes to a point at tip A (its lower edge L1 sweeps from the inner edge to A, like lock 2's L2)
    and the back hair shows in the notch under it; below the line the shoulder is v14's own."""
    S = catmull(SR_PTS, n_per=8)
    ly = _line_y(S, XX)
    # (1) pocket: skin-coloured pixels above the line, right of the neck contour, left of the inner lock edge
    xi = np.interp(YY, R1.INNER_R[:, 1], R1.INNER_R[:, 0])
    rg = cr[..., 0] - cr[..., 1]
    reg = (XX > AX + R1.neck_hw(YY) + 1.6) & (XX < 918.0) & (YY > 424.0) & (YY < ly - 0.9) & (XX < xi - 0.8)
    w = np.clip((rg - 40.0) / 22.0, 0, 1) * reg
    cr = over(cr, POCKET, w)
    # (2) below the line, from x 913 on: v14's own shoulder (skin / strap) - v14's line runs the same path there
    below = (XX >= 913.0) & (XX <= 946.0) & (YY > ly + 0.6) & (YY < 452.0)
    cr = np.where(below[..., None], v14cr, cr)
    # (3) the notch under lock 1: back hair between the inner edge (xi) and L1, down to the line
    L1 = catmull(L1_PTS, n_per=12)
    seg = S[(S[:, 0] >= 912.0) & (S[:, 0] <= 936.5)][::-1]
    xs_up = np.linspace(440.0, 418.0, 23)
    xil = np.stack([np.interp(xs_up, R1.INNER_R[:, 1], R1.INNER_R[:, 0]) + 1.1, xs_up], 1)
    poly = np.vstack([L1, [[936.4, 440.2]], seg + [0.0, -0.4], [[912.5, 446.0], [914.6, 440.5]], xil[1:]])
    cr = over(cr, BACK_HAIR, fillc(poly))
    # (4) inks: L1 (lock 2's L2 profile), then the hair-bottom line on top
    cr = over(cr, INK, strokec(L1, [(0, 0.25), (0.25, 1.3), (0.7, 1.6), (1, 1.7)]))
    cr = over(cr, INK, strokec(S, SR_W))
    return cr


def right_mask():
    """Pixels the right-bottom fix may change outside the v16 mask (hair outline: the line + the lock tip)."""
    S = catmull(SR_PTS, n_per=8)
    ly = _line_y(S, XX)
    return (XX >= 924.0) & (XX <= 946.0) & (YY >= 434.0) & (YY <= ly + 2.4)


# ---------------------------------------------------------------- R7: left shoulder / hair-bottom line
SL_PTS = [(598.0, 442.3), (602.0, 441.1), (606.0, 440.2), (610.0, 439.5), (614.0, 439.1), (618.0, 438.85),
          (622.0, 438.7), (626.0, 438.65), (630.0, 438.7), (634.0, 438.85), (638.0, 439.1), (642.0, 439.5),
          (646.0, 440.1), (650.5, 440.9)]
SL_W = 3.2


def left_shoulder(cr, v14cr):
    """R7: the line where the left hair meets the shoulder is re-inked as one stroke on v14's own centreline (no
    offset copy, no raised block). Above it the hair runs straight down to the line (each column's hair tone is
    continued down from row 433); below it, from x 634 on, the shirt / skin is v14's own."""
    S = catmull(SL_PTS, n_per=8)
    ly = _line_y(S, XX)
    ys = YY[:, 0]
    i433 = int(np.nonzero(ys == 433)[0][0])
    hair_col = np.broadcast_to(cr[i433][None], cr.shape)
    cols = (XX >= 610.0) & (XX <= 652.0)
    above = cols & (YY >= 434.0) & (YY <= ly + 0.6)
    cr = np.where(above[..., None], hair_col, cr)
    below = (XX >= 634.0) & (XX <= 652.0) & (YY > ly + 0.6) & (YY < 452.0)
    cr = np.where(below[..., None], v14cr, cr)
    cr = over(cr, INK, strokec(S, [(0, SL_W), (1, SL_W)]))
    return cr


def left_mask():
    S = catmull(SL_PTS, n_per=8)
    ly = _line_y(S, XX)
    return (XX >= 634.0) & (XX <= 652.0) & (YY >= 434.0) & (YY <= ly + 2.4)


# ---------------------------------------------------------------- chin: hard cel shadow on the neck
CHIN_MUL = np.array([0.833, 0.786, 0.791])    # neck (186,117,91) -> (155,92,72)
CHIN_TIP_Y = 460.0
CHIN_ARM_Y = 440.0


def chin_cel(cr):
    """The soft airbrush gradient under the chin is gone (r1parts SOFT_CHIN False); a hard cel shadow fills the
    neck between the neck contours from the jaw band down to a V whose point is on the axis at y 460, its arms
    meeting the contours at y 440."""
    hw_arm = float(R1.neck_hw(CHIN_ARM_Y))
    k = (CHIN_TIP_Y - CHIN_ARM_Y) / hw_arm
    far = 70.0
    poly = np.array([[AX - far, 360.0], [AX + far, 360.0], [AX + far, CHIN_ARM_Y - k * (far - hw_arm)],
                     [AX, CHIN_TIP_Y], [AX - far, CHIN_ARM_Y - k * (far - hw_arm)]])
    cov = fillc(poly)
    hw = R1.neck_hw(YY)
    side = np.clip(hw - 1.0 - np.abs(XX - AX) + 0.5, 0, 1)
    top = np.clip(YY - (R1.jaw_lo(XX) - 1.2) + 0.5, 0, 1)
    return mul(cr, CHIN_MUL, cov * side * top)


# ---------------------------------------------------------------- blush hatching
BLUSH_COL = np.array([175.0, 85.0, 75.0])
BLUSH_A = 0.55
BLUSH_C = {-1: (729.5, 309.0), 1: (869.5, 309.0)}


def blush_cov():
    """5 short parallel strokes per cheek (0.9 px, 9 px long), 30 deg, rising towards the outer cheek."""
    cov = np.zeros(XX.shape)
    ang = np.deg2rad(30.0)
    for side, (cx, cy) in BLUSH_C.items():
        u = np.array([side * np.cos(ang), -np.sin(ang)])      # inner-lower -> outer-upper
        for j, dx in enumerate((-11.0, -5.5, 0.0, 5.5, 11.0)):
            c = np.array([cx + dx, cy + (0.6 if j % 2 else 0.0)])
            L = 9.0 if j in (1, 2, 3) else 8.0
            P0, P1 = c - u * L / 2, c + u * L / 2
            C = np.stack([np.linspace(P0[0], P1[0], 12), np.linspace(P0[1], P1[1], 12)], 1)
            cov = np.maximum(cov, strokec(C, [(0, 0.45), (0.2, 0.9), (0.8, 0.9), (1, 0.45)]))
    return cov


def blush(cr, keep):
    """Hatching under the hair (clipped to skin, kept off hair / ink) and under the freckles (`keep` pixels are
    restored afterwards)."""
    Y_ = luma(cr)
    skin = ((cr[..., 0] - cr[..., 2]) > 50) & ((cr[..., 0] - cr[..., 1]) > 40) & (Y_ > 95) & (Y_ < 235)
    hairish = R1.hairish(cr) | (Y_ < 95)
    clip = skin & ~ndi.binary_dilation(hairish, iterations=1)
    clip = ndi.gaussian_filter(clip.astype(float), 0.4) * clip
    out = over(cr, BLUSH_COL, blush_cov() * BLUSH_A * clip)
    return np.where(keep[..., None], cr, out)
