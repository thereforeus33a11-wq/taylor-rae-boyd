#!/usr/bin/env python3
"""paint.py - fix16 front chest, FINAL build (artist B's proxy painter + grafts + review fixes).

Inputs (read only): fix14/front/{bare,clothed}_v14.png, measure/allowed_mask.png,
measure/target.json, final/work/proxy.npz (python tools/proxy.py), tools/curves.py,
final/work/band_calib.json (python tools/band.py).
Outputs: final/bare_v16chest.png, final/clothed_v16chest.png, final/mask*.png,
final/work/paint_info.json and debug images.

The left half is painted; the right half runs the same code on the image mirrored about
x = 800 (pixel i <-> 1600 - i), so each half keeps its own v14 pixels. The bare right half
is then copied from the left half wherever v14's own bare chest is symmetric, so the bare
chest is an exact mirror except at v14's 83 asymmetric px (and a 2 px ring around them).

BARE (per half)
 1. Wall: v14 pale skin with the old mound's shading removed. The harmonic fill now also
    covers the upper chest from the mask top down (v14's own ring at y ~521 is gone).
 2. Pale form: the proxy shading change (dome light, highlight, lower-pole gradient), with
    the cavity term kept off the upper pole, the rim term only on the medial flank, and an
    explicit lateral gradient (darkest next to the lateral ink, lighter toward the areola).
 3. Lower pole: ONE cel terminator = the U ink offset inward (13 px at the bottom, 7 px at
    the medial end, ~9 px up the lateral side, fading out by y 595). Below it: tan core
    #C47A5F on tan, wall x (core/lit) on pale. Above it: lit tan / lit pale. 4x AA edges.
 4. Cast shadow: one flat v14 rib-tan shade, <= 6 px at the lowest point, tapered to 0 at
    both ends, 4x AA lower edge.
 5. Ink: one tapered stroke (curves.ink_path widths), v14 colour (18,11,9), 8x box filter.
 6. v14's lateral ink above the join is kept (AA re-mixed); areola/nipple carried over.
 7. v14 skin grain (A's grain_field, nearest, x0.9) on the new flat fills.
CLOTHED (per half)
 8. Shirt fill for the rows the band vacates: local clean-shirt median + v14 shirt grain,
    never sampling logo rows (A's fill).
 9. Shirt form: flat cel shapes in v14's shirt shadow tones (FOLDS flags).
10. Hem band: C's per-column renderer (band.py), calibrated to v14's ink weights.
11. Below the band: the new bare pixels. v14 kept left of x 678, crossfade to x 683.
Usage: python tools/paint.py [--tag name] [--params file.json]
"""
import argparse
import json
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from scipy import sparse
from scipy.spatial import cKDTree
from scipy.sparse.linalg import spsolve

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from curves import Curves, INK_JOIN_Y, ROOT, CHEST, BDIR, TARGET  # noqa: E402
import band as BAND  # noqa: E402

WORK = os.path.join(BDIR, 'work')
X0, X1, Y0, Y1 = 600, 801, 490, 700           # working box (left half), same as the proxy
SS = 4                                        # proxy / cel supersampling
SSI = 8                                       # ink supersampling
INK = np.array([18.0, 11.0, 9.0])             # v14 ink core (18,11,9)
TAN_CORE = np.array([196.0, 122.0, 95.0])     # #C47A5F (side #C6785E)
SHIRT_SH = np.array([166.0, 162.0, 178.0])    # v14 shirt shadow #A6A2B2
SHIRT_LT = np.array([202.0, 198.0, 207.0])    # lighter step (50 % toward the shirt white)
WEDGE = np.array([162.0, 159.0, 175.0])       # v14's lateral wedge tone (x 645-650, y 565-585)
LOGO_BOX = (845, 540, 913, 587)               # v14 logo bbox (target.json)

P = dict(
    k_dark=18.0, k_lite=20.0, k_hl=10.0, hl_sigma=0.25, hl_el=46.0, ls_blur=6.0,
    k_rim=18.0, k_dome=7.0, k_low=0.0, k_cav=1.5, cav_sigma=8.0, low_soft=1.0,
    lat_dark=17.0,            # luma below the lit plane right at the lateral ink (row 580)
    lat_d0=2.0, lat_d1=40.0,  # round 2: dark right at the ink, lit by d1 (d0 5 made a flat dark crescent)
    tan_lit_luma=165.0,       # lit tan in the crescent (side 158-169 under its tan line)
    cast_luma=158.0,          # cast shadow: v14 rib-tan shade (>= core luma 141; lighter than 160 keeps the fold ink edge crisp under qgate a2)
    cast_h=6.0, cast_x=(688.0, 720.0, 756.0),     # round 2: ends with the drawn stroke
    term_x=(717.0, 745.0, 783.0), term_o=(13.0, 11.0, 7.0),
    term_lat_y=(612.0, 642.0),  # round 2: the lateral side of the crescent tapers to a point (0 at y 612, full by 642)
    term_close=(-16.0, 0.0),    # round 2: the crescent closes onto the outline with the stroke's taper (open end)
    grain_k=0.9,
    folds_blade=0, folds_lens=0, folds_valley=0, lens_h=4.0,   # round 2: blades and lens replaced by shirt_shade
    shade=1, hl_shade=0.6,    # round 2: shirt form shadow; bright line under it toned 60 % toward the shadow
    hl_w=1.6,                 # bright line width (calibrated 1.4 gives 70 % of columns >= 244; 1.6 gives 95 %)
    xjoin=(667, 672),          # round 2: the arch leaves v14 at x 668 (C1); crossfade 667-672
    hl_seam=(672.0, 681.0),    # round 2: v14 has no bright line where the wedge meets the band (x < 676)
    prof_seam=(680.0, 694.0),  # round 2: per-column band profiles at the seam, +-8 median from x 694
)


def luma(a):
    return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114


def load(p):
    return np.asarray(Image.open(p).convert('RGB')).astype(np.float64)


def sst(a, b, v):
    t = np.clip((np.asarray(v, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mirror_img(a):
    """b[:, x] = a[:, 1600 - x] for x in 0..1600 (mirror about x = 800)."""
    b = a.copy()
    W = a.shape[1]
    xs = np.arange(W)
    src = 1600 - xs
    ok = (src >= 0) & (src < W)
    b[:, ok] = a[:, src[ok]]
    return b


def up(a, s):
    return np.repeat(np.repeat(a, s, 0), s, 1)


def down(a, s):
    h, w = a.shape[0] // s, a.shape[1] // s
    return a.reshape(h, s, w, s, *a.shape[2:]).mean((1, 3))


# ----------------------------------------------------------------- ramps
def build_ramp(rgb, sel, lo, hi):
    Y = luma(rgb)[sel]
    C = rgb[sel]
    bins = np.arange(lo, hi + 1)
    out = np.full((len(bins), 3), np.nan)
    for i, b in enumerate(bins):
        m = (Y >= b - 0.5) & (Y < b + 0.5)
        if m.sum() >= 12:
            out[i] = np.median(C[m], 0)
    ok = ~np.isnan(out[:, 0])
    for ch in range(3):
        p = np.polyfit(bins[ok], out[ok, ch], 2)
        fill = np.polyval(p, bins)
        out[~ok, ch] = fill[~ok]
    out = ndi.uniform_filter1d(out, 5, axis=0, mode='nearest')
    return bins.astype(float), out


def ramp_eval(bins, tab, Y):
    Y = np.clip(Y, bins[0], bins[-1])
    return np.stack([np.interp(Y, bins, tab[:, c]) for c in range(3)], -1)


def build_ramps(bare14):
    by, bx = slice(500, 700), slice(640, 961)
    b = bare14[by, bx]
    Y = luma(b)
    rg = b[..., 0] - b[..., 1]
    dark = ndi.binary_dilation(Y < 120, iterations=2)
    yy, xx = np.mgrid[500:700, 640:961]
    areola = (np.hypot(xx - 709, yy - 579) < 13) | (np.hypot(xx - 891, yy - 579) < 13)
    pale = (rg < 46) & (Y > 150) & ~dark & ~areola
    tan = (rg >= 46) & (Y > 110) & ~dark
    return dict(pale=build_ramp(b, pale, 170, 226), tan=build_ramp(b, tan, 120, 190))


# --------------------------------------------------------------- Laplace fill
def laplace_fill(img, unknown, known):
    H, W = unknown.shape
    idx = -np.ones((H, W), int)
    ys, xs = np.nonzero(unknown)
    idx[ys, xs] = np.arange(len(ys))
    n = len(ys)
    rows, cols, vals = [], [], []
    rhs = np.zeros((n, img.shape[2]))
    diag = np.zeros(n)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        qy, qx = ys + dy, xs + dx
        inb = (qy >= 0) & (qy < H) & (qx >= 0) & (qx < W)
        qy2, qx2 = np.clip(qy, 0, H - 1), np.clip(qx, 0, W - 1)
        isu = inb & unknown[qy2, qx2]
        isk = inb & known[qy2, qx2] & ~unknown[qy2, qx2]
        diag += isu | isk
        k = np.nonzero(isu)[0]
        rows.append(k)
        cols.append(idx[qy2[k], qx2[k]])
        vals.append(-np.ones(len(k)))
        k = np.nonzero(isk)[0]
        rhs[k] += img[qy2[k], qx2[k]]
    rows.append(np.arange(n))
    cols.append(np.arange(n))
    vals.append(np.maximum(diag, 1))
    A = sparse.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(n, n))
    out = img.copy()
    out[ys, xs] = spsolve(A.tocsc(), rhs)
    return out


# --------------------------------------------------------------- strokes
def dense_path(path, step=0.05):
    pts = [path[:1]]
    for a, b in zip(path[:-1], path[1:]):
        d = np.hypot(b[0] - a[0], b[1] - a[1])
        k = max(1, int(np.ceil(d / step)))
        t = (np.arange(1, k + 1) / k)[:, None]
        pts.append(a[None, :] * (1 - t) + b[None, :] * t)
    return np.vstack(pts)


def stroke_coverage(path, x0, y0, w, h, s):
    """Coverage at 1x of a variable-width round-capped stroke (dense (x, y, width)
    samples), binary at s x s supersampling, box-filtered down."""
    gx = x0 + (np.arange(w * s) + 0.5) / s
    gy = y0 + (np.arange(h * s) + 0.5) / s
    dense = dense_path(path)
    tree = cKDTree(dense[:, :2])
    XX, YY = np.meshgrid(gx, gy)
    q = np.stack([XX.ravel(), YY.ravel()], 1)
    bx0, by0 = dense[:, 0].min() - 4, dense[:, 1].min() - 4
    bx1, by1 = dense[:, 0].max() + 4, dense[:, 1].max() + 4
    near = (q[:, 0] > bx0) & (q[:, 0] < bx1) & (q[:, 1] > by0) & (q[:, 1] < by1)
    cov = np.zeros(len(q))
    # exact disc union: test the k nearest centre samples (widths vary slowly)
    dist, ii = tree.query(q[near], k=8, distance_upper_bound=4.0)
    okk = np.isfinite(dist)
    ii2 = np.clip(ii, 0, len(dense) - 1)
    inside = okk & (dist <= dense[ii2, 2] / 2.0)
    cov[near] = inside.any(1).astype(float)
    return down(cov.reshape(h * s, w * s), s)


def path_query(path, XX, YY):
    """Distance to the path centre line, side (+1 inside the breast), width and the index
    of the nearest path sample."""
    tree = cKDTree(path[:, :2])
    q = np.stack([XX.ravel(), YY.ravel()], 1)
    d, i = tree.query(q)
    i = np.clip(i, 1, len(path) - 2)
    t = path[i + 1, :2] - path[i - 1, :2]
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    v = q - path[i, :2]
    cross = t[:, 0] * v[:, 1] - t[:, 1] * v[:, 0]
    side = np.where(cross < 0, 1.0, -1.0)
    return d.reshape(XX.shape), side.reshape(XX.shape), path[i, 2].reshape(XX.shape), i.reshape(XX.shape)


def grain_field(bare14, h, w):
    """A's grain_field (v14's own skin grain, high-pass sigma 1, tiled, nearest neighbour),
    with a structure-free donor: A's abdomen patch (x 690-770, y 700-780) carries the ab
    definition lines, which printed as streaks. This flat tan patch (x 892-932, y 1394-1434,
    no edge: smoothed-gradient max 0.16) has v14's tan grain (std 0.41). Used on the new tan
    fills only: v14's pale skin is nearly grain-free (std 0.12), so pale fills get none."""
    donor = bare14[1394:1434, 892:932]
    hp = donor - ndi.gaussian_filter(donor, (1.0, 1.0, 0))
    hp = np.clip(hp, -3, 3)
    reps = (int(np.ceil(h / hp.shape[0])) + 1, int(np.ceil(w / hp.shape[1])) + 1, 1)
    return np.tile(hp, reps)[:h, :w]


def shirt_grain(clo14):
    """A's SHIRT_HP: v14 shirt grain from a clean, logo-free patch (image-left chest)."""
    d = clo14[552:584, 690:782]
    return np.clip(d - ndi.gaussian_filter(d, (1.5, 1.5, 0)), -5, 5)


# --------------------------------------------------------------- terminator params
def term_offset(path):
    """Per path sample: terminator offset from the ink centre line (px) and cel strength.
    Round 2: one crescent, 13 px at the lowest point, tapering to a point up the lateral side
    (0 at y 612) and closing onto the outline just past the end of the drawn stroke, so the
    open medial end is not outlined by shading either."""
    x, y, w = path[:, 0], path[:, 1], path[:, 2]
    o_med = np.interp(x, P['term_x'], P['term_o'])
    o_lat = P['term_o'][0] * sst(P['term_lat_y'][0], P['term_lat_y'][1], y)
    i_low = int(np.argmin(np.abs(x - 717.0) + 50 * (y < 640)))
    idx = np.arange(len(x))
    o = np.where(idx <= i_low, o_lat, o_med)
    sa = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(y)))])
    inked = np.nonzero(w > 0)[0]
    s_end = float(sa[inked.max()])
    o = o * (1 - sst(s_end + P['term_close'][0], s_end + P['term_close'][1], sa))
    k = np.ones_like(o)
    return o, k


# =================================================================== bare
def paint_bare_half(bare14, mask, prox, C, ramps, grain, dbg):
    bx, by = slice(X0, X1), slice(Y0, Y1)
    Bv = bare14[by, bx].copy()
    M = mask[by, bx]
    h, w = M.shape
    YY1, XX1 = np.mgrid[Y0:Y1, X0:X1].astype(float)
    XX1c, YY1c = XX1 + 0.5, YY1 + 0.5
    Yb = luma(Bv)
    pb, pt = ramps['pale'], ramps['tan']

    xs_c = np.arange(X0, X1) + 0.5
    tan_new = C.tan(xs_c)[None, :].repeat(h, 0)
    path = C.ink_path()
    dist1, side1, wid1, _ = path_query(path, XX1c, YY1c)
    Bp = down(prox['B'], SS)
    inside_contour = (side1 > 0) | (dist1 <= wid1 / 2)

    # ---------------- old v14 structures
    dark = Yb < 120
    keep_ink = dark & (YY1c < INK_JOIN_Y) & (XX1c < 663)
    keep_ink = ndi.binary_dilation(keep_ink, iterations=1) & (YY1c < INK_JOIN_Y + 1) & (Yb < 185)
    rg = Bv[..., 0] - Bv[..., 1]
    pale14 = (rg < 46) & (Yb > 150)
    tan14 = (rg >= 46) & (Yb > 110)
    pale14 &= ~ndi.binary_dilation(tan14, structure=np.ones((3, 1), bool))
    rA = np.hypot(XX1c - 709.0, YY1c - 579.0)
    old_bot = np.interp(XX1c[0], [652, 656, 660, 668, 680, 700, 720, 740, 760, 772, 790, 796],
                        [600, 600, 618, 631, 641, 647, 648, 642, 635, 629, 625, 625]) + 3
    OF = (XX1c >= 652) & (XX1c <= 795) & (YY1c >= 518) & (YY1c <= old_bot[None, :]) & M
    OF &= ~keep_ink
    # upper chest (from the mask top), right of v14's lateral line: rebuilt too, so v14's
    # ring at y ~521 (the edge of its old dome light) does not survive
    tl = np.array(TARGET['left']['lower_contour_ink']['points'], float)[:9]      # (641,553)..(655.5,581.9)
    lat_line_x = np.interp(YY1c, tl[:, 1], tl[:, 0], left=646.0, right=656.0)
    U_up = M & pale14 & (YY1c < 600) & (XX1c > np.maximum(lat_line_x + 2.5, 646.0)) & (XX1c <= 795) & ~keep_ink
    newpale = (YY1 < tan_new) & M
    newpale_full = (YY1 + 1 <= tan_new) & M
    U = (OF | U_up | (newpale & ~pale14)) & newpale & ~keep_ink
    known = pale14 & ~U & ~keep_ink
    LW1 = down(prox['LW'], SS)
    fitsel = known & (XX1c > 641) & (YY1c > 505) & (YY1c < 640) & ~ndi.binary_dilation(Yb < 150, iterations=2)
    A_ = np.stack([np.ones(fitsel.sum()), LW1[fitsel], LW1[fitsel] ** 2], 1)
    cf, *_ = np.linalg.lstsq(A_, Yb[fitsel], rcond=None)
    Ypred = cf[0] + cf[1] * LW1 + cf[2] * LW1 ** 2
    Rp = ramp_eval(*pb, Ypred)
    resf = laplace_fill(Bv - Rp, U, known)
    # upper chest: a pure harmonic fill of v14's colour (no interior minimum, so no ring),
    # blended into the proxy-predicted wall by y 560
    harm = laplace_fill(Bv, U, known)
    wH = (1 - sst(535.0, 562.0, YY1c))[..., None]
    Wf = np.where(U[..., None], wH * harm + (1 - wH) * (Rp + resf), Bv)

    # ---------------- pale form shading (SS grid)
    LS, LW, nS = prox['LS'], prox['LW'], prox['nS']
    dL = LS - LW
    el = np.deg2rad(P['hl_el'])
    nh = np.array([0.0, -np.sin(el), np.cos(el)])
    Bn = prox['B'] / max(prox['B'].max(), 1e-6)
    hl = np.exp(-np.sum((nS - nh) ** 2, -1) / (2 * P['hl_sigma'] ** 2))
    hl *= np.clip((Bn - 0.12) / 0.45, 0, 1) ** 1.5
    gy_ = (Y0 + (np.arange(prox['B'].shape[0]) + 0.5) / SS)[:, None]
    gx_ = (X0 + (np.arange(prox['B'].shape[1]) + 0.5) / SS)[None, :]
    rad_ = np.maximum(np.hypot(gx_ - 709.0, gy_ - 579.0), 1e-6)
    cyu = np.clip(579.0 - gy_, 0, None) / rad_
    cyd = np.clip(gy_ - 579.0, 0, None) / rad_
    cxm = np.clip(gx_ - 709.0, 0, None) / rad_                 # medial direction cosine
    sm_ = np.clip(Bn / 0.45, 0, 1)
    gtop = 1.0 - cyu ** 2 * (1.0 - sm_ * sm_ * (3 - 2 * sm_))
    dLs = ndi.gaussian_filter(dL, P['ls_blur'] * SS)
    nxS = ndi.gaussian_filter(np.abs(nS[..., 0]), 1.0 * SS)
    nxW = prox_nxW(prox)
    rr_ = prox['r'].astype(np.float64)
    lowgrad = np.where(rr_ < 1, np.clip(rr_, 0, 1) ** 2 * cyd ** 2, 0.0)
    Sx = prox['S'].astype(np.float64)
    cav = np.clip(ndi.gaussian_filter(Sx, P['cav_sigma'] * SS, mode='reflect') - Sx, 0, None)
    w_cav = (1 - cyu ** 2) ** 2 * sst(-0.2, 0.4, cxm + cyd)   # valley + lower pole, never the upper pole
    w_rim = sst(0.1, 0.5, cxm)                                 # rim term on the medial flank only
    # lower pole (above the terminator it is the lit plane): soften the downward darkening
    k_dark_f = P['k_dark'] * (1 - P['low_soft'] * cyd ** 2 * sst(0.0, 0.5, rr_))
    dY = (np.where(dLs < 0, k_dark_f * dLs, P['k_lite'] * dLs)) * gtop \
        - P['k_rim'] * np.clip(nxS - nxW, 0, None) * gtop * w_rim - P['k_low'] * lowgrad \
        + P['k_hl'] * hl - P['k_cav'] * cav * w_cav + P['k_dome'] * np.clip(Bn, 0, 1) ** 1.2 * gtop
    # lateral third: replace the proxy's lateral fall-off with one gradient that is darkest
    # in the first lat_d0 px inside the lateral ink and reaches the lit plane by lat_d1 px
    gx = X0 + (np.arange(w * SS) + 0.5) / SS
    gy = Y0 + (np.arange(h * SS) + 0.5) / SS
    XXs, YYs = np.meshgrid(gx, gy)
    ext = np.vstack([np.column_stack([tl[:, 0], tl[:, 1], np.full(len(tl), 2.9)])[:-1], path])
    dE, sE, wE, _ = path_query(ext, XXs, YYs)
    d_in = np.clip(dE - wE / 2, 0, None)
    ang = np.rad2deg(np.arctan2(YYs - 579.0, XXs - 709.0))
    # lateral sector: the inked lateral side only (from the lower-lateral U up to the apex
    # level, fading out by 40 deg above it, where the dome edge leaves the ink and the
    # proxy's own soft flank shading takes over); faded to 0 at the soft footprint edge
    w_lat = np.where(ang >= 0, sst(100.0, 135.0, ang), 1 - sst(-180.0, -140.0, ang))
    s_up = np.clip((579.0 - YYs) / np.maximum(np.hypot(XXs - 709.0, YYs - 579.0), 1e-6), 0, 1)
    w_lat = w_lat * (1 - sst(0.0, 0.25, s_up) * sst(0.8, 1.0, rr_)) * (rr_ < 1.02) * (sE > 0)
    s_in = sst(P['lat_d0'], P['lat_d1'], d_in)
    dY_lat = (1 - s_in) * (-P['lat_dark']) + s_in * dY
    dY = (1 - w_lat) * dY + w_lat * dY_lat
    dY1 = down(dY, SS)
    Yw = luma(Wf)
    pale_new = Wf + ramp_eval(*pb, Yw + dY1) - ramp_eval(*pb, Yw)

    # ---------------- areola: v14 areola over the new skin by colour ratio (DECISIONS E)
    disc = rA <= 12.5
    ring = (rA > 12.5) & (rA <= 15.0)
    old_skin = laplace_fill(Bv, disc, ring)
    ratio = Bv / np.maximum(old_skin, 1)
    pale_new = np.where(disc[..., None], np.clip(ratio * pale_new, 0, 255), pale_new)

    # ---------------- lower pole: one cel terminator (SS grid)
    tan_s = C.tan(XXs)
    dS, sideS, widS, iS = path_query(path, XXs, YYs)
    insideS = sideS > 0
    o_p, k_p = term_offset(path)
    oS, kS = o_p[iS], k_p[iS]
    in_span = (XXs >= path[:, 0].min() - 1) & (XXs <= path[:, 0].max() + 6)
    c_lit = ramp_eval(*pt, np.array([P['tan_lit_luma']]))[0]
    c_cast = ramp_eval(*pt, np.array([P['cast_luma']]))[0]
    ratio_c = TAN_CORE / c_lit
    core_zone = insideS & in_span & (dS < oS) & (kS > 0.002) & (YYs > 583) & (iS < len(path) - 3)
    tanS = insideS & in_span & (YYs >= tan_s) & (YYs > 600)
    lab = np.zeros(XXs.shape, np.int8)          # 1 lit tan, 2 tan core, 5 pale core, 4 cast
    lab[tanS] = 1
    lab[tanS & core_zone] = 2
    paleS_core = core_zone & ~tanS & (YYs < tan_s)
    lab[paleS_core] = 5
    # cast shadow: flat, <= cast_h px under the ink at the lowest point, 0 at both ends
    xa, xm, xb = P['cast_x']
    u_ = np.where(XXs < xm, (XXs - xm) / (xm - xa), (XXs - xm) / (xb - xm))
    hcast = P['cast_h'] * np.clip(1 - u_ ** 2, 0, None)
    bot = path[path[:, 1] > 625]
    fy = np.interp(XXs[0], bot[:, 0], bot[:, 1], left=np.nan, right=np.nan)[None, :]
    fw = np.interp(XXs[0], bot[:, 0], bot[:, 2])[None, :]
    cast = (~insideS) & np.isfinite(fy) & (YYs > fy) & (YYs < fy + fw / 2 + hcast) & (hcast > 0) & (YYs >= tan_s)
    lab[cast] = 4

    # ---------------- assemble the bare crop at SS, then downsample
    pale_zone1 = newpale & ((Bp > 0.02) | U) & ~keep_ink
    under1 = Bv.copy()
    oldstuff = (OF | (dark & (XX1c > 652) & (YY1c > 588))) & M & ~keep_ink & ~newpale_full
    oldstuff &= (YY1c > 600)
    belowfold1 = (~inside_contour) & oldstuff
    if belowfold1.any():
        ribknown = M & ~oldstuff & ~newpale & (rg >= 46) & (Yb > 110) & (YY1c > 600)
        under1 = laplace_fill(under1, belowfold1, ribknown)
    # round 2: v14's chest tan with ALL old structures removed (inside the old contour too),
    # used where the open medial end fades the lower pole into the chest
    unk_o = ndi.binary_dilation(oldstuff | (dark & (XX1c > 700) & (YY1c > 600)), iterations=1) & M & ~newpale_full
    kn_o = M & ~unk_o & ~newpale & (rg >= 46) & (Yb > 110) & (YY1c > 600)
    under_open = laplace_fill(Bv, unk_o, kn_o) if unk_o.any() else Bv
    paleS = up(pale_zone1, SS) & (YYs < tan_s)
    pale_up = up(pale_new, SS)
    baseS = np.where(paleS[..., None], pale_up, up(under1, SS))
    cols = baseS.copy()
    cols[lab == 1] = c_lit
    # round 2, open medial end: past the end of the drawn stroke the lit-tan lower pole fades
    # into the chest's own tan (v14), so no value edge carries the outline on to the old tip
    saP = np.concatenate([[0], np.cumsum(np.hypot(np.diff(path[:, 0]), np.diff(path[:, 1])))])
    s_end = float(saP[np.nonzero(path[:, 2] > 0)[0].max()])
    wopen = sst(s_end - 14.0, s_end + 4.0, saP[iS])
    sel1 = (lab == 1) & (wopen > 0)
    cols[sel1] = (c_lit[None, :] * (1 - wopen[sel1][:, None]) + up(under_open, SS)[sel1] * wopen[sel1][:, None])
    cols[lab == 2] = TAN_CORE
    cols[lab == 4] = c_cast
    pcore = up(Wf, SS) * ratio_c
    kk = kS[..., None]
    sel5 = lab == 5
    cols[sel5] = (pale_up * (1 - kk) + np.minimum(pcore, pale_up) * kk)[sel5]
    bare_crop = down(cols, SS)
    lab_any = lab > 0
    touched = down(lab_any.astype(float), SS) > 0
    newmask1 = pale_zone1 | belowfold1
    # v14 tan grain on the new tan cel fills (lit tan, core, cast); not on pale or areola
    tanfill = down(((lab == 1) | (lab == 2) | (lab == 4)).astype(float), SS) > 0.5
    fill1 = tanfill & M & ~disc
    gk = P['grain_k'] * (1 - down(np.where(lab == 1, wopen, 0.0), SS))      # no extra grain on v14's own tan
    bare_crop = bare_crop + np.where(fill1[..., None], gk[..., None] * grain, 0.0)

    # ---------------- ink
    cov = stroke_coverage(path[path[:, 2] > 0], X0, Y0, w, h, SSI)
    bare_crop = bare_crop * (1 - cov[..., None]) + INK * cov[..., None]
    touched |= cov > 0

    # ---------------- re-mix v14's kept lateral ink AA with the new skin
    ka = keep_ink & (Yb > 13)
    if ka.any():
        ys, xs = np.nonzero(ka)
        for y, x in zip(ys, xs):
            for dx in range(1, 5):
                if x + dx < w and pale_zone1[y, x + dx]:
                    old = Bv[y, x + dx]
                    new = bare_crop[y, x + dx]
                    yo, yp = luma(old[None])[0], Yb[y, x]
                    a = np.clip((yo - yp) / max(yo - luma(INK[None])[0], 1), 0, 1)
                    bare_crop[y, x] = a * INK + (1 - a) * new
                    touched[y, x] = True
                    break

    changed_b = (newmask1 | touched) & M
    bare_out = np.where(changed_b[..., None], bare_crop, Bv)
    bare_out = np.clip(np.round(bare_out), 0, 255)
    if dbg is not None:
        dbg['lab'] = down((lab == 1) * 0.3 + (lab == 2) * 0.6 + (lab == 5) * 0.8 + (lab == 4) * 1.0, SS)
        dbg['dY'] = dY1
        dbg['Wf'] = Wf
        dbg['U'] = U
    return bare_out, changed_b


def prox_nxW(prox):
    W = prox['W'].astype(np.float64)
    zy, zx = np.gradient(W, 1.0 / SS)
    return np.abs(zx) / np.sqrt(1 + zx ** 2 + zy ** 2)


# =================================================================== clothed
def aa_poly_cov(poly, x0, y0, w, h, s=4):
    """Coverage of a closed polygon: binary fill at s x s supersampling, box-filtered."""
    import cv2
    m = np.zeros((h * s, w * s), np.uint8)
    pts = np.round(((np.asarray(poly, float) - [x0, y0]) * s - 0.5) * 16).astype(np.int32)
    cv2.fillPoly(m, [pts], 1, lineType=cv2.LINE_8, shift=4)
    return down(m.astype(float), s)


def lens_poly(xa, xb, ytop_fn, thick_fn, n=120):
    """Lens: lower edge on ytop_fn (the band's bright line), upper edge raised by thick."""
    xs = np.linspace(xa, xb, n)
    lo = np.array([ytop_fn(x) for x in xs])
    hi = lo - np.array([thick_fn(x) for x in xs])
    return np.vstack([np.stack([xs, lo], 1), np.stack([xs[::-1], hi[::-1]], 1)])


def blade_poly(p0, p1, w0, bend=0.0, n=60):
    """Tapered blade from p0 (base, width w0) to p1 (sharp tip), slightly bent."""
    t = np.linspace(0, 1, n)
    p0, p1 = np.array(p0, float), np.array(p1, float)
    d = p1 - p0
    nrm = np.array([-d[1], d[0]]) / np.linalg.norm(d)
    c = p0[None, :] + t[:, None] * d[None, :] + (bend * np.sin(np.pi * t))[:, None] * nrm[None, :]
    ww = w0 * (1 - t) ** 1.2 / 2
    a = c + ww[:, None] * nrm[None, :]
    b = c - ww[:, None] * nrm[None, :]
    return np.vstack([a, b[::-1]])


def shirt_form(shirt, C, x0, y0, w, h, logo_rows_free, dbg):
    """New flat shirt shapes (left half): drag blades, under-bust lens, valley. Mirrored by
    running on the mirrored image. Returns the new shirt crop and the coverage used."""
    out = shirt.copy()
    tot = np.zeros((h, w))
    shapes = []
    if P['folds_lens']:
        # thin lens in the lighter step on the band's bright line, x 690-772, <= 3.5 px tall,
        # thickest near x 735, tapered at both ends; kept at y >= 591
        def thick(x):
            u = (x - 731.0) / 43.0
            return P['lens_h'] * max(0.0, 1 - u * u) ** 1.2
        # lower edge just above the band's bright line, so the bright line stays (a lit roll)
        lo_off = BAND.CAL['hl_w'] + 0.25
        poly = lens_poly(688.0, 774.0, lambda x: float(C.hem_top(x)) + BAND.CAL['top_off'] - lo_off, thick)
        poly[:, 1] = np.maximum(poly[:, 1], 591.0)
        shapes.append(('lens', poly, SHIRT_LT, 1.0))
    if P['folds_valley']:
        # narrow inverted V between the breasts, concave sides following the medial domes,
        # from y ~585 down to the hem top at the centre V (x 778-822; left half to 800)
        ys = np.linspace(585.0, float(C.hem_top(800.0)) - 1.0, 60)
        tt = (ys - ys[0]) / (ys[-1] - ys[0])
        xl = 800.0 - 22.0 * tt ** 1.6
        poly = np.vstack([np.stack([xl, ys], 1), [[800.6, ys[-1]], [800.6, ys[0]]]])
        shapes.append(('valley', poly, SHIRT_LT, 1.0))
    if P['folds_blade']:
        # drag blades from v14's lateral wedge toward the apex; tips at x <= 685
        # bases inside v14's wedge (its inner edge: x 643 at y 540, 651 at 580, 668 at 612),
        # in the wedge's own tone so they grow out of it
        shapes.append(('blade1', blade_poly((646.0, 562.0), (684.0, 575.0), 5.0, bend=-1.5), WEDGE, 1.0))
        shapes.append(('blade2', blade_poly((651.0, 585.0), (682.0, 591.0), 4.0, bend=-0.8), WEDGE, 1.0))
    for name, poly, col, alpha in shapes:
        cov = aa_poly_cov(poly, x0, y0, w, h, 4) * alpha
        cov *= logo_rows_free
        out = out * (1 - cov[..., None]) + col[None, None, :] * cov[..., None]
        tot = np.maximum(tot, cov)
    if dbg is not None:
        dbg['form'] = tot
    return out, tot


# ------------------------------------------------------------------ round 2 shirt shading
SH = dict(cx=718.0, cy=559.0, a_lat=74.0, n_lat=2.0, a_med=74.0, n_med=4.0, b=34.5,
          cap_y=571.0, cap_k=0.03, soft=1.5, logo_floor=590.6, logo_x=(684.0, 773.0),
          col=(202.0, 198.0, 207.0), grain=0.8, x_min=644.0)


SHADE_PTS = [(644.0, 563.0), (648.0, 568.5), (654.0, 575.0), (660.0, 580.5), (667.0, 585.5), (675.0, 589.8), (684.0, 593.2), (694.0, 596.0), (705.0, 597.6), (716.0, 598.2), (728.0, 598.0), (740.0, 597.2), (752.0, 595.6), (762.0, 593.6), (769.0, 591.8), (774.0, 590.8), (779.0, 588.9), (784.0, 586.4), (789.0, 583.3), (794.0, 579.8), (797.0, 577.5), (800.0, 575.2)]


def shade_T(x):
    """Top edge of the shirt's form shadow (left half, image px; mirrored for the right): the
    terminator under the lit dome of the breast (rising round the lateral side to meet v14's
    side wedge in a crescent, ~10 px above the hem under the apex) and a low, wide bridge
    between the breasts (top 580 at the centre). Everything below it, down to the hem, takes
    the lighter shirt shadow step. y >= 590.6 over x 684-773, the mirror of the logo box
    (x 828-915, y <= 589), so the logo is never touched."""
    from scipy.interpolate import PchipInterpolator
    x = np.asarray(x, float)
    xm = np.where(x > 800, 1600 - x, x)
    pts = np.array(P.get('shade_pts') or SHADE_PTS)
    f = PchipInterpolator(pts[:, 0], pts[:, 1], extrapolate=True)
    T = f(np.clip(xm, pts[0, 0], 800.0))
    T = np.where(xm < pts[0, 0], 9999.0, T)
    return T


def shirt_shade(shirt, x0, y0, w, h, free, shp, dbg=None, ylim=None):
    """Darken-composite the form shadow onto the shirt layer (left half). 4x AA on the
    top edge; v14's own darker shirt tones (the side wedge, its creases, sleeve) stay."""
    s = 4
    xs = x0 + (np.arange(w * s) + 0.5) / s
    ys = y0 + (np.arange(h * s) + 0.5) / s
    T = shade_T(xs)
    cov = (ys[:, None] > T[None, :]) & (xs[None, :] >= SH['x_min'])
    if ylim is not None:                      # per column: shade only above this row (the band top)
        cov &= ys[:, None] < np.repeat(np.asarray(ylim, float), s)[None, :]
    cov = down(cov.astype(float), s)
    cov *= free
    col = np.array(P.get('sh_col') or SH['col'])[None, None, :] + SH['grain'] * shp[(np.arange(h)[:, None] + y0 - 500) % shp.shape[0],
                                                               (np.arange(w)[None, :] + x0) % shp.shape[1]]
    tgt = np.minimum(shirt, col)
    out = shirt * (1 - cov[..., None]) + tgt * cov[..., None]
    if dbg is not None:
        dbg['form'] = cov
    return out, cov


def paint_clothed_half(clo14, bare_out, changed_b, mask, C, profs, shp, logo_free, dbg):
    by, bx = slice(Y0, Y1), slice(X0, X1)
    Cv = clo14[by, bx].copy()
    M = mask[by, bx]
    h, w = M.shape
    YY1, XX1 = np.mgrid[Y0:Y1, X0:X1].astype(float)
    XX1c, YY1c = XX1 + 0.5, YY1 + 0.5
    xs_px = np.arange(X0, X1)
    xj0, xj1 = P['xjoin']
    T_new = C.hem_top(xs_px + 0.5)
    xs_cl = np.maximum(np.where(xs_px > 800, 1600 - xs_px, xs_px) + 0.5, 648.0)
    T_14 = np.interp(xs_cl, C.xv, C.v14['top'])      # round 2: clamped (x < 648 read garbage -> sleeve leak)
    B_14 = np.interp(xs_cl, C.xv, C.v14['bot'])
    # 8. shirt fill for the rows the band vacates (A): clean-shirt median + v14 shirt grain
    shirt = Cv.copy()
    bases = {}
    for j, x in enumerate(xs_px):
        r1 = int(np.floor(T_14[j] - 3.0))
        r0 = max(r1 - 5, 588)                      # never sample logo rows (bbox y <= 587)
        bases[x] = np.median(clo14[r0:r1 + 1, x], 0)
    for j, x in enumerate(xs_px):
        if x < xj0 - 2:
            continue
        r1 = int(np.floor(T_14[j] - 3.0))
        # base: median over +-4 columns (one column's median alone leaves vertical streaks)
        if x < 690:
            base = clo14[r1, x]                    # round 2: per column at the side seam
        else:
            base = np.median(np.array([bases[xx] for xx in range(x - 4, x + 5) if xx in bases]), 0)
        g_lo = r1
        g_hi = int(np.ceil(T_new[j] + 3.0))
        for y in range(g_lo, g_hi + 1):
            if Y0 <= y < Y1:
                shirt[y - Y0, j] = base + shp[(y - 500) % shp.shape[0], (x - X0) % shp.shape[1]]
    # 9. shirt form
    shirt, form_cov = shirt_form(shirt, C, X0, Y0, w, h, logo_free[by, bx], dbg)
    if P['shade']:
        fr = (logo_free[by, bx] & M).astype(float)
        shirt, sh_cov = shirt_shade(shirt, X0, Y0, w, h, fr, shp, dbg, ylim=T_new + 1.0)
        form_cov = np.maximum(form_cov, sh_cov)
        # v14's own shirt, shaded the same way above its band (used in the side-seam crossfade)
        Cv_sh, cv_cov = shirt_shade(Cv, X0, Y0, w, h, fr, shp, None, ylim=T_14 - 0.5)
    else:
        Cv_sh = Cv
    # 10. band (C's renderer, calibrated)
    yb0 = int(np.floor(min(T_new.min(), T_14.min()))) - 4
    yb1 = int(np.ceil(C.hem_bot(800.0))) + 4
    xr = np.arange(xj0 - 2, X1)
    full_sh = np.zeros_like(clo14)
    full_sk = np.zeros_like(clo14)
    full_sh[by, bx] = shirt
    full_sk[by, bx] = bare_out
    hl0, hl1 = P['hl_seam']
    # bright line under the shirt shadow: blended toward the shadow tone by hl_shade (0 = v14's white line)
    hi_fn = None
    if P.get('hl_shade', 0) > 0 and P['shade']:
        shc = np.array(P.get('sh_col') or SH['col'])
        def hi_fn(x):
            a = P['hl_shade'] * float(np.clip(sh_cov[:, x - X0].max(), 0, 1))
            hi = np.array(BAND.HI) * (1 - a) + np.minimum(shc + 14.0, BAND.HI) * a
            return hi
    rb = BAND.render_columns(xr, lambda x: float(C.hem_top(x)), lambda x: float(C.hem_bot(x)),
                             full_sh, full_sk, lambda x: profs[x], yb0, yb1,
                             hlw_fn=lambda x: BAND.CAL['hl_w'] * float(sst(hl0, hl1, x + 0.5)),
                             hi_fn=hi_fn, slope_comp=False)   # v14 keeps vertical ink weight on the slant
    newclo = np.where((YY1c < T_new[None, :] - 3)[..., None], shirt, bare_out)
    newclo[yb0 - Y0:yb1 - Y0, xr[0] - X0:xr[-1] + 1 - X0] = rb
    # where the band moved down a lot, rows above the render window are shirt (already)
    # 11. join with v14 at the side seam
    wj = np.clip((xs_px + 0.5 - xj0) / (xj1 - xj0), 0, 1)[None, :, None]
    zone = (YY1c >= (np.minimum(T_14, T_new)[None, :] - 8)) & M
    clo_new = np.where(zone[..., None], wj * newclo + (1 - wj) * Cv_sh, Cv)
    # shirt form shapes above the zone (blade tips) apply fully where x >= xj1
    fz = (form_cov > 0) & M & ~zone & (XX1c >= xj1)
    clo_new = np.where(fz[..., None], shirt, clo_new)
    fz2 = (form_cov > 0) & M & ~zone & (XX1c < xj1)
    clo_new = np.where(fz2[..., None], shirt, clo_new)
    below14 = YY1c > (B_14[None, :] + 1.0)
    leftzone = (XX1c < xj1) & below14 & changed_b
    clo_new = np.where(leftzone[..., None], bare_out, clo_new)
    # round 2: below the band, take the bare paint only where the bare changed (and 2 px
    # around it); elsewhere keep v14's clothed pixels (v14's own <= 1-level clothed/bare
    # differences there are not 'fixed' block-wise any more)
    B_new = C.hem_bot(xs_px + 0.5)
    below_band = YY1c > (np.maximum(B_new, B_14)[None, :] + 2.0)
    keep14 = below_band & ~ndi.binary_dilation(changed_b, iterations=2)
    clo_new = np.where(keep14[..., None], Cv, clo_new)
    changed_c = (np.abs(clo_new - Cv).max(-1) > 0.5) & M & logo_free[by, bx]
    clo_out = np.where(changed_c[..., None], clo_new, Cv)
    clo_out = np.clip(np.round(clo_out), 0, 255)
    return clo_out, changed_c


# =================================================================== main
MIRROR_INFO = {}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--tag', default='')
    ap.add_argument('--params', default='')
    args = ap.parse_args()
    if args.params:
        P.update(json.load(open(args.params)))
    BAND.load_cal(os.path.join(WORK, 'band_calib.json'))
    if P.get('hl_w') is not None:
        BAND.CAL['hl_w'] = P['hl_w']          # bright line width (calibrated 1.4)
    bare14 = load(os.path.join(ROOT, 'fix14', 'front', 'bare_v14.png'))
    clo14 = load(os.path.join(ROOT, 'fix14', 'front', 'clothed_v14.png'))
    mask = np.asarray(Image.open(os.path.join(CHEST, 'measure', 'allowed_mask.png')).convert('L')) > 127
    prox = dict(np.load(os.path.join(WORK, 'proxy.npz')))
    assert tuple(prox['grid'][:4]) == (X0, X1, Y0, Y1) and prox['grid'][4] == SS
    C = Curves()
    ramps = build_ramps(bare14)
    grain = grain_field(bare14, Y1 - Y0, X1 - X0)
    shp = shirt_grain(clo14)
    # logo: red letters and their AA inside the v14 bbox, dilated 2 px: never changed
    lx0, ly0, lx1, ly1 = LOGO_BOX
    logo = np.zeros(mask.shape, bool)
    sub = clo14[ly0 - 3:ly1 + 4, lx0 - 3:lx1 + 4]
    logo[ly0 - 3:ly1 + 4, lx0 - 3:lx1 + 4] = (sub[..., 0] - sub[..., 1] > 25) | (luma(sub) < 225)
    logo = ndi.binary_dilation(logo, iterations=2)
    logo_free = ~logo
    dbg = {}
    out = {}
    for half in ('L', 'R'):
        if half == 'L':
            b14, c14, m, lf = bare14, clo14, mask, logo_free
        else:
            b14, c14 = mirror_img(bare14), mirror_img(clo14)
            m = mirror_img(mask[..., None].astype(float))[..., 0] > 0.5
            lf = mirror_img(logo_free[..., None].astype(float))[..., 0] > 0.5
        xp = np.arange(X0 + 55, X1 + 10)
        profs = BAND.interior_profiles(c14, np.interp(xp + 0.5, C.xv, C.v14['top'], right=C.v14['top'][-1]),
                                       np.interp(xp + 0.5, C.xv, C.v14['bot'], right=C.v14['bot'][-1]), xp,
                                       seam=P['prof_seam'])
        bo, mb = paint_bare_half(b14, m, prox, C, ramps, grain, dbg if half == 'L' else None)
        co, mc = paint_clothed_half(c14, bo, mb, m, C, profs, shp, lf, dbg if half == 'L' else None)
        out[half] = (bo, co, mb, mc)
    bare = bare14.copy()
    clo = clo14.copy()
    ys = slice(Y0, Y1)
    bL, cL, mbL, mcL = out['L']
    bare[ys, X0:X1] = np.where(mbL[..., None], bL, bare[ys, X0:X1])
    clo[ys, X0:X1] = np.where(mcL[..., None], cL, clo[ys, X0:X1])
    bR, cR, mbR, mcR = out['R']
    for j in range(X1 - X0):
        xr = 1600 - (X0 + j)
        if xr <= 800:
            continue
        sel = mbR[:, j]
        bare[Y0:Y1, xr][sel] = bR[:, j][sel]
        sel = mcR[:, j]
        clo[Y0:Y1, xr][sel] = cR[:, j][sel]
    bare = np.where(mask[..., None], bare, bare14)
    clo = np.where((mask & logo_free)[..., None], clo, clo14)
    # exact mirror of the bare chest: the right half copies the left half (i <-> 1600 - i)
    # wherever v14's own bare chest is symmetric. v14 has 83 asymmetric px here (the arm
    # line at x 640-659 / 941-960, y 550-559, and a few fold-line px); those and a 2 px ring
    # keep their own half's paint. Clothed pixels that equal the bare paint (below the band)
    # follow the bare pixels so clothed = bare there still holds.
    xs_l = np.arange(X0, 800)
    xs_r = 1600 - xs_l
    asym = np.abs(bare14[Y0:Y1, xs_l] - bare14[Y0:Y1, xs_r]).max(-1) > 0
    keep = ndi.binary_dilation(asym, iterations=2)
    chg = (np.abs(bare[Y0:Y1, xs_l] - bare14[Y0:Y1, xs_l]).max(-1) > 0) | \
          (np.abs(bare[Y0:Y1, xs_r] - bare14[Y0:Y1, xs_r]).max(-1) > 0)
    sync = chg & ~keep & mask[Y0:Y1, xs_r] & mask[Y0:Y1, xs_l]
    old_r = bare[Y0:Y1, xs_r].copy()
    new_r = np.where(sync[..., None], bare[Y0:Y1, xs_l], old_r)
    follow = sync & (np.abs(clo[Y0:Y1, xs_r] - old_r).max(-1) == 0) & logo_free[Y0:Y1, xs_r]
    bare[Y0:Y1, xs_r] = new_r
    clo[Y0:Y1, xs_r] = np.where(follow[..., None], new_r, clo[Y0:Y1, xs_r])
    MIRROR_INFO.update(synced=int((np.abs(new_r - old_r).max(-1) > 0).sum()), kept_asym=int((chg & keep).sum()))
    sfx = ('_' + args.tag) if args.tag else ''
    Image.fromarray(bare.astype(np.uint8)).save(os.path.join(BDIR, 'bare_v16chest%s.png' % sfx))
    Image.fromarray(clo.astype(np.uint8)).save(os.path.join(BDIR, 'clothed_v16chest%s.png' % sfx))
    chb = np.abs(bare - bare14).max(-1) > 0
    chc = np.abs(clo - clo14).max(-1) > 0
    Image.fromarray((chb * 255).astype(np.uint8)).save(os.path.join(BDIR, 'mask_bare%s.png' % sfx))
    Image.fromarray((chc * 255).astype(np.uint8)).save(os.path.join(BDIR, 'mask_clothed%s.png' % sfx))
    Image.fromarray(((chb | chc) * 255).astype(np.uint8)).save(os.path.join(BDIR, 'mask%s.png' % sfx))
    info = dict(params=P, band=BAND.CAL, changed_bare=int(chb.sum()), changed_clothed=int(chc.sum()),
                changed_union=int((chb | chc).sum()), logo_changed=int((chc & logo).sum()),
                mirror=MIRROR_INFO)
    json.dump(info, open(os.path.join(WORK, 'paint_info%s.json' % sfx), 'w'), indent=1)
    if dbg:
        g = (np.clip(dbg['lab'], 0, 1) * 255).astype(np.uint8)
        Image.fromarray(g).resize((g.shape[1] * 3, g.shape[0] * 3), Image.NEAREST).save(os.path.join(WORK, 'debug_lab%s.png' % sfx))
        g = (np.clip(dbg['dY'] / 30 + 0.5, 0, 1) * 255).astype(np.uint8)
        Image.fromarray(g).resize((g.shape[1] * 3, g.shape[0] * 3), Image.NEAREST).save(os.path.join(WORK, 'debug_dY%s.png' % sfx))
        np.save(os.path.join(WORK, 'debug_dY%s.npy' % sfx), dbg['dY'])
    print('done', sfx, 'changed bare', info['changed_bare'], 'clothed', info['changed_clothed'], 'logo', info['logo_changed'])


if __name__ == '__main__':
    main()
