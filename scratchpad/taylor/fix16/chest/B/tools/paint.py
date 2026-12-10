#!/usr/bin/env python3
"""paint.py - paint the new front chest from the side-derived 3D proxy (artist B).

Inputs (read only): fix14/front/{bare,clothed}_v14.png, measure/allowed_mask.png,
measure/target.json, B/work/proxy.npz (python proxy.py), curves.py.
Outputs: B/bare_v16chest.png, B/clothed_v16chest.png, B/mask.png, B/work/debug_*.png

Per half (the right half runs the same code on the image mirrored about x = 800, so
each half keeps its own v14 pixels; v14's shirt texture is not symmetric):

 bare
  1. wall field: v14 pale skin with the old breast's shading removed (Laplace fill of the
     old mound and of the skin that turns pale under the lowered hem).
  2. pale zone (above the new tee-tan line): wall + proxy shading change, mapped through
     v14's own pale ramp (colour by luma), plus a soft proxy highlight on the upper slope.
  3. tan crescent (tan line .. fold): cel: mid tan where the proxy is lit, core shadow
     below the proxy terminator, a thin reflected-light band above the ink.
  4. cast shadow under the fold (cel), length from the proxy's steep-light shadow.
  5. ink: one tapered stroke (8x supersampled coverage), joined to v14's lateral line.
  6. v14's lateral ink above the join is kept; its anti-aliasing is re-mixed with the new
     skin. The areola and nipple are v14's, carried over by colour ratio (DECISIONS E).
 clothed
  7. v14 kept at the side seam (x < 688); from there the band follows the new hem: the
     shirt is extended down with v14's own shirt rows, the band is re-rendered (8x
     supersampled, v14 colours and ink widths), and everything below the band is the
     new bare skin (so clothed and bare agree wherever skin shows).
Usage: python paint.py [--tag name]
"""
import argparse
import json
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from scipy import sparse
from scipy.sparse.linalg import spsolve
from scipy.spatial import cKDTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from curves import Curves, INK_JOIN_Y, ROOT, CHEST, BDIR  # noqa: E402

WORK = os.path.join(BDIR, 'work')
X0, X1, Y0, Y1 = 600, 801, 490, 700           # working box (left half), same as the proxy
SS = 4                                        # proxy / fill supersampling
SSI = 8                                       # ink and band supersampling
INK = np.array([20.0, 11.0, 14.0])            # v14 ink core #140B0E

P = dict(
    k_dark=18.0,      # luma per unit of negative proxy shading change (pale zone)
    k_lite=20.0,      # luma per unit of positive change
    k_hl=10.0,         # soft highlight on the upper slope (luma)
    hl_sigma=0.25,    # highlight normal spread
    hl_el=46.0,       # highlight normal elevation (deg)
    t_cel=0.30,      # proxy Lambert threshold: lit mid tan above, core shadow below
    tan_mid_luma=160.0,
    tan_core_luma=143.0,
    tan_deep_luma=135.0,
    mid_min=4.0,      # px of mid tan always kept under the tan line
    deep_w=2.5,       # px of deeper core above the ink edge
    cast_luma=136.0,
    cast_scale=2.6,   # cast-shadow length = proxy steep-light shadow x this
    cast_max=9.0,
    core_mode='parallel',
    cw_max=12.0,      # core crescent thickness under the apex (px from the ink edge)
    cw_min=3.0,
    cw_lat=(656.0, 680.0),
    cw_med=(724.0, 770.0),
    refl_w=2.2,       # reflected-light band width above the ink edge (px)
    ls_blur=6.0,      # px
    k_rim=30.0,       # luma per unit of extra sideways facing (flanks of the mound)
    k_dome=7.0,       # lift where the mound projects (the side's lit dome)
    k_low=12.0,       # extra darkening growing toward the fold (lower pole)
    k_cav=1.5,        # luma per px of cavity depth
    cav_sigma=8.0,
    ink_scale=0.85,   # target core widths x this (v14 lines are 2-3 px)
    ink_max=2.9,
)


def luma(a):
    return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114


def load(p):
    return np.asarray(Image.open(p).convert('RGB')).astype(np.float64)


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
    """Median v14 colour per luma bin (1 level) over the selected pixels; gaps and ends
    filled by linear fits so the ramp keeps v14's hue / saturation trend."""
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
        # robust linear trend through the populated bins for extrapolation
        p = np.polyfit(bins[ok], out[ok, ch], 2)
        fill = np.polyval(p, bins)
        out[~ok, ch] = fill[~ok]
    # light smoothing along luma
    out = ndi.uniform_filter1d(out, 5, axis=0, mode='nearest')
    return bins.astype(float), out


def ramp_eval(bins, tab, Y):
    Y = np.clip(Y, bins[0], bins[-1])
    return np.stack([np.interp(Y, bins, tab[:, c]) for c in range(3)], -1)


# --------------------------------------------------------------- Laplace fill
def laplace_fill(img, unknown, known):
    """Harmonic fill of img over `unknown` (bool), Dirichlet from `known` neighbours,
    Neumann elsewhere. Returns a filled copy."""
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
    sol = spsolve(A.tocsc(), rhs)
    out[ys, xs] = sol
    return out


# --------------------------------------------------------------- strokes
def stroke_coverage(path, x0, y0, w, h, s):
    """Coverage (0..1) at 1x of a variable-width round-capped stroke given as dense
    (x, y, width) samples, rendered at s x s supersampling."""
    gx = x0 + (np.arange(w * s) + 0.5) / s
    gy = y0 + (np.arange(h * s) + 0.5) / s
    # dense path (<= 0.05 px spacing)
    pts = [path[0]]
    for a, b in zip(path[:-1], path[1:]):
        d = np.hypot(b[0] - a[0], b[1] - a[1])
        k = max(1, int(np.ceil(d / 0.05)))
        t = (np.arange(1, k + 1) / k)[:, None]
        pts.append(a[None, :] * (1 - t) + b[None, :] * t)
    dense = np.vstack([np.atleast_2d(p) for p in pts])
    tree = cKDTree(dense[:, :2])
    XX, YY = np.meshgrid(gx, gy)
    q = np.stack([XX.ravel(), YY.ravel()], 1)
    # only query samples near the path bbox
    bx0, by0 = dense[:, 0].min() - 4, dense[:, 1].min() - 4
    bx1, by1 = dense[:, 0].max() + 4, dense[:, 1].max() + 4
    near = (q[:, 0] > bx0) & (q[:, 0] < bx1) & (q[:, 1] > by0) & (q[:, 1] < by1)
    cov = np.zeros(len(q))
    dist, ii = tree.query(q[near], distance_upper_bound=4.0)
    okk = np.isfinite(dist)
    sub = np.zeros(near.sum())
    ii2 = np.clip(ii, 0, len(dense) - 1)
    sub[okk] = (dist[okk] <= dense[ii2[okk], 2] / 2.0).astype(float)
    cov[near] = sub
    return down(cov.reshape(h * s, w * s), s)


def signed_side(path, XX, YY):
    """Distance from points to the path centre line and the side (+1 = inside the
    breast, i.e. above/inside the lower contour, -1 = outside)."""
    tree = cKDTree(path[:, :2])
    q = np.stack([XX.ravel(), YY.ravel()], 1)
    d, i = tree.query(q)
    i = np.clip(i, 1, len(path) - 2)
    t = path[i + 1, :2] - path[i - 1, :2]
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    v = q - path[i, :2]
    cross = t[:, 0] * v[:, 1] - t[:, 1] * v[:, 0]
    # path runs lateral -> down -> medial (counter-clockwise on screen with y down):
    # the inside of the breast is on the left of the direction of travel => cross < 0
    side = np.where(cross < 0, 1.0, -1.0)
    return d.reshape(XX.shape), side.reshape(XX.shape), path[i, 2].reshape(XX.shape)


# =================================================================== main
def paint_half(bare14, clo14, mask, prox, C, ramps, dbg, tag):
    """bare14/clo14: full images already oriented so the half being painted is the
    LEFT half. Returns new bare and clothed crops for the box and the change masks."""
    bx = slice(X0, X1)
    by = slice(Y0, Y1)
    Bv = bare14[by, bx].copy()
    Cv = clo14[by, bx].copy()
    M = mask[by, bx]
    h, w = M.shape
    YY1, XX1 = np.mgrid[Y0:Y1, X0:X1].astype(float)
    XX1c, YY1c = XX1 + 0.5, YY1 + 0.5          # pixel centres
    Yb = luma(Bv)
    pb, pt = ramps['pale'], ramps['tan']

    # ---------------- geometry at 1x
    xs_c = np.arange(X0, X1) + 0.5
    tan_new = C.tan(xs_c)[None, :].repeat(h, 0)
    tan_v14 = np.interp(xs_c, C.xv, C.v14['tan'])[None, :].repeat(h, 0)
    path = C.ink_path()
    path[:, 2] = np.minimum(path[:, 2] * P['ink_scale'], P['ink_max'])
    dist1, side1, wid1 = signed_side(path, XX1c, YY1c)
    # inside of the new lower contour (breast interior), up to the footprint top
    Bp = down(prox['B'], SS)
    r1 = down(prox['r'], SS)
    inside_contour = (side1 > 0) | (dist1 <= wid1 / 2)
    # region under consideration: x from the lateral ink to the centre
    below_path_y = np.interp(XX1c[0], path[path[:, 1] > 615][:, 0], path[path[:, 1] > 615][:, 1])
    fold_y = np.where((XX1c[0] >= path[:, 0].min()) & (XX1c[0] <= path[:, 0].max()), below_path_y, np.nan)

    # ---------------- old v14 structures
    dark = Yb < 120
    # v14 lateral ink kept above the join (and the torso contour, never touched)
    keep_ink = dark & (YY1c < INK_JOIN_Y) & (XX1c < 663)
    keep_ink = ndi.binary_dilation(keep_ink, iterations=1) & (YY1c < INK_JOIN_Y + 1) & (Yb < 185)
    # v14 pale skin (not tan, not ink, not areola)
    rg = Bv[..., 0] - Bv[..., 1]
    pale14 = (rg < 46) & (Yb > 150)
    # the AA row of v14's old tee-tan line is not clean pale (it left faint dots)
    tan14 = (rg >= 46) & (Yb > 110)
    pale14 &= ~ndi.binary_dilation(tan14, structure=np.ones((3, 1), bool))
    areola_c = np.array([709.0, 579.0])
    rA = np.hypot(XX1c - areola_c[0], YY1c - areola_c[1])
    # old mound: from x 652 to 794, y 518 to (old lower contour + 3) -> includes the old
    # ink, the medial dark valley, the soft top and the areola
    old_bot = np.interp(XX1c[0], [652, 656, 660, 668, 680, 700, 720, 740, 760, 772, 790, 796],
                        [600, 600, 618, 631, 641, 647, 648, 642, 635, 629, 625, 625]) + 3
    OF = (XX1c >= 652) & (XX1c <= 795) & (YY1c >= 518) & (YY1c <= old_bot[None, :]) & M
    OF &= ~keep_ink
    # pixels with any part above the tee-tan line (the boundary row is split at SS below)
    newpale = (YY1 < tan_new) & M
    newpale_full = (YY1 + 1 <= tan_new) & M
    U = (OF | (newpale & ~pale14)) & newpale & ~keep_ink
    known = pale14 & ~U & ~keep_ink
    # wall = v14 tone predicted from the proxy wall shading (lighter where the chest
    # faces the light, darker at the sides) + v14's own residual, filled harmonically
    LW1 = down(prox['LW'], SS)
    fitsel = known & (XX1c > 641) & (YY1c > 505) & (YY1c < 640) & ~ndi.binary_dilation(Yb < 150, iterations=2)
    A_ = np.stack([np.ones(fitsel.sum()), LW1[fitsel], LW1[fitsel] ** 2], 1)
    cf, *_ = np.linalg.lstsq(A_, Yb[fitsel], rcond=None)
    Ypred = cf[0] + cf[1] * LW1 + cf[2] * LW1 ** 2
    # RGB residual against v14's own ramp at the predicted luma, filled harmonically:
    # exact v14 colour at the fill boundary, the proxy's wall gradient inside
    Rp = ramp_eval(*pb, Ypred)
    res = Bv - Rp
    resf = laplace_fill(res, U, known)
    Wf = Rp + resf
    Wf = np.where(U[..., None], Wf, Bv)

    # ---------------- pale zone shading (SS grid)
    LS, LW, nS = prox['LS'], prox['LW'], prox['nS']
    dL = LS - LW
    el = np.deg2rad(P['hl_el'])
    nh = np.array([0.0, -np.sin(el), np.cos(el)])
    Bn = prox['B'] / max(prox['B'].max(), 1e-6)
    hl = np.exp(-np.sum((nS - nh) ** 2, -1) / (2 * P['hl_sigma'] ** 2))
    hl *= np.clip((Bn - 0.12) / 0.45, 0, 1) ** 1.5
    gy_ = (Y0 + (np.arange(prox['B'].shape[0]) + 0.5) / SS)[:, None]
    gx_ = (X0 + (np.arange(prox['B'].shape[1]) + 0.5) / SS)[None, :]
    cyu = np.clip(579.0 - gy_, 0, None) / np.maximum(np.hypot(gx_ - 709.0, gy_ - 579.0), 1e-6)
    sm_ = np.clip(Bn / 0.45, 0, 1)
    gtop = 1.0 - cyu ** 2 * (1.0 - sm_ * sm_ * (3 - 2 * sm_))     # fades the change out at the soft top
    # soften the proxy's vertical turn at the apex (the side profile is near-conical
    # below the nipple) and add two proxy-derived form terms: facing ratio (rim) and
    # cavity (crease along the fold and the valley between the breasts)
    dLs = ndi.gaussian_filter(dL, P['ls_blur'] * SS)
    nxS = ndi.gaussian_filter(np.abs(nS[..., 0]), 1.0 * SS)
    nxW = prox_nxW(prox)
    rr_ = prox['r'].astype(np.float64)
    gyy = (Y0 + (np.arange(rr_.shape[0]) + 0.5) / SS)[:, None]
    gxx = (X0 + (np.arange(rr_.shape[1]) + 0.5) / SS)[None, :]
    cyd = np.clip(gyy - 579.0, 0, None) / np.maximum(np.hypot(gxx - 709.0, gyy - 579.0), 1e-6)
    lowgrad = np.where(rr_ < 1, np.clip(rr_, 0, 1) ** 2 * cyd ** 2, 0.0)
    Sx = prox['S'].astype(np.float64)
    cav = np.clip(ndi.gaussian_filter(Sx, P['cav_sigma'] * SS, mode='reflect') - Sx, 0, None)
    dY = (np.where(dLs < 0, P['k_dark'] * dLs, P['k_lite'] * dLs)) * gtop \
        - P['k_rim'] * np.clip(nxS - nxW, 0, None) * gtop - P['k_low'] * lowgrad \
        + P['k_hl'] * hl - P['k_cav'] * cav + P['k_dome'] * np.clip(Bn, 0, 1) ** 1.2 * gtop
    dY = down(dY, SS)                       # 1x (smooth field: averaging is exact enough)
    Yw = luma(Wf)
    pale_new = Wf + ramp_eval(*pb, Yw + dY) - ramp_eval(*pb, Yw)

    # ---------------- areola: v14 areola over the new skin by colour ratio
    disc = rA <= 12.5
    ring = (rA > 12.5) & (rA <= 15.0)
    old_skin = laplace_fill(Bv, disc, ring)
    ratio = Bv / np.maximum(old_skin, 1)
    pale_new = np.where(disc[..., None], np.clip(ratio * pale_new, 0, 255), pale_new)

    # ---------------- tan crescent and cast shadow (cel, SS grid -> AA)
    gx = X0 + (np.arange(w * SS) + 0.5) / SS
    gy = Y0 + (np.arange(h * SS) + 0.5) / SS
    XXs, YYs = np.meshgrid(gx, gy)
    tan_s = C.tan(XXs)
    dS, sideS, widS = signed_side(path, XXs, YYs)
    insideS = sideS > 0
    LSs = prox['LS']
    c_mid = ramp_eval(*pt, np.array([P['tan_mid_luma']]))[0]
    c_core = ramp_eval(*pt, np.array([P['tan_core_luma']]))[0]
    c_refl = ramp_eval(*pt, np.array([P['tan_deep_luma']]))[0]
    c_cast = ramp_eval(*pt, np.array([P['cast_luma']]))[0]
    # crescent = inside the contour, below the tan line, within the breast span
    in_span = (XXs >= path[:, 0].min() - 1) & (XXs <= path[:, 0].max() + 6)
    cres = insideS & (YYs >= tan_s) & in_span & (YYs > 600)
    lab = np.zeros(XXs.shape, np.int8)       # 0 keep/other, 1 mid, 2 core, 3 deep core, 4 cast
    # cel layout from the proxy: a lit mid-tan band right under the tan line (wider where
    # the proxy lower pole still faces the light, i.e. medially), core shadow below it,
    # a deeper core along the fold (the side view darkens toward the fold, #BD7459)
    LSb = ndi.gaussian_filter(LSs, 1.5 * SS)
    if P.get('core_mode', 'parallel') == 'parallel':
        # core = a crescent of thickness cw(x) parallel to the lower-contour ink (thickest
        # under the apex, thinning toward both ends), so its upper edge follows the round
        # lower pole; mid tan above it up to the tan line (>= mid_min px kept)
        def sst(a, b, v):
            t = np.clip((v - a) / (b - a), 0, 1)
            return t * t * (3 - 2 * t)
        cw = P['cw_min'] + (P['cw_max'] - P['cw_min']) * sst(*P['cw_lat'], XXs) * (1 - sst(*P['cw_med'], XXs))
        mid = cres & ((YYs - tan_s < P['mid_min']) | (dS - widS / 2 >= cw))
    else:
        mid = cres & ((YYs - tan_s < P['mid_min']) | (LSb >= P['t_cel']))
    core = cres & ~mid
    deep = core & (dS - widS / 2 < P['deep_w'])
    lab[mid] = 1
    lab[core] = 2
    lab[deep] = 3
    # cast shadow below the fold: length from the proxy steep-light shadow per column
    sh = prox['shadow']
    shl = sh.sum(0) / SS * P['cast_scale']                # length per SS column (px)
    shl = np.minimum(ndi.uniform_filter1d(shl, 9 * SS), P['cast_max'])
    bot = path[path[:, 1] > 612]
    fy = np.interp(gx, bot[:, 0], bot[:, 1], left=np.nan, right=np.nan)[None, :]
    below = (~insideS) & in_span & (YYs >= tan_s) & np.isfinite(fy)
    cast = below & (YYs < fy + shl[None, :] + 0.5 * widS) & (dS > 0)
    lab[cast] = 4
    cols = np.zeros(XXs.shape + (3,))
    cols[lab == 1] = c_mid
    cols[lab == 2] = c_core
    cols[lab == 3] = c_refl
    cols[lab == 4] = c_cast

    # ---------------- assemble the bare crop at SS, then downsample
    # pale repaint where it changes (U and the new footprint above the tan line)
    pale_zone1 = newpale & ((Bp > 0.02) | U) & ~keep_ink
    under1 = Bv.copy()
    # pixels that were the old crescent / old ink but are now below the new fold and
    # outside the cast shadow: rib tan from v14 below them (fill)
    oldstuff = (OF | (dark & (XX1c > 652) & (YY1c > 588))) & M & ~keep_ink & ~newpale_full
    oldstuff &= (YY1c > 600)
    belowfold1 = (~inside_contour) & oldstuff
    if belowfold1.any():
        ribknown = M & ~oldstuff & ~newpale & (rg >= 46) & (Yb > 110) & (YY1c > 600)
        under1 = laplace_fill(under1, belowfold1, ribknown)
    # pale above the tan line, the (filled) v14 tan below it: split at SS so the tee-tan
    # line is anti-aliased everywhere, not only inside the crescent
    paleS = up(pale_zone1, SS) & (YYs < tan_s)
    baseS = np.where(paleS[..., None], up(pale_new, SS), up(under1, SS))
    newmask1 = pale_zone1 | belowfold1
    lab_any = lab > 0
    baseS = np.where(lab_any[..., None], cols, baseS)
    bare_crop = down(baseS, SS)
    # pixels touched by the cel layers
    touched = down(lab_any.astype(float), SS) > 0
    # tan pixels inside the contour above the crescent? (none: the tan line is the top)

    # ---------------- ink
    cov = stroke_coverage(path, X0, Y0, w, h, SSI)
    bare_crop = bare_crop * (1 - cov[..., None]) + INK * cov[..., None]
    touched |= cov > 0

    # ---------------- re-mix v14's kept lateral ink AA with the new skin
    # v14 AA pixel = a*ink + (1-a)*old_skin; old skin = v14 skin right of the line
    ka = keep_ink & (Yb > 13)
    if ka.any():
        ys, xs = np.nonzero(ka)
        for y, x in zip(ys, xs):
            # nearest repainted pixel to the right in the same row within 4 px
            for dx in range(1, 5):
                if x + dx < w and pale_zone1[y, x + dx]:
                    old = Wf[y, x + dx] if False else Bv[y, x + dx]
                    new = bare_crop[y, x + dx]
                    yo, yp = luma(old[None])[0], Yb[y, x]
                    a = np.clip((yo - yp) / max(yo - luma(INK[None])[0], 1), 0, 1)
                    bare_crop[y, x] = a * INK + (1 - a) * new
                    touched[y, x] = True
                    break

    changed_b = (newmask1 | touched) & M
    bare_out = np.where(changed_b[..., None], bare_crop, Bv)
    bare_out = np.clip(np.round(bare_out), 0, 255)

    # ================================================= clothed
    clo = Cv.copy()
    xs_px = np.arange(X0, X1)
    xjoin0, xjoin1 = 678, 683
    T_new = C.hem_top(xs_px + 0.5)
    B_new = C.hem_bot(xs_px + 0.5)
    T_14 = np.interp(xs_px + 0.5, C.xv, C.v14['top'])
    Yc = luma(Cv)
    # 7a shirt extension: rows between the v14 top edge and the new top edge use v14
    # shirt rows from just above the v14 band (column-wise tiling of a clean 5-row strip)
    shirt = clo.copy()
    for j, x in enumerate(xs_px):
        if x < xjoin0 - 2:
            continue
        t14 = T_14[j]
        src0 = int(np.floor(t14 - 1.5)) - Y0 - 5
        strip_rows = Cv[src0:src0 + 5, j]
        for yy in range(int(np.floor(t14 - 2)) - Y0, int(np.ceil(T_new[j] + 2)) - Y0):
            if 0 <= yy < h:
                shirt[yy, j] = strip_rows[(yy - src0) % 5]
    # 7b band, rendered at SSI
    band_lut = ramps['band']
    gxs = X0 + (np.arange(w * SSI) + 0.5) / SSI
    gys = Y0 + (np.arange(h * SSI) + 0.5) / SSI
    XB, YB = np.meshgrid(gxs, gys)
    Tt = C.hem_top(XB[0])[None, :]
    Bt = C.hem_bot(XB[0])[None, :]
    # bare skin below the band (supersampled by nearest)
    skinS = up(bare_out, SSI)
    shirtS = up(shirt, SSI)
    d_top = YB - Tt                     # >= 0 inside the band
    d_bot = Bt - YB
    inband = (d_top >= 0) & (d_bot >= 0)
    hband = (Bt - Tt)
    u = np.clip(d_top / np.maximum(hband, 1e-6), 0, 1)
    colband = ramp_band(band_lut, u, d_top, d_bot)
    outS = np.where((YB < Tt)[..., None], shirtS, skinS)
    outS = np.where(inband[..., None], colband, outS)
    newclo = down(outS, SSI)
    # join with v14 at the side seam: crossfade over x 688..694 (geometry agrees there)
    wj = np.clip((xs_px + 0.5 - xjoin0) / (xjoin1 - xjoin0), 0, 1)[None, :, None]
    zone = (YY1c >= (T_14[None, :] - 6)) & M
    clo_new = np.where(zone[..., None], wj * newclo + (1 - wj) * Cv, Cv)
    # left of the join: below v14's band, skin = new bare wherever the bare changed
    B_14 = np.interp(xs_px + 0.5, C.xv, C.v14['bot'])
    below14 = YY1c > (B_14[None, :] + 1.0)
    leftzone = (XX1c < xjoin1) & below14 & changed_b
    clo_new = np.where(leftzone[..., None], bare_out, clo_new)
    changed_c = (np.abs(clo_new - Cv).max(-1) > 0.5) & M
    clo_out = np.where(changed_c[..., None], clo_new, Cv)
    clo_out = np.clip(np.round(clo_out), 0, 255)
    if dbg is not None:
        dbg['lab'] = down((lab == 1).astype(float) * 0.33 + (lab == 2) * 0.66 + (lab == 3) * 0.85 + (lab == 4) * 1.0, SS)
        dbg['U'] = U
        dbg['Wf'] = Wf
        dbg['dY'] = dY
    return bare_out, clo_out, changed_b, changed_c


def prox_nxW(prox):
    """|n_x| of the bare chest wall (proxy W): how much it faces sideways."""
    W = prox['W'].astype(np.float64)
    zy, zx = np.gradient(W, 1.0 / SS)
    return np.abs(zx) / np.sqrt(1 + zx ** 2 + zy ** 2)


def ramp_band(lut, u, d_top, d_bot):
    """Band colour: top ink (d_top < tw), bottom ink (d_bot < bw), red fill between with
    v14's gentle top-to-bottom gradient."""
    tw, bw = lut['top_ink_w'], lut['bot_ink_w']
    fill = np.stack([np.interp(u, lut['u'], lut['fill'][:, c]) for c in range(3)], -1)
    out = fill
    out = np.where((d_top < tw)[..., None], lut['top_ink'], out)
    out = np.where((d_bot < bw)[..., None], lut['bot_ink'], out)
    return out


def build_ramps(bare14, clo14):
    by, bx = slice(500, 700), slice(640, 961)
    b = bare14[by, bx]
    Y = luma(b)
    rg = b[..., 0] - b[..., 1]
    dark = ndi.binary_dilation(Y < 120, iterations=2)
    yy, xx = np.mgrid[500:700, 640:961]
    areola = (np.hypot(xx - 709, yy - 579) < 13) | (np.hypot(xx - 891, yy - 579) < 13)
    pale = (rg < 46) & (Y > 150) & ~dark & ~areola
    tan = (rg >= 46) & (Y > 110) & ~dark
    pale_r = build_ramp(b, pale, 170, 226)
    tan_r = build_ramp(b, tan, 120, 190)
    # band colours from clean v14 columns x 700..790 (left) aligned on the top edge
    c = clo14
    Yc = luma(c)
    fills = []
    for x in range(704, 792, 2):
        col = c[585:625, x]
        lc = Yc[585:625, x]
        red = np.nonzero((col[:, 0] - col[:, 1] > 100) & (col[:, 0] > 150) & (col[:, 1] < 90))[0]
        if len(red) < 6:
            continue
        runs = np.split(red, np.where(np.diff(red) > 1)[0] + 1)
        run = max(runs, key=len)
        r0, r1 = run[0], run[-1]
        seg = col[r0:r1 + 1]
        uu = (np.arange(len(seg)) + 0.5) / len(seg)
        fills.append(np.stack([np.interp(np.linspace(0, 1, 21), uu, seg[:, k]) for k in range(3)], 1))
    fill = np.median(np.stack(fills), 0)
    # the ends of the measured red run carry v14's ink anti-aliasing; keep the core only
    # (the inks are drawn separately, so their edges stay crisp)
    core = fill[3:18]
    fill = np.stack([np.interp(np.linspace(0, 1, 21), np.linspace(0, 1, len(core)), core[:, k]) for k in range(3)], 1)
    band = dict(u=np.linspace(0, 1, 21), fill=fill, top_ink=np.array([42.0, 6.0, 5.0]),
                bot_ink=np.array([28.0, 4.0, 3.0]), top_ink_w=1.45, bot_ink_w=2.25)
    # fill u is measured on the red run only; map the band's u (outer edges) to it by
    # leaving the ink widths out: done in ramp_band through d_top / d_bot, fill keeps u
    return dict(pale=pale_r, tan=tan_r, band=band)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--tag', default='')
    ap.add_argument('--params', default='')
    args = ap.parse_args()
    if args.params:
        P.update(json.load(open(args.params)))
    bare14 = load(os.path.join(ROOT, 'fix14', 'front', 'bare_v14.png'))
    clo14 = load(os.path.join(ROOT, 'fix14', 'front', 'clothed_v14.png'))
    mask = np.asarray(Image.open(os.path.join(CHEST, 'measure', 'allowed_mask.png')).convert('L')) > 127
    prox = dict(np.load(os.path.join(WORK, 'proxy.npz')))
    assert tuple(prox['grid'][:4]) == (X0, X1, Y0, Y1) and prox['grid'][4] == SS
    C = Curves()
    ramps = build_ramps(bare14, clo14)
    bare = bare14.copy()
    clo = clo14.copy()
    chb = np.zeros(mask.shape, bool)
    chc = np.zeros(mask.shape, bool)
    dbg = {}
    # left half
    bL, cL, mbL, mcL = paint_half(bare14, clo14, mask, prox, C, ramps, dbg, 'L')
    # right half: mirror, paint the left half of the mirror, mirror back
    bare14m, clo14m, maskm = mirror_img(bare14), mirror_img(clo14), mirror_img(mask[..., None].astype(float))[..., 0] > 0.5
    bR, cR, mbR, mcR = paint_half(bare14m, clo14m, maskm, prox, C, ramps, None, 'R')
    ys, xs = slice(Y0, Y1), slice(X0, X1)
    # place left (x < 800 from the left run, x = 800 from the left run)
    bare[ys, xs] = np.where(mbL[..., None], bL, bare[ys, xs])
    clo[ys, xs] = np.where(mcL[..., None], cL, clo[ys, xs])
    chb[ys, xs] |= mbL
    chc[ys, xs] |= mcL
    # right: column j of the crop is x = X0 + j in mirror space -> 1600 - (X0 + j)
    for j in range(X1 - X0):
        xm = X0 + j
        xr = 1600 - xm
        if xr <= 800:
            continue
        sel = mbR[:, j]
        bare[Y0:Y1, xr][sel] = bR[:, j][sel]
        chb[Y0:Y1, xr] |= sel
        sel = mcR[:, j]
        clo[Y0:Y1, xr][sel] = cR[:, j][sel]
        chc[Y0:Y1, xr] |= sel
    # guard: nothing outside the mask
    bare = np.where(mask[..., None], bare, bare14)
    clo = np.where(mask[..., None], clo, clo14)
    sfx = ('_' + args.tag) if args.tag else ''
    Image.fromarray(bare.astype(np.uint8)).save(os.path.join(BDIR, 'bare_v16chest%s.png' % sfx))
    Image.fromarray(clo.astype(np.uint8)).save(os.path.join(BDIR, 'clothed_v16chest%s.png' % sfx))
    ch = (np.abs(bare - bare14).max(-1) > 0) | (np.abs(clo - clo14).max(-1) > 0)
    Image.fromarray((ch * 255).astype(np.uint8)).save(os.path.join(BDIR, 'mask%s.png' % sfx))
    json.dump(dict(params=P, changed_bare=int((np.abs(bare - bare14).max(-1) > 0).sum()),
                   changed_clothed=int((np.abs(clo - clo14).max(-1) > 0).sum()), changed_union=int(ch.sum())),
              open(os.path.join(WORK, 'paint_info%s.json' % sfx), 'w'), indent=1)
    # debug
    if dbg is not None:
        g = (np.clip(dbg['lab'], 0, 1) * 255).astype(np.uint8)
        Image.fromarray(g).resize((g.shape[1] * 3, g.shape[0] * 3), Image.NEAREST).save(os.path.join(WORK, 'debug_lab.png'))
        g = (np.clip(dbg['dY'] / 30 + 0.5, 0, 1) * 255).astype(np.uint8)
        Image.fromarray(g).resize((g.shape[1] * 3, g.shape[0] * 3), Image.NEAREST).save(os.path.join(WORK, 'debug_dY.png'))
        Image.fromarray(np.clip(dbg['Wf'], 0, 255).astype(np.uint8)).resize((3 * (X1 - X0), 3 * (Y1 - Y0)), Image.NEAREST).save(
            os.path.join(WORK, 'debug_wall.png'))
    print('done', sfx, 'changed bare', int((np.abs(bare - bare14).max(-1) > 0).sum()),
          'clothed', int((np.abs(clo - clo14).max(-1) > 0).sum()))


if __name__ == '__main__':
    main()
