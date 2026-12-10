#!/usr/bin/env python3
"""Back-view definition strokes, fix round 2 (fix16/defs/back).

Writes ../bare_strokes.json, ../clothed_strokes.json and the helper rasters in masks/:
  clip_{bare,clothed}.png   clip for EVERY item: v14 skin grown up to 4 px into the anti-aliased ring of the
                            adjacent ink (warm or near-black pixels only, never denim, rim or background), MINUS
                            the hair: in the lower-back window (x 640-1020, y 780-926) every pixel with
                            G/R > 0.78 and B/G < 0.9 that is not rim-blue is excluded (the tools' skin mask
                            counts the hair's cream inner rim as skin; DECISIONS: never touch the hair).
  hair_cast.png             16-bit coverage of the hair's cast shadow on the lower back: the hair silhouette
                            shifted (-3, +16), feathered, limited to 25 px below the hair-tip contour, the lit
                            central lumbar plane left out, and faded out on the flanks (nothing below y 862
                            left of x 705 or below y 868 right of x 950).
  lowbutt_L.png, lowbutt_R.png
                            16-bit coverage maps of the lower-buttock shading per side, computed as TARGETS:
                            - inner contour: target = Bfree * (1 - D_in), where Bfree is the base with the
                              cleft-side shading and v14's left-cheek blob filled out (membrane fill, Neumann at
                              the ink, pale skin only) and D_in is ONE design shared by both cheeks (mirrored),
                              widened where needed so that it encloses the left blob; the drop is
                              max(0, 1 - target / base), so v14's own darker right cleft band is kept and the
                              left blob is absorbed with multiply only. Both cheeks get the same footprint.
                            - fold core shadow: a band ~26-28 px tall above each gluteal fold ink (semi-firm
                              upper edge on the inner half, soft outward), right side to about luma 127 on the
                              tan, left side a 0.87 multiply (its tan is already at shadow level), tapering to 0
                              at the outer ends; then a running minimum down each column (per tan/pale class)
                              so the composite never gets lighter toward the fold (cancels v14's reflected-light
                              rise just above the fold).
                            - combined with a smooth max.
  crotch_closure.png        coverage of the soft roundness inside the small crotch closure.
The SAME map files are used for bare and clothed (computed from the bare geometry), so the shading is identical on
every pixel of skin both images show; clothed clips them to its own skin.

All coordinates are v14 back pixels (1664x2496). For the v15 merge, re-run this script on the merged bases first
(python3 gen.py --bare MERGED_BARE.png --clothed MERGED_CLOTHED.png --suffix _v15), then render with defline.py.
"""
import argparse
import json
import os
import sys

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve

T = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
sys.path.insert(0, T + '/fix16/defs/tools')
import deflib as dl  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
MASKS = os.path.join(HERE, 'masks')
DBG = os.path.join(HERE, 'r2')
os.makedirs(MASKS, exist_ok=True)
os.makedirs(DBG, exist_ok=True)

LINE_INK = [118, 58, 40]       # v14 back family-B brown (tools/ink_refs_extra.json)
SHADE = np.array([204, 178, 162], float)   # defline default tan shade colour (style.json)
VWARM = [209, 173, 156]        # warmer multiply for the sacral V bands (core lands near v07's)
HAIR_WIN = (640, 780, 1020, 927)   # x0, y0, x1, y1 (end-exclusive): hair exclusion window


def ss(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


def tab(table, v, col=1):
    k = np.array([t[0] for t in table], float)
    c = np.array([t[col] for t in table], float)
    return np.interp(v, k, c)


def save16(path, a):
    Image.fromarray(np.clip(np.rint(a * 65535), 0, 65535).astype(np.uint16)).save(path)


# ----------------------------------------------------------------- geometry ----
def trace_geometry(L):
    """Ink centre lines from the base: cleft x(y), Y-split lines, fold y(x)."""
    g = {}
    cy, cx = [], []
    for y in range(1028, 1203):
        seg = L[y, 812:852]
        if seg.min() < 80:
            xs = np.nonzero(seg < 80)[0]
            w = (80 - seg[xs])
            cx.append(812 + float((xs * w).sum() / w.sum()))
            cy.append(y)
    cy, cx = np.array(cy, float), np.array(cx, float)
    cx = ndi.uniform_filter1d(cx, 7, mode='nearest')
    g['cleft'] = (cy, cx)
    yl, xl, yr, xr = [], [], [], []
    for y in range(1203, 1227):     # below 1226 the leg-gap arc joins the lines
        seg = L[y, 795:865]
        xs = np.nonzero(seg < 80)[0] + 795
        if len(xs) == 0:
            continue
        left = xs[xs <= 829]
        right = xs[xs >= 829]
        if len(left):
            run = left[left >= left.max() - 3]
            yl.append(y); xl.append(float(run.mean()))
        if len(right):
            run = right[right <= right.min() + 3]
            yr.append(y); xr.append(float(run.mean()))
    fx, fy = [], []
    for x in range(640, 1016):
        col = L[1215:1262, x]
        if col.min() < 70:
            fx.append(x); fy.append(1215 + float(np.argmin(col)))
    fx, fy = np.array(fx, float), np.array(fy, float)
    g['fold'] = (fx, fy)
    selL = (fx < 812) & (fy > 1226)
    selR = (fx > 846) & (fy > 1226)
    xL0 = fx[selL].max(); yL0 = fy[selL][np.argmax(fx[selL])]
    xR0 = fx[selR].min(); yR0 = fy[selR][np.argmin(fx[selR])]
    g['Yl'] = (np.array(yl + [yL0], float), np.array(xl + [xL0], float))
    g['Yr'] = (np.array(yr + [yR0], float), np.array(xr + [xR0], float))
    return g


def fold_fn(g, side):
    fx, fy = g['fold']
    sel = ((fx < 812) if side == 'L' else (fx > 850)) & (fy > 1226)
    xs, ys = fx[sel], fy[sel]
    cf = np.polyfit(xs, ys, 3)
    ys_s = ndi.uniform_filter1d(ys, 5, mode='nearest')
    lo, hi = xs.min(), xs.max()

    def f(x):
        x = np.asarray(x, float)
        return np.where((x >= lo) & (x <= hi), np.interp(x, xs, ys_s), np.polyval(cf, x))
    return f, lo, hi


def boundary_polyline(g, side):
    cy, cx = g['cleft']
    pts = [(cx[0], cy[0] - 40.0)] + [(cx[i], cy[i]) for i in range(0, len(cy), 3)]
    yy, xx = g['Yl'] if side == 'L' else g['Yr']
    pts += [(xx[i], yy[i]) for i in range(len(yy))]
    return np.array(pts, float)


def dist_to_polyline(X, Y, P):
    d = np.full(X.shape, np.inf)
    for (x0, y0), (x1, y1) in zip(P[:-1], P[1:]):
        vx, vy = x1 - x0, y1 - y0
        l2 = vx * vx + vy * vy
        if l2 < 1e-9:
            continue
        t = np.clip(((X - x0) * vx + (Y - y0) * vy) / l2, 0, 1)
        d = np.minimum(d, np.hypot(X - (x0 + t * vx), Y - (y0 + t * vy)))
    return d


def cheek_region(g, side, shape):
    """Closed polygon of the cheek: cleft (extended up), Y line, fold ink centre, out and up."""
    H, W = shape
    cy, cx = g['cleft']
    yy, xx = g['Yl'] if side == 'L' else g['Yr']
    f, lo, hi = fold_fn(g, side)
    poly = [(cx[0], 980.0)] + [(cx[i], cy[i]) for i in range(len(cy))] + [(xx[i], yy[i]) for i in range(len(yy))]
    if side == 'L':
        poly += [(float(x), float(f(x))) for x in np.arange(int(xx[-1]) - 1, 600, -2)] + [(600.0, 980.0)]
    else:
        poly += [(float(x), float(f(x))) for x in np.arange(int(xx[-1]) + 1, 1060, 2)] + [(1060.0, 980.0)]
    m = np.zeros((H, W), np.uint8)
    cv2.fillPoly(m, [np.round(np.array(poly) * 16).astype(np.int32)], 1, lineType=cv2.LINE_8, shift=4)
    return m.astype(bool)


# ------------------------------------------------------------------- masks ----
def hair_test(base, fm):
    a = base.astype(float)
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    return (G / np.maximum(R, 1) > 0.78) & (B / np.maximum(G, 1) < 0.9) & ~fm['rim']


def hair_exclusion(base, fm):
    x0, y0, x1, y1 = HAIR_WIN
    m = np.zeros(fm['skin'].shape, bool)
    m[y0:y1, x0:x1] = hair_test(base, fm)[y0:y1, x0:x1]
    return m


def hair_silhouette(base, fm):
    """Hair (cream fill + its black outline) in the lower-back window, holes filled."""
    x0, y0, x1, y1 = HAIR_WIN
    ht = hair_exclusion(base, fm)
    L = dl.luma(base.astype(float))
    dark = (L < 110) & ~fm['bg']
    near = cv2.dilate(ht.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))) > 0
    sil = ht | (dark & near)
    sil[:y0] = False
    sil[y1:] = False
    sil[:, :x0] = False
    sil[:, x1:] = False
    # connect to the hair mass above the window
    sil[y0, x0:x1] |= (ht[y0 + 1, x0:x1] | dark[y0, x0:x1])
    sil = ndi.binary_fill_holes(sil)
    return sil


def grow_skin(base, fm, n=4):
    a = base.astype(float)
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    L = dl.luma(a)
    allowed = (((R > B + 8) & (R > G)) | ((L < 40) & (R >= B))) & ~fm['bg'] & ~fm['rim']
    m = fm['skin'].copy()
    k = np.ones((3, 3), bool)
    for _ in range(n):
        m = m | (ndi.binary_dilation(m, k) & allowed)
    return m


# --------------------------------------------------------------- smooth base ----
def class_smooth(base, fm, sigma=2.5):
    """Freckle- and ink-free smoothed base luma and RGB, smoothing only within the tan or the pale class."""
    a = base.astype(np.float32)
    L = dl.luma(a)
    skin = fm['skin']
    # tan vs pale from each pixel's own saturation (3x3 median colour): pale skin S ~0.26-0.37 (shaded), tan 0.39-0.53
    # (fm['tan'] is smoothed over 4 px and calls the pale pixels next to the fold ink tan)
    m3 = np.stack([ndi.median_filter(a[..., c], 3) for c in range(3)], -1)
    S = 1 - m3.min(-1) / np.maximum(m3.max(-1), 1)
    tan = skin & (S > 0.385)
    pale = skin & ~tan
    med = ndi.median_filter(L, 9)
    edge = (ndi.binary_dilation(tan, iterations=1) & ndi.binary_dilation(pale, iterations=1))
    valid = skin & (L > med - 9) & (L > 95) & ~edge
    fields = []
    for cls in (tan, pale):
        w = (valid & cls).astype(np.float32)
        den = cv2.GaussianBlur(w, (0, 0), sigma)
        den2 = cv2.GaussianBlur(w, (0, 0), sigma * 3)
        sc = np.zeros_like(a)
        for c in range(3):
            n1 = cv2.GaussianBlur(a[..., c] * w, (0, 0), sigma)
            n2 = cv2.GaussianBlur(a[..., c] * w, (0, 0), sigma * 3)
            sc[..., c] = np.where(den > 0.05, n1 / np.maximum(den, 1e-6), n2 / np.maximum(den2, 1e-6))
        numL = cv2.GaussianBlur(L * w, (0, 0), sigma)
        numL2 = cv2.GaussianBlur(L * w, (0, 0), sigma * 3)
        sl = np.where(den > 0.05, numL / np.maximum(den, 1e-6), numL2 / np.maximum(den2, 1e-6))
        fields.append((sl, sc, den2))
    # class per pixel: its own class where valid, else the class of the nearest valid pixel
    dt = ndi.distance_transform_edt(~(valid & tan))
    dp = ndi.distance_transform_edt(~(valid & pale))
    use_t = np.where(valid, tan, dt < dp)
    use_t &= fields[0][2] > 1e-4
    use_t |= fields[1][2] <= 1e-4
    outL = np.where(use_t, fields[0][0], fields[1][0])
    outC = np.where(use_t[..., None], fields[0][1], fields[1][1])
    tan = use_t & skin
    pale = skin & ~use_t
    return outL, outC, tan, pale


def kappa_of(rgb_s, c=SHADE):
    """Relative luma drop per unit coverage of the multiply colour c on the smoothed base colour."""
    return dl.luma(rgb_s * (1 - c / 255.0)) / np.maximum(dl.luma(rgb_s), 1)


def membrane_fill(F, dom, dirichlet):
    """Solve the discrete Laplace equation for F on dom: neighbours in dom are unknowns, neighbours in
    dirichlet are fixed boundary values, all other neighbours are insulating (Neumann)."""
    H, W = F.shape
    ys, xs = np.nonzero(dom)
    n = len(ys)
    idx = -np.ones((H, W), np.int64)
    idx[ys, xs] = np.arange(n)
    rows, cols, vals = [], [], []
    diag = np.zeros(n)
    rhs = np.zeros(n)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        yy, xx = ys + dy, xs + dx
        ind = dom[yy, xx]
        k = np.nonzero(ind)[0]
        rows.append(k); cols.append(idx[yy[k], xx[k]]); vals.append(-np.ones(len(k)))
        diag[k] += 1
        bnd = (~ind) & dirichlet[yy, xx]
        kb = np.nonzero(bnd)[0]
        rhs[kb] += F[yy[kb], xx[kb]]
        diag[kb] += 1
    iso = diag == 0
    diag[iso] = 1
    rows.append(np.arange(n)); cols.append(np.arange(n)); vals.append(diag)
    A = coo_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(n, n)).tocsr()
    sol = spsolve(A, rhs)
    out = F.copy()
    out[ys, xs] = sol
    return out


# --------------------------------------------------------------- band design ----
P = dict(
    # inner contour (shared by both cheeks): amplitude at the cleft / Y line and zero-crossing width
    inA=[(1030, 0.0), (1046, 0.03), (1070, 0.07), (1100, 0.097), (1140, 0.12), (1180, 0.132), (1230, 0.138)],
    inW=[(1030, 12), (1046, 18), (1070, 27), (1100, 40), (1140, 56), (1180, 66), (1230, 70)],
    in_pow=1.6,
    dom_y0=1034, dom_y1=1214,
    domW=[(1030, 26), (1070, 44), (1100, 64), (1130, 82), (1240, 84)],
    # fold core shadow: half-drop height above the fold ink centre (hh) and edge transition (tr)
    foldL=dict(
        A=[(666, 0.0), (676, 0.05), (690, 0.10), (706, 0.125), (735, 0.13), (790, 0.13), (812, 0.125)],
        hh=[(666, 10), (680, 17), (695, 22), (715, 26), (740, 27), (775, 27), (792, 23), (802, 17), (812, 9)],
        tr=[(664, 15), (700, 14), (730, 10), (750, 7), (812, 6)]),
    foldR=dict(
        target=127.0,     # composite luma aimed at on the right tan core (v07 / census (178,106,80))
        A_lim=[(846, 0.15), (860, 0.17), (875, 0.19), (890, 0.215), (962, 0.215), (980, 0.19), (995, 0.12),
               (1003, 0.0), (1020, 0.0)],
        hh=[(846, 8), (856, 11), (868, 17), (882, 24), (900, 28), (930, 28), (950, 26), (970, 21), (985, 14),
            (995, 8), (1002, 3)],
        tr=[(846, 6), (900, 7), (925, 9), (950, 13), (975, 15), (1010, 15)]),
    eps=0.02,
)


def inner_design(d, Y):
    A = tab(P['inA'], Y)
    w = tab(P['inW'], Y)
    return A * (1 - ss(d / np.maximum(w, 1))) ** P['in_pow']


def lowbutt_maps(base, fm, g):
    H, W = fm['skin'].shape
    L = dl.luma(base.astype(float))
    Bs, Cs, tan, pale = class_smooth(base, fm)
    kap = kappa_of(Cs)
    skin = fm['skin']
    ink = (~skin) | (L < 70)
    Y, X = np.mgrid[0:H, 0:W].astype(float)
    out = {}
    info = {}
    regs = {s: cheek_region(g, s, (H, W)) for s in 'LR'}
    dists = {}
    fills = {}
    depths = {}
    for s in 'LR':
        x0, x1 = (600, 840) if s == 'L' else (820, 1060)
        y0, y1 = 980, 1262
        dd = np.full((H, W), np.inf)
        dd[y0:y1, x0:x1] = dist_to_polyline(X[y0:y1, x0:x1], Y[y0:y1, x0:x1], boundary_polyline(g, s))
        dists[s] = dd
        dom = regs[s] & pale & ~ink & (dd < tab(P['domW'], Y)) & (Y >= P['dom_y0']) & (Y <= P['dom_y1'])
        dom = ndi.binary_opening(dom, iterations=1)
        dirich = pale & ~ink & ~dom
        Bf = membrane_fill(Bs, dom, dirich)
        Bf = np.where(dom, Bf, Bs)
        fills[s] = (Bf, dom)
        depths[s] = np.where(dom, np.clip(1 - Bs / np.maximum(Bf, 1), 0, 1), 0)
    # ---- shared inner design, widened to enclose the left blob (envelope in (d, y) coordinates) ----
    dmax, ylo, yhi = 90, 1030, 1236
    grid = np.zeros((yhi - ylo, dmax))
    domL = fills['L'][1]
    ys, xs = np.nonzero(domL)
    dv = dists['L'][ys, xs]
    keep = (dv >= 8) & (dv < dmax)          # the zone right at the cleft is the design's own core
    ys, xs, dv = ys[keep], xs[keep], dv[keep]
    dep = depths['L'][ys, xs]
    np.maximum.at(grid, (ys - ylo, np.clip(dv.astype(int), 0, dmax - 1)), dep)
    grid = ndi.grey_dilation(grid, size=(7, 7))
    grid = grid[:, ::-1]
    grid = np.maximum.accumulate(grid, axis=1)[:, ::-1]     # non-increasing away from the cleft
    grid = np.maximum.accumulate(grid, axis=0)               # the footprint only widens downward
    grid = ndi.gaussian_filter(grid, (4, 3)) * 1.12 + 0.002
    gy, gd = np.mgrid[ylo:yhi, 0:dmax].astype(float)
    Ddes_grid = inner_design(gd, gy)
    Dcom_grid = np.maximum(Ddes_grid, grid)
    Dcom_grid = ndi.gaussian_filter(Dcom_grid, (2, 1.5))
    Dcom_grid = np.maximum(Dcom_grid, grid)
    np.save(os.path.join(DBG, 'Dcom_grid.npy'), Dcom_grid)
    for s in 'LR':
        reg = regs[s]
        dd = dists[s]
        Bf, dom = fills[s]
        yi = np.clip(Y - ylo, 0, yhi - ylo - 1)
        di = np.clip(dd, 0, dmax - 1.001)
        y0i = np.floor(yi).astype(int); fy = yi - y0i
        d0i = np.floor(di).astype(int); fd = di - d0i
        y1i = np.minimum(y0i + 1, yhi - ylo - 1); d1i = np.minimum(d0i + 1, dmax - 1)
        Dc = ((Dcom_grid[y0i, d0i] * (1 - fd) + Dcom_grid[y0i, d1i] * fd) * (1 - fy) +
              (Dcom_grid[y1i, d0i] * (1 - fd) + Dcom_grid[y1i, d1i] * fd) * fy)
        Dc[(dd >= dmax - 1) | (Y < ylo)] = 0
        # target formulation on the filled pale domain, plain multiply elsewhere; blended near the
        # domain's tan / ink edges so the drop is continuous
        tgt = Bf * (1 - Dc)
        drop_fill = np.where(Bs > 60, np.clip(1 - tgt / np.maximum(Bs, 1), 0, 1), Dc)
        # near the tan line blend to the plain multiply (continuous across the tan line); next to the ink
        # (Neumann side) keep the fill result and carry it onto the ink's anti-aliased ring
        wt = ss(ndi.distance_transform_edt(~tan) / 6.0)
        drop_dom = wt * drop_fill + (1 - wt) * Dc
        dist_dom, (iy, ix) = ndi.distance_transform_edt(~dom, return_indices=True)
        carry = (~dom) & (dist_dom <= 5) & ~tan & reg
        drop_in = Dc.copy()
        drop_in[dom] = drop_dom[dom]
        drop_in[carry] = drop_dom[iy[carry], ix[carry]]
        drop_in[~reg] = 0
        np.save(os.path.join(DBG, f'fill_{s}.npy'), np.stack([Bs, Bf, tgt, drop_in]).astype(np.float32))
        # ---- fold core shadow ----
        f, lo, hi = fold_fn(g, s)
        fyx = f(X[0])
        u = fyx[None, :] - Y
        fp = P['fold' + s]
        hh = tab(fp['hh'], X)
        tr = tab(fp['tr'], X)
        if s == 'L':
            A = tab(fp['A'], X)
        else:
            # A per column from the target luma on the tan core of the band
            A = np.zeros((H, W))
            Acol = np.zeros(W)
            for x in range(840, 1012):
                ycol = np.arange(int(fyx[x]) - 22, int(fyx[x]) - 3)
                ycol = ycol[(ycol > 0)]
                t = tan[ycol, x] & ~ink[ycol, x]
                if t.sum() >= 4:
                    ref = float(np.median(Bs[ycol[t], x]))
                    Acol[x] = 1 - fp['target'] / ref
                else:
                    Acol[x] = np.nan
            xs_ = np.arange(W)
            ok = np.isfinite(Acol) & (xs_ >= 840) & (xs_ < 1012)
            Acol = np.interp(xs_, xs_[ok], Acol[ok])
            Acol = ndi.gaussian_filter1d(Acol, 4)
            Acol = np.minimum(Acol, tab(fp['A_lim'], xs_.astype(float)))
            Acol = np.clip(Acol, 0, None)
            A[:] = Acol[None, :]
            info['R_fold_A'] = {int(x): round(float(Acol[x]), 3) for x in range(850, 1011, 10)}
        Df = A * (1 - ss((u - (hh - tr / 2)) / np.maximum(tr, 1)))
        Df[u < -1.5] = 0
        Df[~reg] = 0
        # running minimum down each column within the band (per tan / pale class): the composite never gets
        # lighter toward the fold
        Cest = Bs * (1 - Df)
        Ccomp = Cest.copy()
        xr = range(640, 840) if s == 'L' else range(830, 1016)
        for x in xr:
            ytop = int(fyx[x] - hh[0, x] - 2)
            ybot = int(np.ceil(fyx[x] + 1))
            run = None
            prev = None
            for y in range(ytop, ybot + 1):
                if not reg[y, x] or ink[y, x] and L[y, x] < 70:
                    continue
                c = tan[y, x]
                if run is None or c != prev or Df[y, x] < 0.5 * A[y, x]:
                    run = Cest[y, x]
                else:
                    run = min(run, Cest[y, x])
                prev = c
                Ccomp[y, x] = run
        Dfc = np.where(Bs > 60, np.clip(1 - Ccomp / np.maximum(Bs, 1), 0, 1), Df)
        Dfc = np.maximum(Dfc, Df)
        Dfc = ndi.gaussian_filter1d(ndi.gaussian_filter1d(Dfc, 1.6, axis=1), 0.7, axis=0)
        Dfc[~reg] = 0
        e = P['eps']
        D = 0.5 * (drop_in + Dfc + np.sqrt((drop_in - Dfc) ** 2 + e * e)) - 0.5 * e
        D = np.clip(D, 0, None)
        D[~reg] = 0
        cov = np.clip(D / np.maximum(kap, 0.05), 0, 1)
        cov[~reg] = 0
        out[s] = cov
        np.save(os.path.join(DBG, f'drop_{s}.npy'), D.astype(np.float32))
        info[f'{s}_cov_max'] = round(float(cov.max()), 3)
        info[f'{s}_drop_max'] = round(float(D.max()), 3)
        info[f'{s}_blob_depth_max'] = round(float(depths[s].max()), 3)
    return out, info


def crotch_map(base, fm):
    """Inside the small crotch closure (between the Y lines, above the leg-gap arc): soft roundness,
    darker toward the bottom. Region grown 2 px into the bounding ink so no rim is left."""
    L = dl.luma(base.astype(float))
    free = L > 100
    lab, n = ndi.label(free)
    seed = lab[1219, 829]
    if seed == 0:
        return None
    reg = lab == seed
    if reg.sum() > 3000:      # leaked: geometry changed, skip
        return None
    reg = ndi.binary_dilation(reg, iterations=2) & (L > 25)
    Y, X = np.mgrid[0:L.shape[0], 0:L.shape[1]]
    ys = np.nonzero(reg.any(1))[0]
    t = (Y - ys.min()) / max(ys.max() - ys.min(), 1)
    D = 0.03 + 0.10 * ss(t)
    _, Cs, _, _ = class_smooth(base, fm)
    kap = kappa_of(Cs)
    cov = np.where(reg, D / np.maximum(kap, 0.05), 0)
    return np.clip(cov, 0, 1)


def hair_cast_map(base, fm, dx=-3, dy=16, depth=25, strength_drop=0.06):
    """Cast shadow of the hair tips on the lower back (coverage map)."""
    H, W = fm['skin'].shape
    sil = hair_silhouette(base, fm)
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    sh = cv2.warpAffine(sil.astype(np.uint8), M, (W, H), flags=cv2.INTER_NEAREST) > 0
    cast = (sh & ~sil).astype(np.float32)
    cov = cv2.GaussianBlur(cast, (0, 0), 3.2)
    # depth limit: distance from the hair contour (Euclidean, so it is smooth from column to column)
    Y, X = np.mgrid[0:H, 0:W]
    x0, y0, x1, y1 = HAIR_WIN
    below = ndi.distance_transform_edt(~sil)
    cov *= 1 - ss((below - (depth - 8)) / 8.0)
    # keep the lit central lumbar plane (between the sacral V strokes) lit
    plane = ss((X - 762) / 10.0) * ss((898 - X) / 10.0) * ss((Y - 898) / 6.0)
    cov *= 1 - plane
    # flanks: nothing runs down beside the outline below the side hair tips
    fl = np.ones((H, W), np.float32)
    left = X < 712
    fl[left] = (1 - ss((Y[left] - 852) / 10.0)).astype(np.float32)
    right = X > 946
    fl[right] = (1 - ss((Y[right] - 858) / 10.0)).astype(np.float32)
    wx = ss((X - 700) / 12.0) * ss((960 - X) / 12.0)       # blend the flank fade in over 12 px
    cov *= wx + (1 - wx) * fl
    # also fade within 5 px of the body outline / rim so no band runs parallel to the rim
    rimd = ndi.distance_transform_edt(~(fm['rim'] | fm['outline'] | fm['bg']))
    cov *= ss((rimd - 2) / 6.0)
    cov[sil] = 0
    cov[:y0] = 0
    cov[y1 + 30:] = 0
    # coverage -> the drop wanted (strength 0.25 on the default shade colour at full coverage)
    return np.clip(cov, 0, 1)


# ------------------------------------------------------------------- items ----
def items_for(kind, clip, maps):
    it = []
    it.append(dict(type='shade', name='lumbar_hair_cast', map=maps['hair'], strength=0.25, feather=0, clip=clip,
                   note='cast shadow of the hair tips, <= 25 px below the hair contour; flanks and lit plane left out'))
    # spine line (family B): identical in both images. Centre held at x 832.0 to y 916, then eased to 831;
    # peak 1.3 px; from the tan line (y ~928) it thins to <= 0.45 and fades out by y 938.
    it.append(dict(type='line', name='spine', curve='spline', color=LINE_INK, clip=clip,
                   points=[[832.0, 896.0], [832.0, 906.0], [832.0, 916.0], [831.7, 923.0], [831.35, 930.0],
                           [831.1, 935.0], [831.0, 939.0]],
                   widths=[0.25, 0.85, 1.25, 1.3, 1.3, 1.28, 1.2, 1.0, 0.68, 0.40, 0.27, 0.10]))
    # sacral V: one continuous soft band per side, clipped to skin (crosses the tan line at full strength),
    # tapering only at its ends; the tail curves gently down toward the dimple and fades out.
    VL = [[754.5, 910.0], [760.5, 916.5], [767.0, 923.5], [773.5, 930.5], [778.8, 937.5], [781.8, 944.5],
          [782.8, 951.0], [782.6, 957.5]]
    VR = [[903.0, 911.5], [896.5, 918.0], [890.0, 925.0], [883.8, 932.0], [879.0, 939.0], [876.6, 946.0],
          [876.2, 952.0], [877.0, 958.0]]
    vw = [0.4, 2.6, 4.4, 5.4, 5.8, 5.8, 5.8, 5.6, 5.2, 4.4, 3.2, 2.0, 1.0, 0.3]
    it.append(dict(type='shade', name='sacral_V_L', curve='spline', points=VL, widths=vw,
                   color=VWARM, strength=0.9, feather=4.0, clip=clip))
    it.append(dict(type='shade', name='sacral_V_R', curve='spline', points=VR, widths=vw,
                   color=VWARM, strength=0.9, feather=4.0, clip=clip))
    it.append(dict(type='shade', name='spine_groove_soft', curve='spline',
                   points=[[831.2, 936], [830.8, 950], [830.5, 965], [830.2, 978], [830, 988]],
                   width=[0.5, 6.0, 0.5], strength=0.10, feather=5, clip=clip))
    if kind == 'bare':
        dw = [2.0, 5.0, 8.0, 11.0, 13.0, 12.0, 6.0]
        it.append(dict(type='shade', name='sacral_diamond_L', curve='spline',
                       points=[[781, 976], [791, 986], [800, 995], [810, 1002], [818, 1008], [825, 1014], [828, 1018]],
                       widths=dw, strength=0.17, feather=9, clip=clip))
        it.append(dict(type='shade', name='sacral_diamond_R', curve='spline',
                       points=[[879, 976], [870, 986], [862, 995], [852, 1002], [844, 1008], [837, 1014], [833, 1018]],
                       widths=dw, strength=0.17, feather=9, clip=clip))
    it.append(dict(type='shade', name='lowbutt_L', map=maps['L'], color=SHADE.tolist(), strength=1.0,
                   feather=0, clip=clip,
                   note='inner contour of the left cheek (shared design, mirrored) + core shadow above the left '
                        'gluteal fold; absorbs the v14 left-cheek blob (multiply only)'))
    it.append(dict(type='shade', name='lowbutt_R', map=maps['R'], color=SHADE.tolist(), strength=1.0,
                   feather=0, clip=clip,
                   note='inner contour of the right cheek (same footprint as the left) + core shadow above the '
                        'right gluteal fold'))
    if kind == 'bare' and maps.get('crotch'):
        it.append(dict(type='shade', name='crotch_closure', map=maps['crotch'], color=SHADE.tolist(),
                       strength=1.0, feather=0, clip=clip))
    # ankle bones: start inside the skin so the stroke tapers before the rim band
    it.append(dict(type='shade', name='ankle_R_lateral', curve='spline',
                   points=[[999.0, 2300.5], [995.5, 2310.5], [990.0, 2324.0]],
                   widths=[0.2, 1.6, 3.4, 4.4, 4.2, 2.6, 0.5], strength=0.3, feather=2.5, clip=clip))
    it.append(dict(type='shade', name='ankle_L_lateral', curve='spline',
                   points=[[657.5, 2299.0], [661.0, 2310.0], [667.0, 2324.0]],
                   widths=[0.2, 1.6, 3.4, 4.4, 4.2, 2.6, 0.5], strength=0.3, feather=2.5, clip=clip))
    return it


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--bare', default=f'{T}/fix14/back/bare_v14.png')
    ap.add_argument('--clothed', default=f'{T}/fix14/back/clothed_v14.png')
    ap.add_argument('--suffix', default='', help='suffix for the mask/map files and strokes JSON (e.g. _v15)')
    a = ap.parse_args()
    bare = dl.load_rgb(a.bare)
    fmb = dl.figure_masks(bare)
    Lb = dl.luma(bare.astype(float))
    g = trace_geometry(Lb)
    maps = {}
    lb, info = lowbutt_maps(bare, fmb, g)
    for s in 'LR':
        pth = os.path.join(MASKS, f'lowbutt_{s}{a.suffix}.png')
        save16(pth, lb[s])
        maps[s] = pth
    cm = crotch_map(bare, fmb)
    if cm is not None:
        pth = os.path.join(MASKS, f'crotch_closure{a.suffix}.png')
        save16(pth, cm)
        maps['crotch'] = pth
    hc = hair_cast_map(bare, fmb)
    pth = os.path.join(MASKS, f'hair_cast{a.suffix}.png')
    save16(pth, hc)
    maps['hair'] = pth
    for kind, path in (('bare', a.bare), ('clothed', a.clothed)):
        base = bare if kind == 'bare' else dl.load_rgb(path)
        fm = fmb if kind == 'bare' else dl.figure_masks(base)
        clip = grow_skin(base, fm) & ~hair_exclusion(base, fm)
        cp = os.path.join(MASKS, f'clip_{kind}{a.suffix}.png')
        dl.save_mask(cp, clip)
        items = items_for(kind, cp, maps)
        data = dict(view=f'back_{kind}',
                    note='DECISIONS O: restored back-view definition (fix16/defs/back, fix round 2). Coordinates in '
                         'v14 back pixels. Map items and the clip reference rasters made by work/gen.py; for v15 '
                         're-run gen.py on the merged bases, then render with defline.py.',
                    items=items)
        with open(os.path.join(OUT, f'{kind}_strokes{a.suffix}.json'), 'w') as f:
            json.dump(data, f, indent=1)
        print(kind, len(items), 'items')
    print('info', json.dumps(info))


if __name__ == '__main__':
    main()
