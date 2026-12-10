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


def x_r1(side, y):
    P_ = LEFT_R1 if side < 0 else RIGHT_R1
    return np.interp(y, P_[:, 1], P_[:, 0])


def hw_dome(y):
    a, yc, b, n = 140.0, 212.0, 124.0, 2.5
    t = np.clip((yc - np.asarray(y, float)) / b, 0, 1)
    return a * np.clip(1 - t ** n, 0, 1) ** (1 / n)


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
    yl = np.linspace(y_end_left, CROWN + 0.8, n)
    yr = np.linspace(CROWN + 0.8, y_end_right, n)
    left = np.stack([x_sil(-1, yl), yl], 1)
    right = np.stack([x_sil(1, yr), yr], 1)
    top = np.array([[AX - 14, CROWN + 0.15], [AX, CROWN], [AX + 14, CROWN + 0.15]])
    left = left[left[:, 0] < AX - 16]
    right = right[right[:, 0] > AX + 16]
    P_ = np.vstack([left, top, right])
    D, _ = resample(P_, 0.5)
    # light smoothing of the joined path
    k = 5
    Dp = np.vstack([np.repeat(D[:1], k, 0), D, np.repeat(D[-1:], k, 0)])
    ker = np.ones(2 * k + 1) / (2 * k + 1)
    Ds = np.stack([np.convolve(Dp[:, 0], ker, 'valid'), np.convolve(Dp[:, 1], ker, 'valid')], 1)
    Ds[:3] = D[:3]
    Ds[-3:] = D[-3:]
    return Ds


def silhouette_mask(ink_w=2.7):
    """Inside of the new silhouette (to the outer edge of the outline ink), over the full crop height."""
    ys = np.arange(OY, OY + CH, 1.0)
    out = np.zeros(SH, bool)
    xl = x_sil(-1, ys) - ink_w / 2
    xr = x_sil(1, ys) + ink_w / 2
    for i, y in enumerate(ys):
        if y < CROWN - 1:
            continue
        out[i] = (XX[i] >= xl[i]) & (XX[i] <= xr[i])
    return out


def sil_cov(ink_w=2.7):
    """Anti-aliased coverage of the silhouette interior (outer edge of the outline)."""
    ys = np.linspace(CROWN + 0.5, OY + CH + 2, 500)
    left = np.stack([x_sil(-1, ys) - ink_w / 2, ys], 1)
    right = np.stack([x_sil(1, ys) + ink_w / 2, ys], 1)
    top = np.array([[AX - 30, CROWN - 1.2], [AX, CROWN - ink_w / 2], [AX + 30, CROWN - 1.2]])
    poly = np.vstack([left[::-1], top, right])
    poly = np.vstack([poly, [[poly[-1, 0], OY + CH + 4], [poly[0, 0], OY + CH + 4]]])
    return fillc(poly)


# ------------------------------------------------------------------ visor geometry
VW = 112.0


def v_top(x):
    u = (np.asarray(x, float) - AX) / VW
    return 133.0 + 36.0 * u * u + 14.0 * u ** 8


def v_bot(x):
    u = (np.asarray(x, float) - AX) / VW
    return 205.0 + 8.0 * u * u + 10.0 * u ** 6


def v_crease(x):
    u = (np.asarray(x, float) - AX) / VW
    return 182.0 + 8.0 * u * u + 10.0 * u ** 6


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
    lk_l = np.interp(YY, [180, 202, 214, 232], [809.5, 807.5, 804.0, 795.0])
    lk_r = np.interp(YY, [176, 199, 212, 232], [847.0, 844.5, 840.5, 832.0])
    R = (XX > lk_l + 2.2) & (XX < lk_r - 2.2)
    ra = R * np.clip((YY - 203.0) / 4.0, 0, 1) * (1 - smooth01((YY - 216.0) / 4.0))
    # sample row 223 along the lock's slant (both its edges drift ~0.33 px left per row going down)
    mapx = (XX + (YY - 223.0) * 0.33 - OX).astype(np.float32)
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


# bare forehead: pointed windows of skin between the bangs (no flat fringe cut). A1/A2: apexes either side of a
# hanging lock tip T in the left gap; AR: apex of the narrow right window between E2 and the right bang.
BL_EXT = [(756.5, 203.0), (758.5, 197.0), (760.0, 192.0), (763.5, 185.0), (767.5, 180.5), (771.0, 178.5)]
TIP_L = [(771.0, 178.5), (775.5, 183.0), (781.5, 189.0), (787.3, 194.7)]       # the tip lock narrows into
TIP_R = [(809.4, 183.5), (803.0, 187.5), (797.5, 192.0), (792.7, 197.3)]       # strand S1 (root 790,196)
BR_EXT = [(847.0, 179.0), (849.0, 183.0), (851.6, 188.0), (853.0, 192.0), (855.0, 198.0)]


def part_fringe_bare(img, base):
    """Bare: the forehead shows in pointed windows between the bangs (as in v15face's bare and the originals),
    with a cel cast shadow under the hair edges. Skin is extended upwards from the base's forehead skin."""
    L_ = luma(base)
    known = ((base[..., 0] - base[..., 1]) > 50) & (L_ > 110) & (YY > 200) & (YY < 236) & (XX > 735) & (XX < 900)
    want = (YY > 160) & (YY < 236) & (XX > 735) & (XX < 900)
    skin = norm_fill(base, known, want & ~known, sigmas=(3, 6, 12, 24, 48))
    E1 = catmull(CAP_LINES['E1'], n_per=16)
    E2 = catmull(CAP_LINES['E2'], n_per=16)
    BL = catmull(BANG_L_EDGE, n_per=16)
    BR = catmull(BANG_R_EDGE, n_per=16)
    bl_ext = catmull(BL_EXT, n_per=12)
    tl = catmull(TIP_L, n_per=12)
    tr = catmull(TIP_R, n_per=12)
    br_ext = catmull(BR_EXT, n_per=12)
    # left window(s): B_L up to A1, down the tip's left edge to T, up its right edge to A2 (on E1), down E1
    e1 = E1[(E1[:, 1] >= 183.5)]
    bl = BL[BL[:, 1] <= 226]
    polyL = np.vstack([bl[::-1], bl_ext[3:], tl[1:], tr[::-1], e1, [[803.0, 226.0]]])
    # right window: E2 down from AR, B_R up to AR
    e2 = E2[(E2[:, 1] >= 179.0)]
    br = BR[BR[:, 1] <= 226]
    polyR = np.vstack([br_ext[::-1][2:], e2, [[838.0, 226.0]], br[::-1]])
    fade = 1 - smooth01((YY - 212.0) / 10.0)
    for poly in (polyL, polyR):
        img = over(img, skin, fillc(poly) * fade)
    # the hanging tip itself is hair (it reaches below the old fringe line)
    tip = np.vstack([tl, tr[::-1], [[809.4, 176.0], [771.0, 172.0]]])
    img = over(img, HAIR, fillc(tip))
    img = wedge(img, tr, -1, 0.0, 0.9, 4.0, col=HAIR_SH, clip=fillc(tip))
    # cel cast shadow along the window tops (under the bangs), clipped to the skin windows
    win = np.clip(fillc(polyL) + fillc(polyR), 0, 1) * fade
    for C, kn in ((np.vstack([bl_ext[::-1], tl[1:]]), [(0, 9.0), (0.55, 11.0), (1, 4.0)]),
                  (np.vstack([tr[::-1], e1[e1[:, 1] < 214][1:]]), [(0, 4.0), (0.45, 11.0), (1, 7.0)]),
                  (np.vstack([e2[e2[:, 1] < 214][::-1], br_ext[1:]])[::-1], [(0, 6.0), (0.4, 10.0), (1, 6.0)])):
        a = strokec(C, kn) * win
        img = img * (1 - a[..., None] + a[..., None] * SKIN_SH_MUL[None, None, :])
    # ink: bang edge extensions, tip edges (tapered into the tip)
    img = over(img, INK, strokec(bl_ext, [(0, 1.8), (0.6, 1.6), (1, 1.1)]))
    img = over(img, INK, strokec(tl, [(0, 1.1), (0.4, 1.4), (1, 1.0)]))
    img = over(img, INK, strokec(tr, [(0, 1.2), (0.4, 1.5), (1, 1.0)]))
    img = over(img, INK, strokec(br_ext, [(0, 1.0), (0.5, 1.5), (1, 1.7)]))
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
    a = strokec(E, [(0, 1.6), (0.55, 1.9), (0.9, 1.3), (1, 0.5)])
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
    a = strokec(E, [(0, 1.6), (0.55, 1.9), (0.9, 1.4), (1, 0.6)])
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
        img = over(img, INK, strokec(C, [(0, 1.2), (0.15, 1.8), (0.8, 1.9), (1, 1.7)]))
    return img


def strand(img, spine, w0, col=HAIR):
    """A thin loose pointed strand: fill, a highlight, inked edges."""
    poly, left, right, D = lock_poly(spine, [(0, w0), (0.5, w0 * 0.75), (1, 0.0)])
    cov = fillc(poly)
    img = over(img, col, cov)
    for Ed in (left, right):
        img = over(img, INK, strokec(Ed, [(0, 0.9), (0.6, 0.9), (1, 0.3)]))
    return img


def part_strands(img):
    img = strand(img, [(790.0, 196.0), (781.0, 214.0), (768.0, 231.0), (757.0, 243.0), (749.0, 252.0)], 6.0)
    return img


def visor_poly():
    """Front of the visor band: arched top and bottom, ends slanting slightly outwards going down, rounded
    corners (top corners rounder: the band turns back around the head there)."""
    xt = np.linspace(AX - VW * 0.90, AX + VW * 0.90, 120)
    top = np.stack([xt, v_top(xt)], 1)
    xb = np.linspace(AX + VW * 0.95, AX - VW * 0.95, 120)
    bot = np.stack([xb, v_bot(xb)], 1)
    yt, yb = v_top(AX + VW), v_bot(AX + VW)
    # the end tapers: the top corner turns down steeply (the band wraps back round the head), a short
    # near-vertical end, then a rounded bottom corner
    right_end = np.array([[AX + VW * 0.945, yt - 3.0], [AX + VW * 0.985, yt + 2.0], [AX + VW + 1.0, yt + 8.0],
                          [AX + VW + 1.6, 0.5 * (yt + yb) + 2], [AX + VW + 1.2, yb - 7.0],
                          [AX + VW - 1.5, yb - 2.0]])
    left_end = right_end[::-1].copy()
    left_end[:, 0] = 2 * AX - left_end[:, 0]
    P_ = np.vstack([top[::3], right_end, bot[::3], left_end])
    return catmull(P_, n_per=6, closed=True)


def part_visor(img, skinmask):
    poly = visor_poly()
    cov = fillc(poly)
    # cast shadow under the visor first (on hair and skin): a crisp cel band under the bottom edge
    xs = np.linspace(AX - VW - 2, AX + VW + 2, 120)
    u = (xs - AX) / VW
    d = 6.5 + 3.5 * (1 - u * u)
    sh = np.vstack([np.stack([xs, v_bot(xs) - 2], 1), np.stack([xs[::-1], (v_bot(xs) + d)[::-1]], 1)])
    shc = fillc(sh)
    m_skin = np.where(skinmask[..., None], SKIN_SH_MUL[None, None, :], HAIR_SH_MUL[None, None, :])
    img = img * (1 - shc[..., None] + shc[..., None] * m_skin)
    # front face colours
    vis = np.empty_like(img)
    vis[:] = V_RED
    # shade zone on the left (light from the right): boundary from (766, top) to (748, bottom)
    yb = YY
    tb = np.clip((yb - 133.0) / (226.0 - 133.0), 0, 1)
    bnd = 768.0 - 20.0 * tb - 5.0 * np.sin(np.pi * tb)
    zone = fillc(np.array([[600, 100], [bnd[0, 0], 100]])) if False else None
    shade = (XX < bnd)
    shade_a = np.clip((bnd - XX) + 0.5, 0, 1)
    vis = vis * (1 - shade_a[..., None]) + V_SH * shade_a[..., None]
    # left end face (maroon) and its light edge
    e_l = AX - VW + 20.0 - 5.0 * tb
    end_a = np.clip((e_l - XX) + 0.5, 0, 1)
    vis = vis * (1 - end_a[..., None]) + V_END * end_a[..., None]
    edge_a = np.clip((AX - VW + 3.8 - XX) + 0.5, 0, 1)
    vis = vis * (1 - edge_a[..., None]) + V_END_EDGE * edge_a[..., None]
    # right end face
    e_r = AX + VW - 16.0 + 4.0 * tb
    end_r = np.clip((XX - e_r) + 0.5, 0, 1)
    vis = vis * (1 - end_r[..., None]) + V_END_R * end_r[..., None]
    # lower band (below the crease) a touch darker on the lit side
    below = np.clip(YY - v_crease(XX) + 0.5, 0, 1)
    vis = vis * (1 - 0.10 * below[..., None]) + (V_RED * 0.88) * 0.10 * below[..., None]
    img = over(img, vis, cov)
    # sheen streak on the lit part of the band
    xs = np.linspace(784, 884, 80)
    seg = np.stack([xs, v_top(xs) + 7.5], 1)
    hl = strokec(seg, [(0, 0.5), (0.3, 7.0), (0.75, 6.0), (1, 0.5)], sigma=1.6)
    img = over(img, V_RED_HL, hl * cov * 0.55)
    # ink: outline (bottom heavier), crease
    D, s = resample(np.vstack([poly, poly[:1]]), 0.25)
    w = np.where(D[:, 1] > v_crease(D[:, 0]) + 6, 2.6, 2.1)
    w = ndi.uniform_filter1d(w, 40, mode='wrap')
    a, _ = a2.stroke_coverage(D - [OX, OY], w, SH, ss=4, edge_sigma=a2.EDGE_SIGMA)
    img = over(img, INK, a)
    xs = np.linspace(AX - VW + 5, AX + VW - 5, 120)
    cr = np.stack([xs, v_crease(xs)], 1)
    img = over(img, INK, strokec(cr, [(0, 0.3), (0.1, 1.6), (0.9, 1.6), (1, 0.3)]))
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
    img = over(img, INK, strokec(catmull([(794.6, 322.5), (795.2, 328.0), (797.4, 332.3), (801.8, 333.4)],
                                         n_per=12), [(0, 0.3), (0.35, 1.55), (0.75, 1.45), (1, 0.3)]))
    # mouth: one thin closed line, centred
    xs = np.linspace(781.0, 818.0, 80)
    ys = 362.8 + 0.5 * np.sin(np.pi * (xs - 781.0) / 37.0) ** 2 * 0.0 + 0.35 * np.sin(np.pi * (xs - 781) / 37.0)
    img = over(img, INK, strokec(np.stack([xs, ys], 1), [(0, 0.4), (0.18, 1.6), (0.5, 1.8), (0.82, 1.6),
                                                         (1, 0.4)]))
    return img


def part_chin_neck(img):
    """Chin shadow (thinner black wedge under the jaw) and neck lines (slim neck)."""
    jaw = np.array([[752.0, 383.5], [776.0, 397.5], [799.5, 410.0], [823.0, 397.5], [847.0, 383.5]])
    J = catmull(jaw, n_per=20)
    D, s = resample(J, 0.5)
    t = (D[:, 0] - AX) / 47.5
    dpx = 1.0 + 7.6 * (1 - np.abs(t)) ** 1.25
    # lower edge of the shadow
    low = D + np.stack([np.zeros(len(D)), dpx], 1)
    # first restore neck skin where r1's thicker shadow was (below the new lower edge, above y 432)
    old = (luma(img) < 60) & (YY > 385) & (YY < 432) & (np.abs(XX - AX) < 50)
    lowy = np.interp(XX, low[:, 0], low[:, 1])
    restore = ndi.binary_dilation(old & (YY > lowy - 1.0), iterations=1) & (YY > lowy - 1.0)
    neck_hw = np.interp(YY, [392, 418, 432, 444, 458], [36.0, 37.2, 39.5, 43.0, 44.8])
    inside = np.abs(XX - AX) < neck_hw
    known = (YY > 418) & (YY < 446) & (np.abs(XX - AX) < neck_hw - 4) & (luma(img) > 70)
    img = norm_fill(img, known, restore & inside, sigmas=(3, 6, 12, 24))
    knownh = (YY > 380) & (YY < 440) & (np.abs(XX - AX) > neck_hw + 4) & (np.abs(XX - AX) < neck_hw + 16) & \
        (luma(img) > 110) & ~old
    img = norm_fill(img, knownh, restore & ~inside, sigmas=(2, 4, 8, 16))
    poly = np.vstack([D, low[::-1]])
    img = over(img, INK, fillc(poly))
    # neck lines (left / right), from under the jaw to v14's lines at the mask bottom
    for side in (-1, 1):
        pts = [(AX + side * 36.0, 392.0), (AX + side * 36.5, 404.0), (AX + side * 37.2, 418.0),
               (AX + side * 39.5, 432.0), (AX + side * 43.0, 444.0), (AX + side * 44.5, 452.0),
               (AX + side * 44.8, 458.0)]
        C = catmull(pts, n_per=16)
        img, _ = reline(img, C, [(0, 2.7), (0.6, 2.6), (0.85, 2.0), (1, 0.6)], erase_r=3.2, band=4.0)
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
        # face features
        for lay, ref in eyes:
            img = eye_composite(img, lay, ref)
        img = part_brows(img)
        img = part_strands(img)          # the loose strands cross over the brows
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
