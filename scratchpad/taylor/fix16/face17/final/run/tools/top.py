"""top.py - candidate A run 2: the new front head drawn on the base (work/base.npy).

New crisp vector work (supersampled 4x, v14's ink edge sigma 0.35, v14's palette; no image-model pixels):
  silhouette: lower, flatter crown (88 vs r1's 68; 7570699c superellipse dome), joining r1's outline at y 268;
    the lower right outline eased out to v14's outline at the mask bottom (r1's lower left kept: mask widened there);
  cap: lock edges converging on the crown, strand lines with tan shade wedges, a broken white sheen arc, rim band;
  ahoge: r1's own, moved down 20 px with the crown (whole-pixel move) and re-inked;
  bangs: a broad left temple lock, a right temple lock, two thin loose strands, all pointed; in the bare image the
    hair mass and the signature lock run up to the crown;
  visor (clothed): tall wide arched band worn low on the brows (7570699c), crease, maroon end faces, shade zone,
    cast shadow on the bangs and forehead;
  face: v14's own eyes (v16face straightened copy, whole-pixel placed, mirrored), thin brows with the notch in her
    LEFT (image-right) brow, nose ink hook, one thin closed mouth line, thinner chin shadow, neck lines.
"""
import json
import os
import sys

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import a2  # noqa: E402
from a2 import (F17, RUN, OX, OY, CW, CH, SH, AX, XX, YY, INK, crop, load_rgb, luma, catmull, resample,  # noqa
                normals, profile, sub, offset, fillc, strokec, over, mul, lock_poly, norm_fill, poly_mask,
                save_crop_png, HAIR, HAIR_MID, HAIR_SH, HAIR_SH2, HAIR_HL, SHEEN, RIM_R, RIM_R2, RIM_L, V_RED,
                V_RED_HL, V_SH, V_END, V_END_EDGE, V_END_R, SKIN_SH_MUL, HAIR_SH_MUL)

sys.path.insert(0, os.path.join(F17, 'A', 'tools'))
import eyes as eyemod  # noqa: E402

WORK = os.path.join(RUN, 'work')
LOOK = os.path.join(RUN, 'look')
CROWN = 88.0
YJ = 268.0                     # join with r1's outline / side hair


def smooth01(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ r1 outline (L006) per side
def r1_outline():
    d = json.load(open(os.path.join(F17, 'maps', 'r1_clothed_lines.json')))
    L = {l['id']: l for l in d['lines']}
    Pts = np.array(L['L006']['pts'])
    Wd = np.array(L['L006']['w'])
    left = Pts[Pts[:, 0] < AX]
    right = Pts[Pts[:, 0] > AX]
    left = left[np.argsort(left[:, 1])]
    right = right[np.argsort(right[:, 1])]
    return left, right, L


LEFT_R1, RIGHT_R1, LINES = r1_outline()


def _x_r1_raw(side, y):
    P_ = LEFT_R1 if side < 0 else RIGHT_R1
    return np.interp(y, P_[:, 1], P_[:, 0])


# final: r1's traced side outline wobbles by ~1 px below y 280 (P1: no bumps the anatomy lacks); it is smoothed
# along y (sigma 5 px) below y 215, raw above (the dome uses the raw top)
_SY = np.arange(0.0, 520.0, 0.5)
_SX = {s_: ndi.gaussian_filter1d(_x_r1_raw(s_, _SY), 10.0, mode='nearest') for s_ in (-1, 1)}


def x_r1(side, y):
    y = np.asarray(y, float)
    raw = _x_r1_raw(side, y)
    sm = np.interp(y, _SY, _SX[-1 if side < 0 else 1])
    k = np.clip((y - 215.0) / 30.0, 0, 1)
    return raw * (1 - k) + sm * k


def _hw_old(y):
    """A's superellipse dome (kept only to remap A's cap-line control points onto the new dome)."""
    a, yc, b, n = 140.0, 212.0, 124.0, 2.5
    t = np.clip((yc - np.asarray(y, float)) / b, 0, 1)
    return a * np.clip(1 - t ** n, 0, 1) ** (1 / n)


# final: the crown is v15face r1's own round dome (judges: A's superellipse top was flat and boxy with hard
# shoulders), symmetrised (mean of r1's two sides) and moved down so its top sits at CROWN (small cap, V1).
R1_SHIFT = CROWN - 68.5
_DY = np.arange(40.0, 330.0, 0.25)
_HWM = 0.5 * ((AX - x_r1(-1, _DY - R1_SHIFT)) + (x_r1(1, _DY - R1_SHIFT) - AX))
_HWM = ndi.gaussian_filter1d(_HWM, 6.0, mode='nearest')
_HWM = np.where(_DY < CROWN, 0.0, _HWM)
_HWM = np.maximum.accumulate(_HWM)
CAP_H = 4.0                                  # rows under the crown drawn as a parabola (y-param ill-conditioned)


def hw_dome(y):
    return np.interp(np.asarray(y, float), _DY, _HWM)


DXP = float(hw_dome(CROWN + CAP_H))


def y_dome(x):
    """Outline centreline y of the dome at column x (top part)."""
    dx = np.abs(np.asarray(x, float) - AX)
    ok = _HWM > 0
    y = np.interp(dx, _HWM[ok], _DY[ok])
    return np.where(dx < DXP, CROWN + CAP_H * (dx / DXP) ** 2, y)


def remap_cap(pts):
    """Move a control point from A's dome to the new one: same row, x squeezed by the half-width ratio."""
    out = []
    for x, y in pts:
        ho = float(_hw_old(y))
        hn = float(hw_dome(y))
        k = hn / ho if ho > 1.0 else 1.0
        out.append((AX + (x - AX) * k, y))
    # the first point sits just inside the outline
    x0, y0 = out[0]
    out[0] = (x0, max(y0, float(y_dome(x0)) + 1.6))
    return out


V14_RIGHT = np.array([[330, 988.5], [350, 991.0], [370, 993.5], [390, 998.5], [410, 1003.5], [422, 1006.5],
                      [434, 1010.5], [440, 1012.0], [446, 1013.5]])


def x_sil(side, y):
    """Outline centreline x at row y on side -1 (image-left) / +1 (image-right)."""
    y = np.asarray(y, float)
    hd = AX + side * hw_dome(y)
    xr = x_r1(side, np.maximum(y, 150))
    s = smooth01((y - 196.0) / (YJ - 196.0))
    x = hd * (1 - s) + xr * s
    if side > 0:
        xv = np.interp(y, V14_RIGHT[:, 0], V14_RIGHT[:, 1])
        s2 = smooth01((y - 330.0) / (437.0 - 330.0))
        x = np.where(y > 330, xr * (1 - s2) + xv * s2, x)
    return x


def outline_path(y_end_left=272.0, y_end_right=272.0, n=400):
    """Dense outline centreline from the left (y_end_left) over the crown to the right (y_end_right)."""
    yc = CROWN + CAP_H
    yl = np.linspace(y_end_left, yc, n)
    yr = np.linspace(yc, y_end_right, n)
    left = np.stack([x_sil(-1, yl), yl], 1)
    right = np.stack([x_sil(1, yr), yr], 1)
    dx = np.linspace(-DXP, DXP, 41)[1:-1]
    top = np.stack([AX + dx, CROWN + CAP_H * (dx / DXP) ** 2], 1)
    P_ = np.vstack([left[:-1], top, right[1:]])
    D, _ = resample(P_, 0.5)
    k = 7
    Dp = np.vstack([np.repeat(D[:1], k, 0), D, np.repeat(D[-1:], k, 0)])
    ker = np.ones(2 * k + 1) / (2 * k + 1)
    Ds = np.stack([np.convolve(Dp[:, 0], ker, 'valid'), np.convolve(Dp[:, 1], ker, 'valid')], 1)
    Ds[:3] = D[:3]
    Ds[-3:] = D[-3:]
    return Ds


def sil_cov(ink_w=2.7):
    """Anti-aliased coverage of the silhouette interior (outer edge of the outline)."""
    C = outline_path(y_end_left=OY + CH + 3.0, y_end_right=OY + CH + 3.0, n=700)
    D, s = resample(C, 0.5)
    N = normals(D)
    cen = np.array([AX, 260.0])
    flip = ((D - cen) * N).sum(1) < 0
    N[flip] *= -1
    Po = D + N * (ink_w / 2)
    Po = np.vstack([Po, [[Po[-1, 0], OY + CH + 6], [Po[0, 0], OY + CH + 6]]])
    return fillc(Po)


# ------------------------------------------------------------------ visor geometry
VW = 112.0
U_T = 0.85           # the top edge ends here (top corners)
U_B = 1.0            # bottom tips
# final: both edges arch (the band wraps the round head, judges: A's bottom was a flat tab), the ends are slanted
# cuts going down and outward to a sharp lower tip (7570699c / 682ff3a1; C's end caps), width / height / position
# kept from A (they matched 7570699c: top 1.28 IOD and bottom 0.66 IOD above the eye line, width ~2.0 IOD).


def v_top(x):
    u = np.abs((np.asarray(x, float) - AX) / VW)
    return 135.0 + 38.0 * u ** 1.9


def v_bot(x):
    u = (np.asarray(x, float) - AX) / VW
    return 203.5 + 18.0 * u * u


def v_crease(x):
    u = (np.asarray(x, float) - AX) / VW
    return v_bot(x) - 22.0 + 1.0 * u * u


YT_END = float(v_top(AX + U_T * VW))
YB_END = float(v_bot(AX + U_B * VW))


def x_end(y, side=1):
    """x of the slanted end cut at row y (side +1 image-right, -1 image-left)."""
    y0 = YT_END + 2.4
    t = np.clip((np.asarray(y, float) - y0) / (YB_END - y0), 0, 1)
    u = U_T + 0.022 + (U_B - U_T - 0.022) * t ** 0.85
    return AX + side * u * VW


def F_fringe(x):
    u = (np.asarray(x, float) - AX) / 90.0
    return 203.0 + 9.0 * u * u


# ------------------------------------------------------------------ line helper
def reline(img, C, knots, erase_r=3.5, band=5.0, col=INK, erase=True):
    """Erase whatever soft line lies along C (side-aware refill from 'band' px beyond the erase radius) and ink a
    crisp stroke along it."""
    C = np.asarray(C, float)
    if erase:
        D, s = resample(C, 0.25)
        N = normals(D)
        from scipy.spatial import cKDTree
        tree = cKDTree(D)
        q = np.stack([XX.ravel(), YY.ravel()], 1)
        dist, idx = tree.query(q, distance_upper_bound=erase_r + band + 1)
        ok = np.isfinite(dist)
        idx = np.where(ok, idx, 0)
        v = q - D[idx]
        sd = (v * N[idx]).sum(1)
        sd = np.where(ok, sd, 1e9).reshape(SH)
        dist = np.where(ok, dist, 1e9).reshape(SH)
        # interior of the run only (ends: plain distance)
        unk = dist < erase_r
        kA = (sd >= erase_r) & (sd < erase_r + band)
        kB = (sd <= -erase_r) & (sd > -erase_r - band)
        fA = norm_fill(img, kA, unk & (sd >= 0), sigmas=(1.5, 3, 6))
        fB = norm_fill(img, kB, unk & (sd < 0), sigmas=(1.5, 3, 6))
        img = np.where((unk & (sd >= 0))[..., None], fA, img)
        img = np.where((unk & (sd < 0))[..., None], fB, img)
    a = strokec(C, knots)
    return over(img, col, a), a


# ------------------------------------------------------------------ parts
def bg_image():
    v = load_rgb(a2.V14['clothed'])
    src = np.roll(v, -500, axis=1)
    return crop(src)


def r1_right_edge(img, y0=300, y1=447):
    """Per crop row: centre of r1's right hair outline (rightmost ink run in x 940..1030), rows y0..y1; rows past
    436 (where the outline turns into the hair's bottom edge) are extrapolated from 418..436."""
    ys = np.arange(OY, OY + CH)
    xe = np.full(len(ys), np.nan)
    L_ = luma(img)
    for i, y in enumerate(ys):
        if y < y0 or y > 436:
            continue
        ink = np.nonzero(L_[i, 940 - OX:1030 - OX] < 70)[0]
        if len(ink) == 0:
            continue
        run = [ink[-1]]
        for j in ink[::-1][1:]:
            if j == run[-1] - 1:
                run.append(j)
            else:
                break
        xe[i] = 940 + 0.5 * (run[0] + run[-1])
    ok = ~np.isnan(xe)
    xe = np.interp(ys, ys[ok], xe[ok])
    fit = (ys >= 418) & (ys <= 436)
    c = np.polyfit(ys[fit], xe[fit], 1)
    xe = np.where(ys > 436, np.polyval(c, ys), xe)
    xe = ndi.uniform_filter1d(xe, 7, mode='nearest')
    xe = np.where(ys < y0, x_r1(1, np.clip(ys, 150, 445)), xe)
    return xe


def part_top_hair(img, bg, kind):
    """Background outside the new silhouette, flat hair in the repainted top region."""
    scov = sil_cov()
    allowed = crop(np.asarray(Image.open(os.path.join(F17, 'prep', 'allowed_mask_v16.png')).convert('L')) > 127)
    # repainted region: everything above y 186, the side strips down to YJ, the forehead span above the fringe
    face_l, face_r = 700.0, 900.0
    rep = (YY < 186) | (((XX < face_l) | (XX > face_r)) & (YY < YJ)) | (YY < F_fringe(XX) + 0.5)
    rep &= (YY < YJ)
    # soft vertical blend into r1's side hair 250..YJ
    alpha = np.where(rep, 1.0, 0.0)
    side = (XX < face_l) | (XX > face_r)
    ramp = 1 - smooth01((YY - 250.0) / (YJ - 250.0))
    alpha = np.where(side & (YY >= 250), ramp, alpha)
    # hair fill colour: flat HAIR (v14 / palette-transferred r1 main hair tone)
    hairimg = np.empty_like(img)
    hairimg[:] = HAIR
    out = img * (1 - alpha[..., None]) + hairimg * alpha[..., None]
    # outside the silhouette: background (everything above the old r1 bottom too, inside the allowed mask)
    outside = 1 - scov
    outside = np.where(YY < 300, outside, outside * (YY < 300))
    out = out * (1 - outside[..., None]) + bg * outside[..., None]
    # right bottom: outline eased outwards to meet v14's hair below the mask. r1's own hair there is stretched
    # sideways (row by row, anchored 70 px inside) so that r1's outline lands on the new one: its strands, shading
    # and rim come along instead of a smeared fill.
    ys = YY
    xr_old = r1_right_edge(out)
    xr_new = x_sil(1, ys[:, :1])[:, 0]
    A0 = xr_old - 70.0
    k = (xr_old - A0) / np.maximum(xr_new - A0, 1.0)
    srcx = A0[:, None] + (XX - A0[:, None]) * k[:, None]
    srcx = np.minimum(srcx, xr_old[:, None] + 2.0)
    rows = (ys[:, 0] > 318) & (ys[:, 0] < 447)
    strip = rows[:, None] & (XX > A0[:, None]) & (XX < xr_new[:, None] + 1.4)
    mapx = (srcx - OX).astype(np.float32)
    mapy = (YY - OY).astype(np.float32)
    ext = cv2.remap(out.astype(np.float32), mapx, mapy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    out = np.where(strip[..., None], ext.astype(float), out)
    outside_r = (ys > 322) & (ys < 446) & (XX > xr_new[:, None] + 1.4) & (XX < xr_new[:, None] + 25)
    out = np.where(outside_r[..., None], bg, out)
    return out, scov


def part_outline_rim(img):
    """Outline (black, tapered at nothing: it is continuous) and the rim band inside it, for the new parts."""
    C = outline_path()
    D, s = resample(C, 0.25)
    L = s[-1]
    xs = D[:, 0]
    # rim band: offset inwards; right side light cyan (wider), left side grey-blue
    N = normals(D)                # for a path running left-bottom -> crown -> right-bottom, +N points outward?
    # orient: make N point inward (towards the axis / down)
    cen = np.array([AX, 260.0])
    flip = ((cen - D) * N).sum(1) < 0
    N[flip] *= -1
    t = s / L
    ink_w = np.interp(t, [0, 0.25, 0.5, 0.75, 1.0], [2.8, 2.7, 2.5, 2.4, 2.5])
    right = xs > AX
    rim_w = np.where(right, np.interp(D[:, 1], [CROWN, 115, 140, 272], [0.0, 3.0, 5.0, 5.5]),
                     np.interp(D[:, 1], [CROWN, 125, 160, 272], [0.0, 1.5, 3.5, 4.0]))
    off = ink_w / 2 + rim_w / 2 - 0.3
    R = D + N * off[:, None]
    # rim stroke: draw right and left separately with their own colours
    for side, col, col2 in ((1, RIM_R, RIM_R2), (-1, RIM_L, RIM_L)):
        sel = (xs - AX) * side > 0
        if sel.sum() < 4:
            continue
        cov, _ = a2.stroke_coverage(R[sel] - [OX, OY], rim_w[sel], SH, ss=4, edge_sigma=0.45)
        img = over(img, col, cov)
        if side > 0:
            # darker inner edge of the cyan rim (v14: 190,209,216)
            R2 = D + N * (ink_w / 2 + rim_w + 0.2)[:, None]
            cov2, _ = a2.stroke_coverage(R2[sel] - [OX, OY], np.minimum(rim_w[sel], 1.3) * 0.9, SH, ss=4,
                                         edge_sigma=0.45)
            img = over(img, col2, cov2 * 0.6)
    a, _ = a2.stroke_coverage(D - [OX, OY], ink_w, SH, ss=4, edge_sigma=a2.EDGE_SIGMA)
    img = over(img, INK, a)
    # right bottom new outline 322..446
    yb = np.linspace(318, 446, 200)
    Cb = np.stack([x_sil(1, yb), yb], 1)
    Db, sb = resample(Cb, 0.25)
    Nb = normals(Db)
    flip = ((np.array([AX, 400.0]) - Db) * Nb).sum(1) < 0
    Nb[flip] *= -1
    wb = np.interp(Db[:, 1], [318, 380, 446], [2.6, 3.0, 3.3])
    rb = np.interp(Db[:, 1], [318, 446], [5.5, 5.0])
    Rb = Db + Nb * (wb / 2 + rb / 2 - 0.3)[:, None]
    cov, _ = a2.stroke_coverage(Rb - [OX, OY], rb, SH, ss=4, edge_sigma=0.45)
    img = over(img, RIM_R, cov)
    R2 = Db + Nb * (wb / 2 + rb + 0.2)[:, None]
    cov2, _ = a2.stroke_coverage(R2 - [OX, OY], np.full(len(R2), 1.2), SH, ss=4, edge_sigma=0.45)
    img = over(img, RIM_R2, cov2 * 0.6)
    a2_, _ = a2.stroke_coverage(Db - [OX, OY], wb, SH, ss=4, edge_sigma=a2.EDGE_SIGMA)
    img = over(img, INK, a2_)
    # r1's lower side outline (kept, only steepened in base) re-inked as a vector stroke on its own centreline:
    # left 266..437, right 266..324 (below that the eased right outline above takes over). The old ink's outer
    # fringe is cleared to background first.
    bgimg = bg_image()
    for side, y0, y1 in ((-1, 266.0, 437.5), (1, 266.0, 324.0)):
        ys = np.linspace(y0, y1, 240)
        xs = x_sil(side, ys)
        Cs = np.stack([xs, ys], 1)
        lxr = np.interp(YY, ys, xs)
        rows = (YY >= y0) & (YY <= y1)
        outer = rows & ((XX - lxr) * side > 1.0) & ((XX - lxr) * side < 4.5)
        img = np.where(outer[..., None], bgimg, img)
        img = over(img, INK, strokec(Cs, [(0, 2.6), (0.4, 2.8), (1, 2.9)]))
    return img


def thin_line(img, pts, w=1.2, t_in=0.18, t_out=0.82, col=INK, clip=None, n_per=16):
    C = catmull(pts, n_per=n_per)
    a = strokec(C, [(0, 0.0), (t_in, w), (t_out, w * 0.9), (1, 0.0)])
    if clip is not None:
        a = a * clip
    return over(img, col, a), C


def wedge(img, C, side, t0, t1, wmax, col=HAIR_SH, clip=None, sharp=0.35):
    """A tapered cel-shade wedge along curve C on one side (side +1/-1 of the curve normal), between arc
    fractions t0..t1, max width wmax (at 'sharp' fraction from t0)."""
    D = sub(C, t0, t1)
    if len(D) < 4:
        return img
    D, s = resample(D, 0.5)
    L = s[-1]
    w = profile(s, L, [(0, 0.2), (sharp, wmax), (1, 0.0)])
    N = normals(D) * side
    outer = D + N * w[:, None]
    poly = np.vstack([D, outer[::-1]])
    cov = fillc(poly)
    if clip is not None:
        cov = cov * clip
    return over(img, col, cov)


# --- cap strands (shared by both kinds): control points from the crown outwards
CAP_LINES = {
    # signature lock edges (bare: full; clothed: only above the visor)
    'E1': [(AX + 3, 90.5), (805.5, 118), (809, 150), (809.5, 180), (807.5, 202), (804, 214)],
    'E2': [(AX + 9, 90.0), (826, 112), (842, 146), (847, 176), (844.5, 199), (840.5, 212)],
    # left mass
    'sa': [(AX - 5, 92.0), (771, 108), (746, 134), (729, 166), (719, 200), (716, 214)],
    'sb': [(AX - 22, 93.5), (752, 109), (722, 136), (701, 170), (688, 210), (683, 232)],
    'sc': [(770, 92.5), (736, 106), (708, 130), (686, 162), (672, 200)],
    'sL': [(742, 100.0), (712, 118), (690, 145), (673, 184), (664, 222), (657.5, 251.6), (650.5, 266)],
    # right mass
    'sd': [(AX + 24, 92.5), (850, 108), (872, 135), (885, 168), (889, 200), (889, 214)],
    'se': [(AX + 44, 94.5), (869, 109), (895, 134), (911, 168), (918, 208), (920, 232)],
    'sf': [(838, 92.5), (873, 105), (900, 126), (921, 160), (931, 200)],
    'sR': [(866, 100.0), (893, 117), (914, 143), (929, 180), (937, 222), (940, 250)],
}


# final: A's cap lines remapped onto the round dome (same rows, x squeezed by the dome half-width ratio, so they
# converge on the crown like the originals' locks); the signature lock (bare) now sweeps in from the right of the
# crown and curves down-left into r1's lock (judges: A's straight E1 from the crown read as a centre parting).
CAP_LINES = {k: remap_cap(v) for k, v in CAP_LINES.items()}
CAP_LINES['E1'] = [(AX + 21.0, float(y_dome(AX + 21.0)) + 1.6), (823.5, 104.0), (829.0, 126.0), (827.5, 152.0),
                   (819.0, 176.0), (811.5, 194.0), (807.0, 206.0), (804.0, 214.0)]
CAP_LINES['E2'] = [(AX + 42.0, float(y_dome(AX + 42.0)) + 1.6), (848.0, 106.0), (855.5, 130.0), (855.5, 156.0),
                   (850.0, 178.0), (844.5, 196.0), (841.0, 205.0), (838.5, 212.0)]


def part_cap(img, kind, scov):
    clip = scov.copy()
    # shade wedges first (under the lines)
    for nm, side, t0, t1, wmax in (('sb', -1, 0.30, 1.0, 6.0), ('sa', -1, 0.40, 1.0, 4.0),
                                   ('sL', -1, 0.25, 0.85, 7.0), ('sd', 1, 0.40, 1.0, 4.0), ('se', 1, 0.30, 1.0, 5.0),
                                   ('sR', 1, 0.25, 0.9, 6.0), ('E2', 1, 0.45, 1.0, 5.0)):
        C = catmull(CAP_LINES[nm], n_per=16)
        img = wedge(img, C, side, t0, t1, wmax, clip=clip)
    # deep shade at the far left of the cap (light from the right): a broad cel band along the left outline
    yl = np.linspace(112, YJ, 120)
    xl = x_sil(-1, yl)
    band_w = np.interp(yl, [112, 150, 220, YJ], [2, 9, 13, 10])
    poly = np.vstack([np.stack([xl, yl], 1), np.stack([xl + band_w, yl], 1)[::-1]])
    img = over(img, HAIR_SH, fillc(poly) * clip * (1 - smooth01((YY - 252) / 16.0)))
    # white sheen arc across the cap, broken by the lock lines (a crescent offset of the outline)
    C = outline_path()
    D, s = resample(C, 0.5)
    N = normals(D)
    flip = ((np.array([AX, 260.0]) - D) * N).sum(1) < 0
    N[flip] *= -1
    arc = D + N * 29.0
    for xa, xb, wmax in ((716, 757, 3.0), (763, 843, 4.4), (850, 886, 3.0)):
        seg = arc[(arc[:, 0] > xa) & (arc[:, 0] < xb) & (arc[:, 1] < 150)]
        if len(seg) > 4:
            a = strokec(seg, [(0, 0.2), (0.28, wmax), (0.72, wmax * 0.9), (1, 0.2)])
            img = over(img, HAIR_HL, a * clip)
    # a second, shorter sheen near the right rim
    seg = arc[(arc[:, 0] > 888) & (arc[:, 0] < 912) & (arc[:, 1] < 160)]
    if len(seg) > 4:
        img = over(img, HAIR_HL, strokec(seg, [(0, 0.2), (0.4, 2.2), (1, 0.1)]) * clip)
    # lines
    for nm in ('sa', 'sb', 'sd', 'se'):
        img, _ = thin_line(img, CAP_LINES[nm], w=1.15, clip=clip)
    for nm in ('sL', 'sR'):
        img, _ = thin_line(img, CAP_LINES[nm], w=1.5, t_in=0.15, t_out=0.9, clip=clip)
    return img


def part_lock_bare(img):
    """Bare: the signature lock runs up to the crown between E1 and E2 (fill, highlight, edges)."""
    E1 = catmull(CAP_LINES['E1'], n_per=16)
    E2 = catmull(CAP_LINES['E2'], n_per=16)
    poly = np.vstack([E1, E2[::-1]])
    cov = fillc(poly)
    lockcol = HAIR
    img = over(img, lockcol, cov * (1 - smooth01((YY - 204.0) / 12.0)))
    # r1's lock still carries its visor's cast shadow in rows ~205..217: continue the lit lock from row 220 upwards
    lk_l = np.interp(YY, [176, 194, 206, 214, 232], [819.0, 811.5, 807.0, 804.0, 798.5])
    lk_r = np.interp(YY, [178, 196, 205, 212, 232], [850.0, 844.5, 841.0, 838.5, 831.5])
    R = (XX > lk_l + 2.2) & (XX < lk_r - 2.2)
    ra = R * np.clip((YY - 203.0) / 4.0, 0, 1) * (1 - smooth01((YY - 216.0) / 4.0))
    # sample row 223 along the lock's slant (both its edges drift ~0.35 px left per row going down)
    mapx = (XX + (YY - 223.0) * 0.35 - OX).astype(np.float32)
    mapy = np.full(SH, 223.0 - OY, np.float32)
    rowc = cv2.remap(img.astype(np.float32), mapx, mapy, cv2.INTER_LINEAR).astype(float)
    img = over(img, rowc, ra)
    # blend with r1's lock below: fade the fill out 204..214
    # highlight streak along the lock's right half
    mid = (resample(E1, 0.5)[0], resample(E2, 0.5)[0])
    n = min(len(mid[0]), len(mid[1]))
    tt = np.linspace(0, 1, 60)
    A = np.array([np.interp(tt, np.linspace(0, 1, len(E1)), E1[:, k]) for k in range(2)]).T
    B = np.array([np.interp(tt, np.linspace(0, 1, len(E2)), E2[:, k]) for k in range(2)]).T
    Hc = A * 0.38 + B * 0.62
    sel = (Hc[:, 1] > 112) & (Hc[:, 1] < 206)
    img = over(img, HAIR_HL, strokec(Hc[sel], [(0, 0.2), (0.3, 3.2), (0.8, 2.6), (1, 0.2)]) * cov)
    # shade on the lock's left edge (it overlaps the left mass)
    img = wedge(img, E1, -1, 0.35, 1.0, 5.0)
    for E in (E1, E2):
        a = strokec(E, [(0, 0.0), (0.12, 1.5), (0.8, 1.7), (1, 1.7)])
        img = over(img, INK, a)
    return img


# bare forehead (final): two inverted-V skin windows (v15face r1 bare / judges): the left one between the left
# temple lock and a pointed lock that hangs beside the signature lock (its tip on the lock's left edge), the right
# one between the signature lock and the right temple lock. Clean skin (quadratic fit, no blotches), a cel cast
# shadow under the hair edges, crisp tapered ink.
A1 = (772.0, 170.5)
WL_UP = [(760.0, 192.0), (765.5, 181.0), A1]                                   # left temple lock edge, extended up
WL_DN = [A1, (778.5, 180.0), (786.0, 192.0), (793.5, 205.0), (799.0, 215.5), (801.2, 221.0)]   # hanging lock edge
LOCK_L = [(801.5, 222.0), (800.5, 228.0), (798.0, 234.0), (795.5, 240.0), (793.5, 246.0), (791.0, 252.0),
          (788.0, 258.0), (785.0, 264.0), (782.0, 270.0)]                     # r1's lock left edge (measured)
LOCK_R = [(838.5, 212.0), (837.5, 214.0), (836.5, 218.0), (834.5, 222.0), (832.5, 228.0), (830.5, 234.0),
          (828.0, 240.0), (825.5, 246.0), (822.5, 252.0), (819.0, 258.0), (815.5, 264.0), (812.5, 270.0)]
AR = (849.3, 181.0)
WR_UP = [(853.0, 192.0), (851.4, 186.5), AR]


def skin_field(base):
    """Clean forehead / lid skin: per-channel quadratic surface fitted to r1's clean skin around the brows, between
    the eyes and on the upper cheeks (the base's forehead refill is blotchy after the cast shadows)."""
    Lr1 = crop(np.asarray(Image.open(os.path.join(F17, 'maps', 'r1_clothed_labels.png'))))
    feat = ndi.binary_dilation(np.isin(Lr1, [5, 6, 7, 8, 9, 11, 14]), iterations=4)
    Y_ = luma(base)
    ok = (Lr1 == 3) & ~feat & (Y_ > 120) & ((base[..., 0] - base[..., 2]) > 55)
    ok &= (YY > 226) & (YY < 300) & (XX > 700) & (XX < 900)
    ky, kx = np.nonzero(ok)
    xs, ys = XX[ky, kx], YY[ky, kx]
    def basis(x, y):
        u, v = (x - AX) / 60.0, (y - 260.0) / 60.0
        return np.stack([np.ones_like(u), u, v, u * u, u * v, v * v], -1)
    A_ = basis(xs, ys)
    Ar = basis(XX, np.clip(YY, 232.0, 300.0))        # no extrapolation of the curvature upwards (bare windows)
    out = np.zeros_like(base)
    for c in range(3):
        coef, *_ = np.linalg.lstsq(A_, base[ky, kx, c], rcond=None)
        out[..., c] = Ar @ coef
    return out


def part_fringe_bare(img, base):
    sk = skin_field(base)
    # the bare forehead is a front-facing plane: the field is symmetrised (r1's left forehead sat in its visor
    # shadow, which made the left window brown) with only a mild fall-off to the left (light from the right)
    mir = np.empty_like(sk)
    xm = np.clip(np.rint(2 * AX - XX).astype(int) - OX, 0, CW - 1)
    for i in range(CH):
        mir[i] = sk[i, xm[i]]
    skin = 0.5 * (sk + mir) * (1 - 0.035 * np.clip((AX - XX) / 90.0, 0, 1))[..., None]
    BL = catmull(BANG_L_EDGE, n_per=16)
    BR = catmull(BANG_R_EDGE, n_per=16)
    wl_up = catmull(WL_UP, n_per=10)
    wl_dn = catmull(WL_DN, n_per=10)
    wr_up = catmull(WR_UP, n_per=10)
    E1 = catmull(CAP_LINES['E1'], n_per=16)
    E2 = catmull(CAP_LINES['E2'], n_per=16)
    lk_l = catmull(LOCK_L, n_per=6)
    lk_r = catmull(LOCK_R, n_per=6)
    # left window: temple lock edge (1 px inside) up to A1, down the hanging lock edge, down r1's lock edge (1.5 px
    # outside it), along the bottom
    bl = BL[::-1] + [1.0, 0.0]
    polyL = np.vstack([bl, wl_up[1:], wl_dn[1:], lk_l + [-1.6, 0.0], [[782.0, 272.0], [711.0, 272.0]]])
    e2 = E2[E2[:, 1] >= AR[1]]
    polyR = np.vstack([wr_up[::-1], BR + [-1.0, 0.0], [[886.0, 272.0], [812.0, 272.0]], lk_r[::-1] + [1.6, 0.0],
                       e2[::-1] + [1.6, 0.0]])
    # the hanging lock's lower part (the base is forehead skin below the old fringe line)
    e1 = E1[(E1[:, 1] >= 168.0)]
    hang = np.vstack([wl_dn, e1[::-1]])
    fade = 1 - smooth01((YY - 248.0) / 14.0)
    winL = fillc(polyL)
    winR = fillc(polyR)
    win = np.clip(winL + winR, 0, 1)
    img = over(img, skin, win * fade)
    hc = fillc(hang)
    img = over(img, HAIR, hc)
    # the hanging lock sits under the signature lock: shade along E1, a highlight streak down its middle
    img = wedge(img, e1[::-1], -1, 0.0, 1.0, 5.0, col=HAIR_SH, clip=hc, sharp=0.6)
    mid = 0.5 * (resample(wl_dn, 0.5)[0][:40].mean(0) + e1.mean(0))
    hs = catmull([(783.0, 176.0), (791.0, 190.0), (797.0, 204.0), (800.0, 213.0)], n_per=8)
    img = over(img, HAIR_HL, strokec(hs, [(0, 0.2), (0.35, 2.4), (1, 0.1)]) * hc)
    # cel cast shadow under the hair edges, inside the windows (crisp, tapering out at the apexes)
    for C, kn, wcov in ((np.vstack([BL[::-1][BL[::-1][:, 1] < 236], wl_up[1:]])[::-1], [(0, 0.0), (0.25, 6.0), (0.7, 8.0), (1, 5.0)], winL),
                        (wl_dn, [(0, 0.0), (0.3, 6.0), (0.8, 8.0), (1, 6.0)], winL),
                        (np.vstack([lk_l[:5]]), [(0, 6.0), (1, 3.0)], winL),
                        (np.vstack([wr_up[::-1], BR[BR[:, 1] < 236]]), [(0, 0.0), (0.3, 6.0), (1, 7.0)], winR),
                        (np.vstack([e2[::-1][::-1], lk_r[:4]]), [(0, 0.0), (0.3, 6.0), (1, 5.0)], winR)):
        a = strokec(C, kn) * wcov * fade
        img = img * (1 - a[..., None] + a[..., None] * SKIN_SH_MUL[None, None, :])
    # ink: the window edges (tapered into the apexes), re-ink the temple lock edges the fill touched
    img = over(img, INK, strokec(np.vstack([BL[::-1][BL[::-1][:, 1] < 250], wl_up[1:]])[::-1],
                                 [(0, 0.5), (0.08, 1.2), (0.5, 1.8), (1, 1.6)]))
    img = over(img, INK, strokec(wl_dn, [(0, 0.5), (0.1, 1.2), (0.6, 1.6), (0.92, 1.2), (1, 0.4)]))
    img = over(img, INK, strokec(np.vstack([wr_up[::-1], BR[BR[:, 1] < 252]]), [(0, 0.5), (0.1, 1.2), (0.5, 1.8),
                                                                                (1, 1.6)]))
    return img


BANG_L_EDGE = [(760.0, 192.0), (754.5, 210.0), (745.0, 224.0), (733.0, 237.0), (722.5, 248.0), (715.0, 257.0),
               (711.0, 263.0)]
BANG_R_EDGE = [(853.0, 192.0), (859.5, 208.0), (869.0, 222.0), (879.0, 236.0), (884.5, 248.0), (886.5, 258.0)]


def part_bangs(img):
    # ---- left temple lock: hair between the new inner edge and the old temple hair
    E = catmull(BANG_L_EDGE, n_per=16)
    poly = np.vstack([E, [[700, 268], [686, 240], [690, 200], [705, 186], [760, 186]]])
    cov = fillc(poly)
    img = over(img, HAIR, cov)
    # shade inside the lock along its inner edge (the lock curls under), and a highlight streak
    img = wedge(img, E, -1, 0.22, 0.95, 5.5, col=HAIR_SH, clip=cov)
    Eh = offset(resample(E, 0.5)[0], -12.0)
    Eh = Eh[(Eh[:, 1] > 214) & (Eh[:, 1] < 250)]
    img = over(img, HAIR_HL, strokec(Eh, [(0, 0.2), (0.35, 2.4), (1, 0.1)]) * cov)
    # inner strand line inside the lock
    a = strokec(E, [(0, 1.6), (0.55, 1.9), (0.86, 1.2), (1, 0.3)])
    img = over(img, INK, a)
    # ---- right temple lock
    E = catmull(BANG_R_EDGE, n_per=16)
    poly = np.vstack([E, [[900, 266], [915, 230], [905, 186], [851, 186]]])
    cov = fillc(poly)
    img = over(img, HAIR, cov)
    img = wedge(img, E, 1, 0.22, 0.95, 5.0, col=HAIR_SH, clip=cov)
    Eh = offset(resample(E, 0.5)[0], 11.0)
    Eh = Eh[(Eh[:, 1] > 214) & (Eh[:, 1] < 248)]
    img = over(img, HAIR_HL, strokec(Eh, [(0, 0.2), (0.35, 2.2), (1, 0.1)]) * cov)
    a = strokec(E, [(0, 1.6), (0.55, 1.9), (0.86, 1.2), (1, 0.3)])
    img = over(img, INK, a)
    return img


# temple hair edges through the eye zone (base erased them with the eyes): from the bang edges' ends down to where
# r1's own edge lines resume under the eyes (measured in base: right 889.5 @ y 293, left 707.5 @ y 294)
TEMPLE_R = [(885.6, 253.0), (886.5, 258.0), (887.6, 268.0), (888.5, 278.0), (889.2, 287.0), (889.6, 293.0),
            (890.3, 298.0)]
TEMPLE_L = [(713.1, 260.0), (711.0, 263.0), (709.2, 272.0), (708.3, 281.0), (707.8, 289.0), (707.5, 294.0),
            (706.6, 298.0)]


def part_temples(img):
    for side, pts in ((1, TEMPLE_R), (-1, TEMPLE_L)):
        C = catmull(pts, n_per=12)
        lx = np.interp(YY, C[:, 1], C[:, 0])
        rows = (YY > C[0, 1] + 2) & (YY < C[-1, 1])
        inner = (XX < lx) if side > 0 else (XX > lx)
        dist = np.abs(XX - lx)
        skinlike = (img[..., 0] - img[..., 1]) > 50
        hairlike = (img[..., 0] - img[..., 1]) < 42
        # skin side: hair-coloured pixels within 8 px of the line become skin (from the skin further in)
        known_s = (YY > 246) & (YY < 304) & inner & (dist > 8) & (dist < 22) & skinlike
        band_s = rows & inner & (dist < 8) & hairlike
        img = np.where(band_s[..., None], norm_fill(img, known_s, band_s, sigmas=(2, 4, 8, 16)), img)
        # hair side: skin-coloured pixels within 7 px outside the line become hair
        known_h = (YY > 246) & (YY < 304) & ~inner & (dist > 7) & (dist < 18) & hairlike
        band_h = rows & ~inner & (dist < 7) & skinlike
        img = np.where(band_h[..., None], norm_fill(img, known_h, band_h, sigmas=(2, 4, 8, 16)), img)
        img = over(img, INK, strokec(C, [(0, 0.3), (0.3, 1.6), (0.8, 1.9), (1, 1.7)]))
    return img


def strand(img, spine, w0, col=HAIR):
    """A thin loose pointed strand: fill, a highlight, inked edges."""
    poly, left, right, D = lock_poly(spine, [(0, w0), (0.5, w0 * 0.75), (1, 0.0)])
    cov = fillc(poly)
    img = over(img, col, cov)
    for Ed in (left, right):
        img = over(img, INK, strokec(Ed, [(0, 0.9), (0.6, 0.9), (1, 0.3)]))
    return img


def lock_strand(img, spine, w0):
    """A long narrow pointed lock (final; judges: A's S1 read as a scratch): hair fill, a cel shade along its
    upper-left edge (light from the right), a fine highlight, crisp tapered edges meeting in the tip."""
    poly, left, right, D = lock_poly(spine, [(0, w0), (0.45, w0 * 0.78), (0.85, w0 * 0.34), (1, 0.0)])
    cov = fillc(poly)
    img = over(img, HAIR, cov)
    img = wedge(img, left, -1, 0.0, 0.92, w0 * 0.36, col=HAIR_SH, clip=cov, sharp=0.3)
    hl = offset(D, -w0 * 0.14)
    img = over(img, HAIR_HL, strokec(hl, [(0, 0.2), (0.15, 1.5), (0.6, 1.1), (0.9, 0.2), (1, 0.0)]) * cov)
    img = over(img, INK, strokec(left, [(0, 1.15), (0.55, 1.15), (0.93, 0.6), (1, 0.25)]))
    img = over(img, INK, strokec(right, [(0, 0.95), (0.55, 0.95), (0.93, 0.5), (1, 0.25)]))
    return img


def part_strands(img, kind='clothed'):
    # clothed: a long narrow lock from under the visor, beside the signature lock, down over the image-left brow's
    # inner end to eye level (7570699c). Bare: the hanging lock of the fringe windows takes its place.
    # final: the same lock in the bare head too (the hair is the same hair; it falls out of the fringe's hanging
    # lock across the image-left window and brow, as in the clothed head)
    img = lock_strand(img, [(798.0, 202.0), (791.0, 215.0), (782.0, 228.0), (772.0, 240.0), (762.0, 251.0),
                            (754.0, 261.0)], 6.6)
    return img


def visor_poly():
    """Front face of the visor band: arched top edge, slanted end cuts with a slightly rounded top corner and a
    sharp lower tip, arched bottom edge."""
    ut = np.linspace(-U_T, U_T, 71)
    top = np.stack([AX + ut * VW, v_top(AX + ut * VW)], 1)
    ys = np.linspace(YT_END + 2.4, YB_END - 2.6, 9)
    capR = np.stack([x_end(ys, 1), ys], 1)
    tipR = np.array([[AX + U_B * VW + 0.4, YB_END + 0.2]])
    ub = np.linspace(U_B - 0.035, -(U_B - 0.035), 81)
    bot = np.stack([AX + ub * VW, v_bot(AX + ub * VW)], 1)
    capL = capR[::-1].copy()
    capL[:, 0] = 2 * AX - capL[:, 0]
    tipL = tipR.copy()
    tipL[:, 0] = 2 * AX - tipL[:, 0]
    P_ = np.vstack([top, capR, tipR, bot, tipL, capL])
    return catmull(P_, n_per=5, closed=True)


def part_visor(img, skinmask):
    poly = visor_poly()
    cov = fillc(poly)
    # cast shadow under the visor first (on hair and skin): a crisp cel band under the bottom edge, out to the tips
    xs = np.linspace(AX - U_B * VW - 0.5, AX + U_B * VW + 0.5, 160)
    u = np.abs(xs - AX) / VW
    d = 6.0 + 4.0 * (1 - u * u)
    sh = np.vstack([np.stack([xs, v_bot(xs) - 2], 1), np.stack([xs[::-1], (v_bot(xs) + d)[::-1]], 1)])
    shc = fillc(sh)
    m_skin = np.where(skinmask[..., None], SKIN_SH_MUL[None, None, :], HAIR_SH_MUL[None, None, :])
    img = img * (1 - shc[..., None] + shc[..., None] * m_skin)
    # front face colours
    vis = np.empty_like(img)
    vis[:] = V_RED
    # shade zone on the left (light from the right)
    tb = np.clip((YY - 133.0) / (226.0 - 133.0), 0, 1)
    bnd = 768.0 - 20.0 * tb - 5.0 * np.sin(np.pi * tb)
    shade_a = np.clip((bnd - XX) + 0.5, 0, 1)
    vis = vis * (1 - shade_a[..., None]) + V_SH * shade_a[..., None]
    # end faces follow the slanted end cuts: maroon strips, a pink lit edge strip on the left end and along the
    # left end's underside (7570699c)
    xl = x_end(YY, -1)
    xr = x_end(YY, 1)
    end_a = np.clip((xl + 15.0 - XX) + 0.5, 0, 1)
    vis = vis * (1 - end_a[..., None]) + V_END * end_a[..., None]
    under = np.clip(YY - (v_bot(XX) - 3.4 * np.clip((AX - 0.70 * VW - XX) / (0.30 * VW), 0, 1)) + 0.5, 0, 1)
    under = under * (XX < AX - 0.70 * VW)
    edge_a = np.maximum(np.clip((xl + 3.6 - XX) + 0.5, 0, 1), under)
    vis = vis * (1 - edge_a[..., None]) + V_END_EDGE * edge_a[..., None]
    end_r = np.clip((XX - (xr - 13.0)) + 0.5, 0, 1)
    vis = vis * (1 - end_r[..., None]) + V_END_R * end_r[..., None]
    # lower band (below the crease) a touch darker on the lit side
    below = np.clip(YY - v_crease(XX) + 0.5, 0, 1)
    vis = vis * (1 - 0.10 * below[..., None]) + (V_RED * 0.88) * 0.10 * below[..., None]
    img = over(img, vis, cov)
    # sheen streak on the lit part of the band, following the top arch
    xs = np.linspace(782, 884, 80)
    seg = np.stack([xs, v_top(xs) + 7.5], 1)
    hl = strokec(seg, [(0, 0.5), (0.3, 7.0), (0.75, 6.0), (1, 0.5)], sigma=1.6)
    img = over(img, V_RED_HL, hl * cov * 0.55)
    # ink: outline (bottom heavier), crease (end to end, tapered into the end cuts)
    D, s = resample(np.vstack([poly, poly[:1]]), 0.25)
    w = np.where(D[:, 1] > v_crease(D[:, 0]) + 6, 2.6, 2.1)
    w = ndi.uniform_filter1d(w, 40, mode='wrap')
    a, _ = a2.stroke_coverage(D - [OX, OY], w, SH, ss=4, edge_sigma=a2.EDGE_SIGMA)
    img = over(img, INK, a)
    xs = np.linspace(AX - 0.955 * VW, AX + 0.955 * VW, 140)
    cr = np.stack([xs, v_crease(xs)], 1)
    img = over(img, INK, strokec(cr, [(0, 0.5), (0.06, 1.6), (0.94, 1.6), (1, 0.5)]))
    return img


def part_ahoge(img, pal_full):
    """r1's ahoge moved down 20 px with the crown (whole pixels), re-inked."""
    src = crop(pal_full)
    bgc = np.array([201.4, 201.4, 201.3])
    box = (YY < 70) & (XX > 786) & (XX < 950)
    diff = np.abs(src - bgc).max(-1) > 7
    m = box & diff
    m = ndi.binary_closing(m, iterations=1)
    lab, n = ndi.label(m)
    # keep the components that touch the ahoge (exclude the dome top, y >= 66)
    keep = np.zeros_like(m)
    for i in range(1, n + 1):
        comp = lab == i
        if YY[comp].min() < 60:
            keep |= comp
    keep &= YY < 69
    # alpha: from the difference to the background (anti-aliased edges)
    alpha = np.clip(np.abs(src - bgc).max(-1) / 40.0, 0, 1) * ndi.binary_dilation(keep, iterations=1)
    dy = 20
    lay = np.zeros_like(src)
    al = np.zeros(SH)
    lay[dy:] = src[:-dy]
    al[dy:] = alpha[:-dy]
    # un-composite from the background so the moved anti-aliased edge sits right on the new bg
    colr = (lay - bgc * (1 - al[..., None])) / np.maximum(al[..., None], 1e-3)
    colr = np.clip(colr, 0, 255)
    img = img * (1 - al[..., None]) + colr * al[..., None]
    return img, al


def part_crown_restroke(img):
    """final (judges: the crown outline thinned to a grey double line under the ahoge root): the crown part of the
    outline is inked again over the moved ahoge, so the ahoge grows out of one continuous black line."""
    C = outline_path()
    D, s = resample(C, 0.25)
    sel = np.abs(D[:, 0] - AX) < 40
    Dc = D[sel]
    w = np.interp(np.abs(Dc[:, 0] - AX), [0, 30, 40], [2.5, 2.5, 2.45])
    a, _ = a2.stroke_coverage(Dc - [OX, OY], w, SH, ss=4, edge_sigma=a2.EDGE_SIGMA)
    fade = np.clip((40 - np.abs(XX - AX)) / 6.0, 0, 1)
    return over(img, INK, a * fade)


def eye_layers():
    L16 = eyemod.eye_layer_v16()
    img16 = load_rgb(eyemod.V16)
    Y16 = luma(img16)
    r, b = img16[..., 0], img16[..., 2]
    core = ndi.binary_dilation(L16[..., 3] > 0, iterations=2)
    H, W = Y16.shape
    yy, xx = np.mgrid[0:H, 0:W]
    box = (yy > 215) & (yy < 315) & (xx > 790) & (xx < 935)
    known = (r - b > 40) & (Y16 > 120) & ~core & box
    ref = norm_fill(img16[OY:OY + CH, OX:OX + CW], crop(known), crop(box & ~known), sigmas=(4, 8, 16, 32))
    ref = cv2.GaussianBlur(ref.astype(np.float32), (0, 0), 2.0).astype(float)
    ref_full = np.zeros_like(img16)
    ref_full[OY:OY + CH, OX:OX + CW] = ref
    R = eyemod.place(L16, False)
    Lm = eyemod.place(L16, True)
    refR = eyemod.place(np.dstack([ref_full, np.ones((H, W))]), False)[..., :3]
    refL = eyemod.place(np.dstack([ref_full, np.ones((H, W))]), True)[..., :3]
    return [(crop(R), crop(refR)), (crop(Lm), crop(refL))]


def eye_composite(img, lay, ref):
    col, a = lay[..., :3], lay[..., 3]
    r, g, b = col[..., 0], col[..., 1], col[..., 2]
    Yc = luma(col)
    skinlike = (r - b > 25)
    neutral_dark = (Yc < 50) & (np.abs(r - g) < 15) & (np.abs(g - b) < 15)
    m = ((skinlike | neutral_dark) & (a > 0))[..., None]
    ratio = np.clip(col / np.maximum(ref, 1.0), 0, 1.0)
    res = np.where(m, img * ratio, col)
    return img * (1 - a[..., None]) + res * a[..., None]


def aa_whites(img, lay, sig=1.1, ss=4):
    """final: the v16 eye layer's whites meet the skin with a hard 1 px staircase (no anti-aliasing) along the
    unlined parts of the lower lid; the white/skin boundary is re-rendered as a smoothed, supersampled level set
    (only pixels next to both white and skin change; the iris, liner and lashes are untouched)."""
    a = lay[..., 3]
    zone = ndi.binary_dilation(a > 0, iterations=3)
    Y = luma(img)
    sat = img.max(-1) - img.min(-1)
    white = zone & (Y > 205) & (sat < 45)
    skin = zone & ((img[..., 0] - img[..., 2]) > 40) & (Y > 110) & (Y < 205)
    nb = ndi.binary_dilation(white, iterations=2) & ndi.binary_dilation(skin, iterations=2) & (white | skin)
    if not nb.any():
        return img
    ys, xs = np.nonzero(zone)
    y0, y1, x0, x1 = ys.min() - 4, ys.max() + 5, xs.min() - 4, xs.max() + 5
    f = white[y0:y1, x0:x1].astype(np.float32)
    # white vs skin only: pixels that are neither (ink, iris) keep a neutral 0.5 so they do not pull the contour
    other = ~(white | skin)[y0:y1, x0:x1]
    f[other] = 0.5
    up = cv2.resize(f, None, fx=ss, fy=ss, interpolation=cv2.INTER_CUBIC)
    up = cv2.GaussianBlur(up, (0, 0), sig * ss)
    c = np.clip((up - 0.42) / 0.16, 0, 1)
    c = c * c * (3 - 2 * c)
    cov = cv2.resize(c, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA).astype(float)
    sub_img = img[y0:y1, x0:x1]
    wm = white[y0:y1, x0:x1]
    sm = skin[y0:y1, x0:x1]
    def fill(m):
        out = np.zeros_like(sub_img)
        wsum = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 2.5).astype(float)
        for k in range(3):
            out[..., k] = cv2.GaussianBlur((sub_img[..., k] * m).astype(np.float32), (0, 0), 2.5) / np.maximum(wsum, 1e-3)
        return out
    Wc = np.where(wm[..., None], sub_img, fill(wm))
    Sc = np.where(sm[..., None], sub_img, fill(sm))
    new = Wc * cov[..., None] + Sc * (1 - cov[..., None])
    m = nb[y0:y1, x0:x1]
    sub_img[m] = new[m]
    img[y0:y1, x0:x1] = sub_img
    return img


LID_MUL = np.array([0.78, 0.70, 0.71])        # v14's lid band / skin ratio (measured above v14's image-right liner)
CREASE = np.array([74.0, 36.0, 30.0])


def clean_lids(img, lay, skin, side):
    """final (judges: muddy mauve lid band with a hard horizontal tone step, dashed double creases): the lid
    between the upper liner and ~14 px above it is repainted as clean skin with v14's own cel lid band (crisp edge,
    3 px deep at the inner corner, 8 px at the outer) and ONE crisp tapered crease arc along the band's outer top."""
    col, a = lay[..., :3], lay[..., 3]
    Yc = luma(col)
    liner = (a > 0.5) & (Yc < 60) & (YY > 238) & (YY < 290)
    sat = col.max(-1) - col.min(-1)
    opening = (a > 0.5) & (((Yc > 195) & (sat < 45)) | ((col[..., 2] - col[..., 0]) > 60)) & (YY > 240) & (YY < 300)
    cols = np.nonzero(opening.any(0))[0]
    if len(cols) < 10:
        return img
    c0, c1 = cols.min(), cols.max()
    # liner top per column: walk up from the top of the eye opening through the dark liner run (v14's dashed
    # crease marks above it are separate runs and are not taken)
    yl = np.full(CW, np.nan)
    dark = (Yc < 120) & (a > 0.3)
    for c in range(c0, c1 + 1):
        r = np.nonzero(opening[:, c])[0]
        if not len(r):
            continue
        y = r.min() - 1
        gap = 0
        top = None
        while y > 230 - OY:
            if dark[y, c]:
                top = y
                gap = 0
            else:
                gap += 1
                if gap > 1:
                    break
            y -= 1
        if top is not None and r.min() - top >= 2:
            yl[c] = top + OY
    cc = np.arange(CW)
    ok = ~np.isnan(yl)
    yl = np.interp(cc, cc[ok], yl[ok])
    yl = ndi.median_filter(yl, 7, mode='nearest')
    yl = ndi.gaussian_filter1d(yl, 1.5, mode='nearest')
    span = (cc >= c0 - 2) & (cc <= c1 + 2)
    X = cc + OX
    # t: 0 at the inner corner (towards the axis), 1 at the outer corner
    xin, xout = (X[c0], X[c1]) if side > 0 else (X[c1], X[c0])
    t = np.clip((X - xin) / (xout - xin), 0, 1)
    h = np.interp(t, [0, 0.35, 0.7, 1.0], [2.6, 3.4, 6.4, 8.2])
    d = yl[None, :] - YY                                  # px above the liner top
    skinlike = ((img[..., 0] - img[..., 1]) > 38) & (luma(img) > 60)
    zone = span[None, :] & (d > -0.5) & (d < 14.5) & skinlike
    zone = ndi.binary_opening(zone, iterations=1) | (zone & (d < 3))
    # local skin: the field, corrected per column by the skin 15..18 px above the liner
    ref = (d >= 15) & (d < 19) & span[None, :] & skinlike
    off = np.zeros((CW, 3))
    for k in range(3):
        num = (np.where(ref, img[..., k] - skin[..., k], 0)).sum(0)
        den = ref.sum(0)
        o = np.where(den > 0, num / np.maximum(den, 1), np.nan)
        okk = ~np.isnan(o)
        o = np.interp(cc, cc[okk], o[okk]) if okk.any() else np.zeros(CW)
        off[:, k] = ndi.gaussian_filter1d(o, 4.0, mode='nearest')
    tgt = skin + off[None, :, :]
    # cel lid band, anti-aliased edge
    band = np.clip(h[None, :] - d + 0.5, 0, 1)
    tgt = tgt * (1 - band[..., None] + band[..., None] * LID_MUL)
    w = np.clip((14.5 - d) / 3.5, 0, 1) * zone
    img = img * (1 - w[..., None]) + tgt * w[..., None]
    # final: loose ink ticks on the lid (the eye layer's dashed crease / hatch marks, judges' 'dashed double
    # creases') are painted out too; outer-third lashes (t >= 0.62) and the hair locks' own outlines are kept
    Yi = luma(img)
    sati = img.max(-1) - img.min(-1)
    hairpx = (Yi > 190) & (sati >= 45) & (sati < 95)
    near_hair = ndi.binary_dilation(hairpx, iterations=3)
    tick = span[None, :] & (d >= 2.0) & (d < 14.5) & (Yi < 150) & (t[None, :] < 0.62)
    lab, n = ndi.label(tick, structure=np.ones((3, 3)))
    rm = np.zeros_like(tick)
    for i, sl in enumerate(ndi.find_objects(lab)):
        comp = lab[sl] == i + 1
        if (comp & near_hair[sl]).any():
            continue
        rm[sl] |= comp
    rm = ndi.binary_dilation(rm, iterations=1) & (d >= 1.5) & (d < 15) & ~hairpx
    img[rm] = tgt[rm]
    # crease arc along the band's top on the outer 60 %
    sel = span & (t > 0.32) & (t < 0.97)
    xs = X[sel].astype(float)
    ys = yl[sel] - h[sel] - 0.4
    o = np.argsort(xs)
    C = np.stack([xs[o], ys[o]], 1)
    C = catmull(C[::3], n_per=6)
    kn = [(0, 0.2), (0.3, 1.15), (0.85, 1.3), (1, 0.4)] if side > 0 else [(0, 0.4), (0.15, 1.3), (0.7, 1.15),
                                                                            (1, 0.2)]
    img = over(img, CREASE, strokec(C, kn) * 1.0 * np.clip((luma(img) > 60) * 1.0, 0, 1))
    return img


BROW_R = [(826.0, 238.5), (838.5, 231.0), (853.0, 226.8), (866.0, 227.8), (873.5, 232.0), (876.5, 236.0)]
BROW_KNOTS = [(0, 0.8), (0.07, 2.3), (0.32, 3.4), (0.62, 3.2), (0.86, 2.6), (1.0, 0.6)]
NOTCH = (0.645, 0.695)


def brow_cov(pts, notch=None):
    C = catmull(pts, n_per=20)
    D, s = resample(C, 0.1)
    L = s[-1]
    w = profile(s, L, BROW_KNOTS)
    cov, _ = a2.stroke_coverage(D - [OX, OY], w, SH, ss=6, edge_sigma=a2.EDGE_SIGMA)
    if notch is not None:
        # a clean slit, roughly perpendicular to the brow (tilted 18 deg), 2.9 px wide, cut at supersampling
        tm = 0.5 * (notch[0] + notch[1])
        i = int(np.argmin(np.abs(s - tm * L)))
        p = D[i]
        T = D[min(i + 5, len(D) - 1)] - D[max(i - 5, 0)]
        T /= np.linalg.norm(T)
        ang = np.radians(18)
        Tr = np.array([T[0] * np.cos(ang) - T[1] * np.sin(ang), T[0] * np.sin(ang) + T[1] * np.cos(ang)])
        half = 0.5 * (notch[1] - notch[0]) * L
        # signed distance along Tr from the slit centre (supersampled AA)
        ss = 6
        gy, gx = np.mgrid[0:CH * ss, 0:CW * ss]
        X = OX - 0.5 + (gx + 0.5) / ss
        Y = OY - 0.5 + (gy + 0.5) / ss
        dd = np.abs((X - p[0]) * Tr[0] + (Y - p[1]) * Tr[1])
        keep = (dd > half).astype(np.float32)
        keep = keep.reshape(CH, ss, CW, ss).mean((1, 3))
        keep = cv2.GaussianBlur(keep, (0, 0), 0.3)
        cov = cov * keep
    return cov


def part_brows(img):
    covR = brow_cov(BROW_R, NOTCH)
    Lpts = [(2 * AX - x, y) for x, y in BROW_R]
    covL = brow_cov(Lpts, None)
    img = over(img, INK, covR)
    img = over(img, INK, covL)
    return img


def part_nose_mouth(img):
    # nose: a short ink hook at the tip on the shade side, on the axis
    img = over(img, INK, strokec(catmull([(796.0, 322.5), (796.6, 328.0), (798.8, 332.3), (803.2, 333.4)],
                                         n_per=12), [(0, 0.3), (0.35, 1.55), (0.75, 1.45), (1, 0.3)]))
    # mouth: one thin closed line, centred
    xs = np.linspace(781.0, 818.0, 80)
    ys = 362.8 + 0.5 * np.sin(np.pi * (xs - 781.0) / 37.0) ** 2 * 0.0 + 0.35 * np.sin(np.pi * (xs - 781) / 37.0)
    img = over(img, INK, strokec(np.stack([xs, ys], 1), [(0, 0.4), (0.18, 1.6), (0.5, 1.8), (0.82, 1.6),
                                                         (1, 0.4)]))
    return img


JAW_DX = np.array([0, 4, 8, 12, 16, 20, 24, 28, 32, 36, 40, 44, 48], float)
JAW_Y = np.array([411.0, 410.5, 408.0, 404.8, 402.5, 400.5, 398.5, 396.0, 393.5, 390.5, 387.5, 384.5, 381.0])
# chin cast shadow depth below the jaw line (final; judges + 7570699c: the originals' chin V is a heavy black band,
# ~11.6 px deep at our scale incl. the jaw line, against A's 4-9 px): 12 at the point, ~10.5 on the arms,
# tapering where it meets the neck lines
SH_DX = np.array([0, 10, 20, 28, 33, 37, 40], float)
SH_T = np.array([12.0, 11.4, 10.6, 9.8, 8.4, 5.6, 3.0])


def jaw_y(x):
    dx = np.abs(np.asarray(x, float) - AX)
    return np.interp(dx, JAW_DX, JAW_Y)


def quad_fit(img, known, sel, clamp=None):
    """Per-channel quadratic surface fitted (twice, rejecting outliers) to the known pixels, evaluated on sel."""
    ky, kx = np.nonzero(known)
    def basis(x, y):
        u, v = (x - AX) / 50.0, (y - 420.0) / 50.0
        return np.stack([np.ones_like(u), u, v, u * u, u * v, v * v], -1)
    A_ = basis(XX[ky, kx], YY[ky, kx])
    out = img.copy()
    Ar = basis(XX, YY)
    keep = np.ones(len(ky), bool)
    for it in range(2):
        coefs = []
        for c in range(3):
            coef, *_ = np.linalg.lstsq(A_[keep], img[ky[keep], kx[keep], c], rcond=None)
            coefs.append(coef)
        pred = np.stack([A_ @ cf for cf in coefs], -1)
        res = np.abs(pred - img[ky, kx]).max(-1)
        keep = res < max(np.percentile(res, 80), 3.0)
    fit = np.stack([Ar @ cf for cf in coefs], -1)
    return fit


def part_chin_neck(img):
    """Chin cast shadow (the originals' heavy black V) and a clean, slim neck: r1's soft wavy muscle strokes, the
    ghost V under the chin and the grey jaw-corner smudges are replaced by one smooth neck-skin surface; the neck
    edges are re-inked crisp (A's vector lines)."""
    xs = np.linspace(AX - 40.0, AX + 40.0, 161)
    up = np.stack([xs, jaw_y(xs) - 0.6], 1)
    T = np.interp(np.abs(xs - AX), SH_DX, SH_T)
    low = np.stack([xs, jaw_y(xs) + T], 1)
    lowy = np.interp(XX, low[:, 0], low[:, 1])
    neck_hw = np.interp(YY, [388, 392, 418, 432, 444, 458], [37.0, 36.0, 37.2, 39.5, 43.0, 44.8])
    inside = np.abs(XX - AX) < neck_hw - 1.5
    # neck skin: one smooth surface fitted to the neck's own clean skin (r1's lines rejected as outliers)
    Y_ = luma(img)
    zone = inside & (YY > lowy - 1.0) & (YY < 456)
    known = inside & (np.abs(XX - AX) < neck_hw - 5) & (YY > lowy + 3) & (YY < 452) & (Y_ > 95)
    fit = quad_fit(img, known, zone)
    a = np.clip(np.minimum(neck_hw - 1.5 - np.abs(XX - AX), 2.0) / 2.0, 0, 1) * zone
    img = img * (1 - a[..., None]) + fit * a[..., None]
    # the jaw-corner pockets between the jaw line, the neck line and the hair (r1's grey smudges): hair colour
    # continued from the hair beside them
    for side in (-1, 1):
        pocket = (np.abs(XX - AX) > neck_hw + 1.2) & (np.abs(XX - AX) < neck_hw + 12) & (YY > jaw_y(XX) + 1.8) & \
                 (YY < 414) & ((XX - AX) * side > 0)
        hairish = ((img[..., 0] - img[..., 1]) < 42) & (Y_ > 120) & ~pocket
        kn = hairish & (np.abs(XX - AX) > neck_hw + 4) & (np.abs(XX - AX) < neck_hw + 26) & (YY > 384) & \
            (YY < 440) & ((XX - AX) * side > 0)
        bad = pocket & ((np.abs(img - HAIR_MID).max(-1) > 30) | (Y_ < 150))
        img = np.where(bad[..., None], norm_fill(img, kn, bad, sigmas=(2, 4, 8)), img)
    # the shadow V (crisp vector fill), from just above the jaw line's top edge
    poly = np.vstack([up, low[::-1]])
    img = over(img, INK, fillc(poly))
    # neck lines (left / right), from under the jaw to v14's lines at the mask bottom
    for side in (-1, 1):
        pts = [(AX + side * 36.4, 389.0), (AX + side * 36.4, 398.0), (AX + side * 36.6, 404.0),
               (AX + side * 37.2, 418.0), (AX + side * 39.5, 432.0), (AX + side * 43.0, 444.0),
               (AX + side * 44.5, 452.0), (AX + side * 44.8, 458.0)]
        C = catmull(pts, n_per=16)
        img, _ = reline(img, C, [(0, 2.4), (0.15, 2.7), (0.6, 2.6), (0.85, 2.0), (1, 0.6)], erase_r=3.2, band=4.0)
    return img


# ------------------------------------------------------------------ build
def build(kinds=('clothed', 'bare')):
    base = np.load(os.path.join(WORK, 'base.npy')).astype(float)
    bg = bg_image()
    pal_full = load_rgb(os.path.join(F17, 'A', 'work', 'pal', 'r1c_result.png'))
    Lr1 = crop(np.asarray(Image.open(os.path.join(F17, 'maps', 'r1_clothed_labels.png'))))
    eyes = eye_layers()
    out = {}
    for kind in kinds:
        img = base.copy()
        img, scov = part_top_hair(img, bg, kind)
        img = part_cap(img, kind, scov)
        if kind == 'bare':
            img = part_lock_bare(img)
        img = part_bangs(img)
        if kind == 'bare':
            img = part_fringe_bare(img, base)
        img = part_temples(img)
        img = part_outline_rim(img)
        img, al = part_ahoge(img, pal_full)
        img = part_crown_restroke(img)
        # face features
        skin = skin_field(base)
        for (lay, ref), side in zip(eyes, (1, -1)):
            img = eye_composite(img, lay, ref)
            img = clean_lids(img, lay, skin, side)
            img = aa_whites(img, lay)
        img = part_brows(img)
        # final: the central lock's right edge lost its ink for 8 px where it crosses her left brow's inner end
        img = over(img, INK, strokec(catmull([(828.2, 234.5), (827.2, 237.0), (826.2, 240.0), (825.4, 243.0),
                                              (824.6, 246.0), (823.8, 249.0), (823.2, 251.0)], n_per=8),
                                     [(0, 0.6), (0.2, 1.8), (0.8, 1.8), (1, 0.6)]))
        img = part_strands(img, kind)    # the loose strands cross over the brows
        img = part_nose_mouth(img)
        img = part_chin_neck(img)
        if kind == 'clothed':
            skinish = (img[..., 0] - img[..., 2] > 55) & (luma(img) < 190)
            img = part_visor(img, skinish)
        img = np.clip(img, 0, 255)
        out[kind] = img
        np.save(os.path.join(WORK, 'top_%s.npy' % kind), img.astype(np.float32))
        save_crop_png(os.path.join(LOOK, 'top_%s_1x.png' % kind), img)
        save_crop_png(os.path.join(LOOK, 'top_%s_2x.png' % kind), img, box=(620, 60, 1000, 460), scale=2)
    return out


if __name__ == '__main__':
    kinds = sys.argv[1:] or ['clothed', 'bare']
    build(kinds)
    print('top done')
