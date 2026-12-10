"""r1parts.py - fix round 1 parts for the v17face front head (drawn on the head crop by top.py).

All new work is vector (supersampled polygons / variable-width strokes at v14's ink edge, sigma 0.35) or flat cel
repaints from neighbouring colours; no image-model pixels.
"""
import os

import cv2
import numpy as np
from scipy import ndimage as ndi
from scipy.interpolate import PchipInterpolator

import a2
from a2 import (OX, OY, CW, CH, SH, AX, XX, YY, INK, luma, catmull, resample, normals, profile, sub, offset, fillc,
                strokec, over, mul, lock_poly, norm_fill, poly_mask, HAIR, HAIR_MID, HAIR_SH, HAIR_SH2, HAIR_HL,
                RIM_R, RIM_R2, RIM_L, SKIN_SH_MUL)


def smooth01(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


# ===================================================================== jaw, chin shadow, neck
# jaw centreline (the face contour) y at |x - AX| = dx: symmetric, smoothed from the measured r1 jaw line (outer part)
# and the chin V (inner part); one continuous curve from the cheek to the chin point
_JDX = np.array([0.0, 1.2, 4.0, 8.0, 12.0, 20.0, 28.0, 36.0, 44.0, 52.0, 61.0, 67.5, 73.5, 80.0])
_JY = np.array([411.0, 410.4, 408.6, 406.4, 404.6, 400.5, 395.9, 390.8, 385.0, 378.7, 371.2, 364.6, 357.4, 349.6])
_J = PchipInterpolator(_JDX, _JY)
# total band width (jaw line + chin cast shadow), measured perpendicular-ish (vertical): heavy V at the point,
# tapering smoothly along the jaw past the neck edge to the plain jaw line (no step)
_TDX = np.array([0.0, 6.0, 12.0, 20.0, 28.0, 33.0, 37.0, 44.0, 52.0, 60.0, 70.0, 80.0])
_TW = np.array([11.6, 11.3, 10.6, 9.0, 6.6, 5.6, 5.0, 3.7, 3.0, 2.75, 2.6, 2.5])
SOFT_CHIN = False
J_UP = 1.35                    # upper half-width of the plain jaw line (the shadow grows downwards)


def jaw_c(x):
    return _J(np.clip(np.abs(np.asarray(x, float) - AX), 0, 80))


def jaw_lo(x):
    dx = np.clip(np.abs(np.asarray(x, float) - AX), 0, 80)
    return _J(dx) - J_UP + np.interp(dx, _TDX, _TW)


def jaw_hi(x):
    return jaw_c(x) - J_UP


NECK_Y = np.array([388, 392, 418, 432, 444, 458], float)
NECK_HW = np.array([37.0, 36.0, 37.2, 39.5, 43.0, 44.8])


def neck_hw(y):
    return np.interp(y, NECK_Y, NECK_HW)


def quad_fit(img, known, cy=420.0):
    ky, kx = np.nonzero(known)

    def basis(x, y):
        u, v = (x - AX) / 50.0, (y - cy) / 50.0
        return np.stack([np.ones_like(u), u, v, u * u, u * v, v * v], -1)
    A_ = basis(XX[ky, kx], YY[ky, kx])
    keep = np.ones(len(ky), bool)
    for _ in range(2):
        coefs = []
        for c in range(3):
            coef, *_ = np.linalg.lstsq(A_[keep], img[ky[keep], kx[keep], c], rcond=None)
            coefs.append(coef)
        pred = np.stack([A_ @ cf for cf in coefs], -1)
        res = np.abs(pred - img[ky, kx]).max(-1)
        keep = res < max(np.percentile(res, 80), 3.0)
    Ar = basis(XX, YY)
    return np.stack([Ar @ cf for cf in coefs], -1)


def hairish(img):
    Y = luma(img)
    rb = img[..., 0] - img[..., 2]
    return (Y > 125) & (rb > 20) & (rb < 95) & ((img[..., 0] - img[..., 1]) < 42)


def part_jaw_neck(img):
    """The chin / jaw / neck junction rebuilt (reviewers Q4, 'bat-wing', D1, Q2/D5, Q5, flat neck):
    * one continuous jaw stroke per side from the cheek to the chin point, thin (2.5-3 px) on the cheek, swelling
      smoothly into the heavy black V (11.6 px at the point); no step at the neck edge;
    * the neck lines start UNDER the band's lower edge (no spur, no nub), the corners are refilled (face skin above
      the jaw, neck skin inside the neck, pocket hair outside);
    * the hair pockets beside the neck: flat hair-shadow tone, two crisp tapered strands per side;
    * the neck: one clean fitted surface, a shaped cast shadow under the V (darker under the chin, lighter towards
      the collar) and two thin tapered inner neck lines converging towards the jugular notch."""
    Y_ = luma(img)
    dx = np.abs(XX - AX)
    jc = jaw_c(XX)
    jl = jaw_lo(XX)
    hw = neck_hw(YY)
    span_l = (XX >= 738.5) & (XX <= AX)            # left: the jaw comes out from under the big lock at x ~738
    span_r = (XX > AX) & (XX <= AX + 70.5)         # right: the old line is kept beyond dx 70 (the new one overlaps)
    span = span_l | span_r
    # ---- 1. face skin above the jaw (old jaw line erased; from the lit skin 6..14 px above it)
    above = span & (YY > jc - 6.0) & (YY <= jc + 0.6)
    known_f = (YY < jc - 6.0) & (YY > jc - 14.0) & (dx < 76) & (Y_ > 130) & ((img[..., 0] - img[..., 2]) > 50)
    known_f &= ~hairish(img)
    img = np.where(above[..., None], norm_fill(img, known_f, above, sigmas=(1.5, 3, 6, 12)), img)
    # ---- 2. neck skin up to the neck lines' centre: one smooth fitted surface (old V, old line spurs gone)
    inside = dx < hw + 0.3
    zone = inside & (YY > jc - 0.5) & (YY < 456)
    oldV = (YY < 426) & (dx < 44)
    known_n = (dx < hw - 5) & ~oldV & (YY > 404) & (YY < 452) & (Y_ > 95)
    fit = quad_fit(img, known_n)
    a = np.clip(np.minimum(hw + 0.3 - dx, 1.0), 0, 1) * zone
    img = img * (1 - a[..., None]) + fit * a[..., None]
    # ---- 3. pocket side of the neck lines and the jaw corners: hair from the pocket beside
    Y_ = luma(img)
    for side in (-1, 1):
        sd = (XX - AX) * side > 0
        ring = sd & (dx >= hw + 0.3) & (dx < hw + 4.0) & (YY > jc - 0.5) & (YY < 452)
        corner = sd & (dx >= hw + 0.3) & (dx < hw + 14) & (YY > jc - 0.5) & (YY < 418) & span
        bad = ring | (corner & ~hairish(img))
        kn = sd & hairish(img) & (dx > hw + 5) & (dx < hw + 30) & (YY > 392) & (YY < 438) & ~bad
        img = np.where(bad[..., None], norm_fill(img, kn, bad, sigmas=(2, 4, 8, 16)), img)
    # ---- 4. the hair pockets (flat tone + crisp strands)
    img = part_pockets(img)
    # ---- 5. shaped chin cast shadow on the neck: darker just under the V, lighter towards the collar
    # round 2: the soft airbrush shadow is gone; compose.py paints a hard-edged cel chin shadow instead
    if SOFT_CHIN:
        d_below = YY - jl
        sh = np.clip(1 - d_below / 26.0, 0, 1) ** 1.6 * (d_below > -2)
        sh *= np.clip((hw - 1.4 - dx) / 6.0, 0, 1) * (YY < 452)
        sh = cv2.GaussianBlur(sh.astype(np.float32), (0, 0), 1.2).astype(float) * (dx < hw)
        img = mul(img, np.array([0.86, 0.80, 0.80]), sh)
    # ---- 6. inner neck lines (thin, tapered, symmetric, converging towards the jugular notch)
    for side in (-1, 1):
        x0 = AX + side * 15.0
        y0 = float(jaw_lo(x0)) - 0.8
        pts = [(x0, y0), (AX + side * 13.6, y0 + 9.0), (AX + side * 11.4, y0 + 19.0), (AX + side * 8.6, y0 + 29.0),
               (AX + side * 6.2, y0 + 36.0)]
        C = catmull(pts, n_per=14)
        img = over(img, INK, strokec(C, [(0, 0.5), (0.12, 1.25), (0.55, 1.15), (0.85, 0.6), (1, 0.0)]) *
                   (YY < 450))
    # ---- 7. neck edge lines, starting under the band's lower edge
    for side in (-1, 1):
        xs0 = AX + side * 36.6
        y0 = float(jaw_lo(xs0)) - 1.2
        pts = [(AX + side * 36.4, y0), (AX + side * 36.6, max(y0 + 6, 404.0)), (AX + side * 37.2, 418.0),
               (AX + side * 39.5, 432.0), (AX + side * 43.0, 444.0), (AX + side * 44.5, 452.0),
               (AX + side * 44.8, 458.0)]
        C = catmull(pts, n_per=16)
        img = over(img, INK, strokec(C, [(0, 2.6), (0.15, 2.7), (0.6, 2.6), (0.85, 2.0), (1, 0.6)]))
    # ---- 8. the jaw band (one closed vector shape: upper edge = the jaw contour, lower edge = the shadow)
    xsL = np.linspace(726.0, AX, 220)            # round 1 final: on to where the lock's lower edge crosses it
    xsR = np.linspace(AX, AX + 74.5, 220)[1:]
    xs = np.concatenate([xsL, xsR])
    upper = np.stack([xs, jaw_hi(xs)], 1)
    lower = np.stack([xs, jaw_lo(xs)], 1)
    rt = np.array([[AX + 76.5, float(jaw_c(AX + 76.5))]])
    poly = np.vstack([upper, rt, lower[::-1]])
    cov = fillc(poly)
    lockpx = ndi.binary_dilation(hairish(img) & (XX < 742) & (YY < 384) & (YY < jaw_c(XX) - 1.0), iterations=1)
    img = over(img, INK, cov * (1 - lockpx))
    img = part_neck_strip(img)
    return img


# ===================================================================== hair pockets beside the neck
# pocket boundaries (measured centrelines of the lines that stay)
POCKET_L_OUT = np.array([[731.0, 355.0], [722.5, 367.0], [718.5, 373.0], [714.5, 379.0], [711.0, 385.0],
                         [707.5, 391.0], [707.0, 397.0], [704.0, 403.0], [702.0, 409.0], [700.5, 415.0],
                         [697.0, 425.0], [694.0, 436.0], [692.0, 450.0]])
HB_L = np.array([[690.0, 447.0], [714.0, 447.0], [720.0, 447.0], [726.0, 445.5], [732.0, 445.5], [738.0, 444.0],
                 [744.0, 443.0], [750.0, 440.5], [757.0, 439.5]])
HB_R = np.array([[842.0, 437.5], [846.0, 438.5], [852.0, 440.0], [858.0, 441.5], [864.0, 443.0], [870.0, 444.0],
                 [876.0, 445.5], [882.0, 447.0], [906.0, 447.0], [915.0, 447.0]])
INNER_R = np.array([[885.6, 253.0], [887.6, 268.0], [889.2, 287.0], [890.5, 304.0], [892.5, 316.0],
                    [894.5, 328.0], [896.0, 340.0], [897.5, 352.0], [899.5, 364.0], [900.5, 376.0],
                    [902.5, 388.0], [904.5, 400.0], [907.5, 412.0], [910.5, 424.0], [913.0, 433.0],
                    [915.0, 440.0]])
CHEEK_R = np.array([[891.0, 329.0], [887.0, 334.0], [883.0, 340.0], [880.0, 346.0], [876.5, 352.0],
                    [872.5, 358.0]])


def pocket_regions(img=None, margin=2.0):
    """Geometric pocket regions (shadowed hair between the jaw band / neck line / hair-bottom line / lock edges),
    keeping `margin` px from the centrelines of the boundary lines that stay."""
    hw = neck_hw(YY)
    jl = jaw_lo(XX)
    xo = np.interp(YY, POCKET_L_OUT[:, 1], POCKET_L_OUT[:, 0])
    hbl = np.interp(XX, HB_L[:, 0], HB_L[:, 1])
    left = (XX > xo + margin) & (XX < AX - hw - 0.3) & (YY > jl - 1.0) & (YY < hbl - margin) & (YY > 352)
    xi = np.interp(YY, INNER_R[:, 1], INNER_R[:, 0])
    hbr = np.interp(XX, HB_R[:, 0], HB_R[:, 1])
    xc = np.interp(YY, CHEEK_R[:, 1], CHEEK_R[:, 0])
    top_ok = np.where(XX < 872.5, YY > jl - 1.0, XX > xc + margin)
    right = (XX > AX + hw + 0.3) & (XX < xi - margin) & top_ok & (YY < hbr - margin) & (YY > 326)
    return {-1: left, 1: right}


POCKET_STRANDS = {
    -1: [[(737.0, 375.0), (734.6, 392.0), (732.2, 410.0), (730.2, 427.0), (729.0, 445.5)],
         [(749.0, 398.0), (747.2, 412.0), (745.0, 427.0), (742.8, 443.5)]],
    1: [[(866.5, 366.0), (869.2, 386.0), (872.0, 405.0), (874.8, 425.0), (876.4, 445.5)],
        [(855.0, 392.0), (857.0, 408.0), (859.6, 425.0), (862.0, 442.5)]],
}


def part_pockets(img, regs=None):
    """Q2 / D5: r1's soft, kinked doubled strand pairs in the pockets are replaced by the flat hair-shadow tone and
    two crisp tapered strands per side (smooth curves along v15's path, tips running into the hair-bottom line)."""
    if regs is None:
        regs = pocket_regions(img)
    Y_ = luma(img)
    for side, reg in regs.items():
        if reg.sum() < 50:
            continue
        core = ndi.binary_erosion(reg, iterations=2) & (Y_ > 120)
        tone = np.median(img[core & (Y_ > np.percentile(Y_[core], 40))], axis=0)
        a = cv2.GaussianBlur(reg.astype(np.float32), (0, 0), 0.5).astype(float) * ndi.binary_dilation(reg)
        a = np.maximum(a, reg)
        img = img * (1 - a[..., None]) + tone[None, None, :] * a[..., None]
        clip = cv2.GaussianBlur(ndi.binary_dilation(reg, iterations=2).astype(np.float32), (0, 0), 0.6)
        for pts in POCKET_STRANDS[side]:
            C = catmull(pts, n_per=14)
            img = over(img, INK, strokec(C, [(0, 0.2), (0.14, 1.2), (0.6, 1.25), (0.9, 0.7), (1, 0.15)]) * clip)
    return img


def part_neck_strip(img):
    """Q5: the lavender-grey strip under the right hair-bottom line (r1's rim colour) becomes neck-shadow skin."""
    box = (XX >= 840) & (XX <= 884) & (YY >= 434) & (YY <= 452)
    Y_ = luma(img)
    lav = box & ((img[..., 2] - img[..., 0]) > -45) & (Y_ > 110) & (Y_ < 225)
    lav = ndi.binary_dilation(lav, iterations=1) & box & (Y_ > 70)
    known = box & ~lav & ((img[..., 0] - img[..., 2]) > 55) & (Y_ > 90) & (YY > 441)
    return np.where(lav[..., None], norm_fill(img, known, lav, sigmas=(1.5, 3, 6, 12)), img)


# ===================================================================== ear flaps (D9 / ears)
EAR_L_POLY = [(704.6, 310.8), (701.6, 315.6), (699.6, 319.8), (697.9, 323.5), (697.6, 327.0), (700.0, 329.6),
              (703.5, 332.0), (707.5, 334.6), (711.0, 337.0), (712.8, 339.0), (712.0, 330.0), (708.0, 318.0)]
EAR_L_EDGE = [(703.4, 309.5), (705.2, 316.0), (707.2, 323.0), (709.4, 330.0), (711.6, 336.5), (714.4, 342.5)]
CHEEK_R_UP = [(890.6, 300.0), (891.4, 308.0), (891.6, 314.0), (890.8, 320.0), (889.4, 325.0), (887.6, 330.0),
              (885.8, 335.0), (883.4, 340.0), (881.0, 345.0)]
INNER_R_UP = [(891.6, 312.0), (892.8, 318.0), (893.6, 324.0), (894.4, 330.0), (895.4, 336.0), (896.2, 342.0),
              (896.8, 347.0)]


def part_ears(img):
    """D9 / ears: the unequal skin flaps (ear tips) between the cheek outline and the hair are tucked under the hair:
    filled with the neighbouring hair-shadow tone, the flap's outer line removed, the cheek outline re-inked as one
    crisp line, so the hair meets the cheek flush on both sides (7570699c)."""
    Y_ = luma(img)
    hk = hairish(img)
    # ---- left
    box = (XX >= 690) & (XX <= 703) & (YY >= 326) & (YY <= 346) & hk & (Y_ > 120)
    tone = np.median(img[box], axis=0)
    Ce = catmull(EAR_L_EDGE, n_per=10)
    xe = np.interp(YY, Ce[:, 1], Ce[:, 0])
    reg = fillc(EAR_L_POLY) * np.clip(xe - 0.6 - XX + 0.5, 0, 1)
    img = over(img, tone, reg)
    # r1's lilac reflected-light rim along the cheek on the skin side reads as a halo: shaded cheek skin there
    strip = (YY >= 294) & (YY <= 344) & (XX > xe + 0.9) & (XX < xe + 5.0)
    lil = strip & ((img[..., 2] - img[..., 1]) > -22) & (Y_ > 110)
    lil = ndi.binary_dilation(lil, iterations=1) & strip & (Y_ > 90)
    kn = (YY >= 290) & (YY <= 348) & (XX > xe + 4.0) & (XX < xe + 9.0) & ~lil & ((img[..., 0] - img[..., 2]) > 70)
    img = np.where(lil[..., None], norm_fill(img, kn, lil, sigmas=(1.5, 3, 6)), img)
    img = over(img, INK, strokec(Ce, [(0, 1.6), (0.15, 2.2), (0.85, 2.3), (1, 2.3)]))
    # ---- right: the wedge between the cheek line and the curtain's inner edge (318..334), pocket tone
    Cc = catmull(CHEEK_R_UP, n_per=10)
    Ci = catmull(INNER_R_UP, n_per=10)
    xc = np.interp(YY, Cc[:, 1], Cc[:, 0])
    xi = np.interp(YY, Ci[:, 1], Ci[:, 0])
    box = (XX >= 880) & (XX <= 893) & (YY >= 345) & (YY <= 370) & hk & (Y_ > 120)
    tone = np.median(img[box], axis=0)
    wedge_ = (YY >= 316) & (YY <= 346) & (XX > xc + 0.4) & (XX < xi - 0.4)
    img = np.where(wedge_[..., None], tone[None, None, :], img)
    img = over(img, INK, strokec(Cc, [(0, 2.0), (0.3, 2.1), (1, 2.2)]) * (YY > 304))
    img = over(img, INK, strokec(Ci, [(0, 1.2), (0.25, 1.8), (1, 1.9)]))
    return img


# ===================================================================== D2 / V2: right curtain split into 3 locks
BACK_HAIR = np.array([181.0, 148.0, 119.0])      # the pockets' flat back-hair tone (notches between lock tips)


def _inward(D, side):
    N = normals(D)
    flip = (N[:, 0] * (-side)) < 0
    N[flip] *= -1
    return N


def _t_at(C, y):
    """Arc fraction of the first point of dense polyline C at or below row y."""
    D, s = resample(np.asarray(C, float), 0.25)
    i = int(np.argmax(D[:, 1] >= y)) if (D[:, 1] >= y).any() else len(D) - 1
    return s[i] / s[-1]


def _sub_y(C, y0, y1):
    D, _ = resample(np.asarray(C, float), 0.25)
    return D[(D[:, 1] >= y0) & (D[:, 1] <= y1)]


def rim_band(img, C, knots_y, side, col, col2=None, ink_w=2.7):
    """Rim band just inside contour C (side +1 right / -1 left: inward = towards the axis); width knots given
    against row y [(y, w)]."""
    D, s = resample(np.asarray(C, float), 0.25)
    if len(D) < 4:
        return img
    N = _inward(D, side)
    ky = np.array([k[0] for k in knots_y], float)
    kw = np.array([k[1] for k in knots_y], float)
    rw = np.interp(D[:, 1], ky, kw)
    iw = np.broadcast_to(np.asarray(ink_w, float), (len(D),))
    R = D + N * (iw / 2 + rw / 2 - 0.3)[:, None]
    cov, _ = a2.stroke_coverage(R - [OX, OY], rw, SH, ss=4, edge_sigma=0.45)
    img = over(img, col, cov)
    if col2 is not None:
        R2 = D + N * (iw / 2 + rw + 0.2)[:, None]
        cov2, _ = a2.stroke_coverage(R2 - [OX, OY], np.minimum(rw, 1.3) * 0.9, SH, ss=4, edge_sigma=0.45)
        img = over(img, col2, cov2 * 0.6)
    return img


def ink_y(img, C, knots_y, col=INK):
    """Ink stroke along C with width knots given against row y."""
    D, s = resample(np.asarray(C, float), 0.1)
    ky = np.array([k[0] for k in knots_y], float)
    kw = np.array([k[1] for k in knots_y], float)
    w = np.interp(D[:, 1], ky, kw)
    cov, _ = a2.stroke_coverage(D - [OX, OY], w, SH, ss=4, edge_sigma=a2.EDGE_SIGMA)
    return over(img, col, cov)


def spike(img, spine, w0, col=HAIR_SH, clip=None):
    """A hard cel shadow spike: wide at the spine's start, tapering to a point at its end."""
    poly, _, _, _ = lock_poly(spine, [(0, w0), (0.35, w0 * 0.8), (1, 0.0)])
    cov = fillc(poly)
    if clip is not None:
        cov = cov * clip
    return over(img, col, cov)


def right_curtain_geom(xs):
    xo = lambda y: float(xs(1, y))
    C1 = catmull([(xo(238), 238.0), (xo(248), 248.0), (xo(256) - 0.2, 256.0), (xo(261) - 1.4, 261.0),
                  (xo(266) - 3.1, 266.0), (xo(271) - 4.6, 271.0), (953.8, 280.0), (950.6, 292.0), (948.2, 308.0),
                  (946.8, 330.0), (946.6, 356.0), (946.4, 380.0), (945.2, 398.0), (943.4, 412.0), (940.6, 425.0),
                  (935.2, 437.8)], n_per=14)
    D1, _ = resample(C1, 0.25)
    x1 = lambda y: float(np.interp(y, D1[:, 1], D1[:, 0]))
    C2 = catmull([(x1(271.5) + 0.25, 271.5), (xo(276) - 2.7, 276.0), (xo(282) - 0.9, 282.0), (xo(290), 290.0),
                  (xo(305), 305.0), (xo(320), 320.0), (xo(333), 333.0), (xo(340) - 0.2, 340.0),
                  (xo(345) - 1.5, 345.0), (xo(350) - 3.4, 350.0), (xo(355) - 5.2, 355.0), (968.9, 366.0),
                  (970.1, 380.0), (972.2, 395.0), (974.3, 409.0), (974.4, 421.0), (972.6, 430.5), (970.0, 437.8)],
                 n_per=14)
    D2, _ = resample(C2, 0.25)
    x2 = lambda y: float(np.interp(y, D2[:, 1], D2[:, 0]))
    C3 = catmull([(x2(356.0) + 0.25, 356.0), (xo(361) - 2.6, 361.0), (xo(367) - 0.9, 367.0), (xo(375), 375.0),
                  (xo(390), 390.0), (xo(405), 405.0), (xo(420), 420.0), (xo(430), 430.0), (xo(438), 438.0)],
                 n_per=14)
    L2 = catmull([(x1(410.0) + 0.1, 410.0), (948.6, 420.6), (955.4, 429.0), (962.8, 434.6), (970.0, 437.8)], n_per=12)
    L3 = catmull([(x2(412.0) + 0.1, 412.0), (978.6, 421.4), (985.4, 429.0), (993.4, 434.6), (1002.0, 437.8)],
                 n_per=12)
    return dict(C1=C1, C2=C2, C3=C3, L2=L2, L3=L3, x1=x1, x2=x2, xo=xo)


def part_right_curtain(img, bg, xs):
    """D2 / V point 2: the lit right curtain (r1's soft strands, Q6 flecks) is repainted flat and split into three
    overlapping locks: lock 1 (inner, in front) ends in tip A, lock 2 emerges from behind it at a silhouette cusp at
    y ~265 and ends in tip B, lock 3 emerges from behind lock 2 at a cusp at y ~350 and ends in tip C (the outline's
    end). Separations are S-curved tapered ink strokes; between the tips the back hair shows (notches). Hard cel
    shadows (inner band + pointed strand shadows, cast shadows along the separations), fine highlights, two crisp
    strand lines, two loose strands leaving the contour. All vector; the rim band is redrawn inside each lock."""
    G = right_curtain_geom(xs)
    C1, C2, C3, L2, L3, x1, x2, xo = (G[k] for k in ('C1', 'C2', 'C3', 'L2', 'L3', 'x1', 'x2', 'xo'))
    ys = YY[:, 0]
    xi = np.interp(ys, INNER_R[:, 1], INNER_R[:, 0])
    xi = np.where(ys < 253, 888.0, xi)
    xov = xs(1, ys)
    y_top = 250.5
    rows = (ys > y_top) & (ys < 436.6)
    a_in = np.clip(XX - (xi[:, None] + 1.25), 0, 1)
    a_out = np.clip((xov[:, None] - 1.0) - XX, 0, 1)
    A = a_in * a_out * rows[:, None]
    img = over(img, HAIR, A)
    hair = A > 0.5
    # ---- cel shadows
    # lock 1: band along the inner edge, growing downwards, with two pointed strand shadows rising out of it
    bw = np.interp(ys, [251, 275, 320, 370, 410, 437], [2.5, 4.0, 6.0, 8.0, 10.5, 12.0])
    band = np.clip((xi[:, None] + 1.0 + bw[:, None]) - XX, 0, 1) * A
    img = over(img, HAIR_SH, band)
    img = spike(img, [(912.0, 400.0), (910.0, 370.0), (907.0, 338.0), (903.0, 306.0)], 6.0, clip=A)
    img = spike(img, [(926.0, 437.0), (925.5, 418.0), (923.0, 396.0), (919.5, 372.0)], 7.0, clip=A)
    # lock 2: cast shadow of lock 1 along the separation (lock 2 side), and a strand shadow up from its tip
    S1 = _sub_y(C1, 276.0, 409.0)
    img = a2_wedge(img, S1, +1, 0.0, 1.0, 5.2, sharp=0.55, clip=A)
    img = spike(img, [(962.0, 436.0), (960.0, 420.0), (959.0, 402.0), (959.5, 384.0)], 5.0, clip=A)
    # lock 3: cast shadow of lock 2 along its separation
    S2 = _sub_y(C2, 358.0, 411.0)
    img = a2_wedge(img, S2, +1, 0.0, 1.0, 4.6, sharp=0.6, clip=A)
    # ---- highlights (fine streaks, light from the right)
    for pts, w in (([(935.0, 262.0), (937.5, 285.0), (938.6, 310.0), (938.8, 334.0)], 2.2),
                   ([(939.0, 350.0), (940.0, 372.0), (939.5, 392.0)], 1.6),
                   ([(958.0, 318.0), (957.0, 340.0), (957.4, 360.0)], 1.5), ([(966.0, 376.0), (967.2, 392.0), (968.0, 404.0)], 1.4)):
        C = catmull(pts, n_per=12)
        img = over(img, HAIR_HL, strokec(C, [(0, 0.2), (0.3, w), (0.7, w * 0.8), (1, 0.1)]) * A)
    # ---- strand lines (crisp, tapered both ends)
    for pts, w in (([(899.0, 300.0), (903.6, 330.0), (907.4, 360.0), (910.6, 388.0)], 1.05),
                   ([(924.0, 276.0), (927.0, 305.0), (929.4, 336.0), (931.0, 366.0), (931.6, 386.0)], 1.0),
                   ([(936.6, 394.0), (934.6, 410.0), (931.4, 425.0)], 0.9)):
        C = catmull(pts, n_per=14)
        img = over(img, INK, strokec(C, [(0, 0.15), (0.15, w), (0.75, w * 0.9), (1, 0.1)]) * A)
    # ---- notches between the tips: back hair
    for Ca, Lb, yj in ((C1, L2, 410.0), (C2, L3, 412.0)):
        Ua = _sub_y(Ca, yj, 438.0)
        Ub = _sub_y(Lb, yj, 438.0)
        poly = np.vstack([Ua, [[Ua[-1, 0], 440.0], [Ub[-1, 0], 440.0]], Ub[::-1]])
        img = over(img, BACK_HAIR, fillc(poly) * rows[:, None])
    # ---- silhouette cusps: background in the notch between the two locks' contours
    for Ca, Cb, ya, yq, yb in ((C1, C2, 254.0, 271.5, 285.0), (C2, C3, 338.0, 356.0, 370.0)):
        P_ = np.vstack([_sub_y(Ca, ya, yq), _sub_y(Cb, yq, yb),
                        [[xo(yb) + 2.2, yb], [xo(ya) + 2.2, ya]]])
        img = over(img, bg, fillc(P_))
    # ---- rim bands
    img = rim_band(img, _sub_y(C1, 236.0, 268.0), [(236, 5.5), (257, 5.3), (262, 2.5), (267.5, 0.0)], 1, RIM_R, RIM_R2)
    img = rim_band(img, _sub_y(C2, 271.5, 354.0),
                   [(271.5, 0.0), (277, 2.8), (284, 5.3), (338, 5.4), (344, 3.0), (352, 0.0)], 1, RIM_R, RIM_R2)
    img = rim_band(img, C3, [(356.0, 0.0), (362, 3.0), (369, 5.3), (438, 5.0)], 1, RIM_R, RIM_R2)
    # ---- inks
    img = ink_y(img, C1, [(238, 2.6), (256, 2.6), (264, 2.1), (272, 1.6), (290, 1.35), (395, 1.35), (412, 1.6),
                          (430, 1.5), (437.8, 0.8)])
    img = ink_y(img, C2, [(271.5, 0.3), (276, 1.3), (284, 2.6), (338, 2.7), (347, 2.1), (356, 1.6), (372, 1.35),
                          (405, 1.45), (425, 1.55), (437.8, 0.8)])
    img = ink_y(img, C3, [(356.0, 0.3), (361, 1.4), (368, 2.8), (400, 3.0), (438, 3.3)])
    for Lc in (L2, L3):
        img = over(img, INK, strokec(Lc, [(0, 0.25), (0.25, 1.3), (0.7, 1.6), (1, 1.7)]))
    # ---- loose strands leaving the contour (thin tapered ink, rooted in the outline)
    for pts, w in (([(985.0, 386.0), (990.6, 390.6), (996.8, 394.8), (1002.6, 397.6)], 1.3),
                   ([(963.6, 302.0), (968.2, 308.6), (972.6, 316.4), (976.2, 322.2)], 1.15)):
        C = catmull(pts, n_per=14)
        img = over(img, INK, strokec(C, [(0, w * 1.4), (0.2, w), (0.7, w * 0.8), (1, 0.1)]))
    return img


def a2_wedge(img, D, side, t0, t1, wmax, sharp=0.35, clip=None, col=HAIR_SH):
    """Cel wedge along dense polyline D on its +x (side +1) / -x side, tapering at both ends."""
    D = sub(D, t0, t1)
    if len(D) < 4:
        return img
    D, s = resample(D, 0.5)
    w = profile(s, s[-1], [(0, 0.2), (sharp, wmax), (1, 0.0)])
    N = normals(D)
    flip = (N[:, 0] * side) < 0
    N[flip] *= -1
    poly = np.vstack([D, (D + N * w[:, None])[::-1]])
    cov = fillc(poly)
    if clip is not None:
        cov = cov * clip
    return over(img, col, cov)


# ===================================================================== V2: matching lock break on the left
SL_END = [(672.63, 184.0), (655.13, 222.0), (649.6, 232.5)]      # sL's lower end (top.py appends the tip T)


def part_left_break(img, bg, xs):
    """V point 2 (left side): a lock break on the image-left outline above the S-lock, matching the right side.
    The outer lock between sL and the outline ends in a tip T on the outline (sL ends there); the lock below
    emerges from behind it at a silhouette cusp, its contour starting on sL ~4 px inside and rejoining the outline
    at y 256. Background in the notch, the outline ink tapered into the tip, the rim band redrawn on the new
    contour."""
    xo = lambda y: float(xs(-1, y))
    yT = 237.5
    T = (xo(yT) - 0.3, yT)
    SLc = catmull(SL_END + [T], n_per=14)
    Ds, _ = resample(SLc, 0.25)
    xsl = lambda y: float(np.interp(y, Ds[:, 1], Ds[:, 0]))
    yP = 224.0
    LC = catmull([(xsl(yP) - 0.2, yP), (xo(232) + 4.4, 232.0), (xo(240) + 3.8, 240.0), (xo(248) + 2.6, 248.0),
                  (xo(254) + 0.8, 254.0), (xo(260), 260.0), (xo(268), 268.0)], n_per=14)
    Dl, _ = resample(LC, 0.25)
    # erase the old outline ink around the tip and below it (outer half -> background, inner half -> rim)
    ys = np.linspace(226.0, yT + 1.0, 40)
    outer = np.vstack([np.stack([[xo(y) - 3.2 for y in ys], ys], 1),
                       np.stack([[xo(y) + 0.0 for y in ys[::-1]], ys[::-1]], 1)])
    inner = np.vstack([np.stack([[xo(y) + 0.0 for y in ys], ys], 1),
                       np.stack([[xo(y) + 1.5 for y in ys[::-1]], ys[::-1]], 1)])
    img = over(img, bg, fillc(outer))
    img = over(img, RIM_L, fillc(inner) * np.clip((yT - YY) / 3.0, 0, 1))
    # notch: sL (P -> T), the old outline outside (T -> 256), the new contour back up to P
    ys2 = np.linspace(yT, 256.0, 30)
    notch = np.vstack([Ds[Ds[:, 1] >= yP],
                       np.stack([[xo(y) - 3.2 for y in ys2], ys2], 1),
                       Dl[(Dl[:, 1] <= 256.0)][::-1]])
    img = over(img, bg, fillc(notch))
    # rim of the lower lock along its new contour
    img = rim_band(img, Dl, [(yP, 0.0), (232, 1.8), (242, 3.4), (252, 4.0), (268, 4.0)], -1, RIM_L, None, ink_w=2.7)
    # inks: the outer lock's outline tapering into the tip, sL's end, the lower lock's contour
    yy_ = np.linspace(214.0, yT, 40)
    Co = np.stack([[xo(y) for y in yy_], yy_], 1)
    Co[-1] = T
    img = ink_y(img, Co, [(214, 2.7), (226, 2.6), (233, 1.9), (yT, 0.7)])
    img = ink_y(img, SLc, [(184, 1.5), (222, 1.45), (232, 1.2), (yT, 0.7)])
    img = ink_y(img, Dl, [(yP, 0.3), (230, 1.4), (240, 2.2), (250, 2.6), (268, 2.7)])
    return img


# ===================================================================== Q3: image-left lock smear
Q3_LINE = [(663.6, 258.4), (660.6, 264.0), (658.6, 268.0), (656.6, 272.0), (654.6, 276.0), (652.7, 280.0),
           (651.1, 284.0), (649.6, 288.0), (648.2, 292.0), (647.0, 296.0), (646.0, 300.0), (645.0, 304.0),
           (644.3, 308.0), (643.8, 312.0), (643.4, 316.0), (643.2, 320.0), (643.3, 326.0), (643.7, 332.0),
           (644.6, 338.0)]
Q3_SH_EDGE = [(664.0, 257.0), (668.4, 265.0), (668.6, 276.0), (666.2, 287.0), (661.6, 299.0), (657.0, 310.0),
              (653.2, 321.0), (649.6, 331.0), (645.6, 338.6)]
Q3_STRAND = [(674.4, 257.0), (671.6, 271.0), (669.0, 285.0), (666.4, 299.0), (664.2, 311.0), (662.4, 323.0)]


def part_left_lock_q3(img):
    """Q3: the soft smear right of the image-left lock edge (x 652..688, y 251..338) and the soft strand line in it
    are repainted: flat hair, one hard cel strand shadow along the lock edge (from a point at its top, widest at
    eye level, tapering to a point where it meets the edge), the edge re-inked as one crisp stroke and the soft
    strand as one crisp tapered stroke."""
    C = catmull(Q3_LINE, n_per=8)
    D, _ = resample(C, 0.25)
    ys = YY[:, 0]
    xl = np.interp(ys, D[:, 1], D[:, 0], left=np.nan, right=np.nan)
    xl = np.where(ys < 258.4, 657.8, xl)
    rows = (ys > 250.5) & (ys < 338.5)
    a = np.clip(XX - (np.nan_to_num(xl, nan=1e4)[:, None] + 1.0), 0, 1) * np.clip(687.0 - XX, 0, 1) * rows[:, None]
    img = over(img, HAIR, a)
    E = catmull(Q3_SH_EDGE, n_per=8)
    poly = np.vstack([D, E[::-1]])
    img = over(img, HAIR_SH, fillc(poly) * np.maximum(a, (XX > 640) * rows[:, None] * (XX < 690)))
    img = over(img, INK, strokec(C, [(0, 0.2), (0.06, 1.1), (0.25, 1.35), (1, 1.4)]))
    S = catmull(Q3_STRAND, n_per=10)
    img = over(img, INK, strokec(S, [(0, 0.1), (0.12, 1.1), (0.7, 1.05), (1, 0.1)]))
    return img


# ===================================================================== Q10 / D10: left rim band ends in a point
def part_left_rim_tip(img, xs):
    """Q10 / D10: r1's rim band along the image-left outline widened to ~9 px over the last 40 rows and ran into
    the hair-bottom line. Rows 388..437: the band inside the outline is rebuilt as rim (tapering from 3 px to a point
    at y 431, inside the outline), the cel shadow band beside it (as above y 388) and hair."""
    r0 = 388 - OY
    xo0 = float(xs(-1, 380.0))
    sh_tone = img[380 - OY, int(round(xo0 + 7)) - OX].copy()
    hair_tone = img[380 - OY, int(round(xo0 + 15)) - OX].copy()
    rim_tone = img[380 - OY, int(round(xo0 + 2.6)) - OX].copy()
    ys = YY[:, 0]
    xo = xs(-1, ys)
    d = XX - (xo[:, None] + 1.35)
    wr = np.interp(ys, [388, 410, 431], [3.0, 2.6, 0.0])[:, None]
    ws = np.interp(ys, [388, 437], [6.0, 6.5])[:, None]
    rows = ((ys >= 388) & (ys <= 437.6))[:, None]
    band = rows & (d > -0.6) & (d < 16.0)
    a_hair = np.clip(d - (wr + ws) + 0.5, 0, 1)
    a_sh = np.clip(d - wr + 0.5, 0, 1) * (1 - a_hair)
    a_rim = 1 - a_hair - a_sh
    col = a_rim[..., None] * rim_tone + a_sh[..., None] * sh_tone + a_hair[..., None] * hair_tone
    keep = np.clip(-d + 0.5, 0, 1)          # the ink edge itself is kept (d < 0)
    a = band * (1 - keep)
    out = img * (1 - a[..., None]) + col * a[..., None]
    return out
