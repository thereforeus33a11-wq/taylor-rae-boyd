#!/usr/bin/env python3
"""Back-view definition strokes, fix round 1 (fix16/defs/back).

Writes ../bare_strokes.json, ../clothed_strokes.json and the helper rasters in masks/:
  skin_grown_{bare,clothed}.png   clip: v14 skin grown up to 4 px into the anti-aliased ring of the
                                  adjacent ink (warm or near-black pixels only, never denim, rim,
                                  hair or background), so shading runs right up to every ink line
                                  (no unshaded rim, no vertical cut).
  lowbutt_L.png, lowbutt_R.png    16-bit coverage maps of the lower-buttock shading per side:
                                  inner contour along the cleft and Y line (widening downward) and
                                  the core shadow above the gluteal fold, combined smoothly
                                  (soft max + soft cap), cut at the ink centre lines. The left map
                                  also absorbs v14's left-cheek blob: inside a blob domain the
                                  target is the harmonic (blob-free) fill of v14 times the band,
                                  so the result is one smooth band, multiply only.
  crotch_closure.png              coverage map of the soft roundness inside the small crotch closure.
The SAME map files are used for bare and clothed (computed from the bare geometry), so the shading
is identical on every pixel of skin both images show; clothed clips them to its own grown skin.

All coordinates are v14 back pixels (1664x2496). For the v15 merge, re-run this script on the
merged bases first (python3 gen.py --bare MERGED_BARE.png --clothed MERGED_CLOTHED.png), then
render with defline.py: the ink geometry is re-traced and the blob compensation is recomputed
from whatever base it is given.
"""
import argparse
import json
import os
import sys

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from scipy.sparse import lil_matrix
from scipy.sparse.linalg import spsolve

T = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
sys.path.insert(0, T + '/fix16/defs/tools')
import deflib as dl  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
MASKS = os.path.join(HERE, 'masks')
os.makedirs(MASKS, exist_ok=True)

LINE_INK = [118, 58, 40]       # v14 back family-B brown (tools/ink_refs_extra.json)
SHADE = np.array([204, 178, 162], float)   # defline default tan shade colour (style.json)
VWARM = [209, 173, 156]        # warmer multiply for the sacral V bands (core lands near v07's)


def ss(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


# ----------------------------------------------------------------- geometry ----
def trace_geometry(L):
    """Ink centre lines from the base: cleft x(y), Y-split lines, fold y(x)."""
    g = {}
    cy, cx = [], []
    for y in range(1028, 1203):
        seg = L[y, 812:852]
        if seg.min() < 80:
            xs = np.nonzero(seg < 80)[0]
            # darkest-weighted centre
            w = (80 - seg[xs])
            cx.append(812 + float((xs * w).sum() / w.sum()))
            cy.append(y)
    cy, cx = np.array(cy, float), np.array(cx, float)
    cx = ndi.uniform_filter1d(cx, 7, mode='nearest')
    g['cleft'] = (cy, cx)
    # Y split, per row below 1203: left-most and right-most dark runs near the centre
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
    # join each Y line to the inner end of its fold ink
    selL = (fx < 812) & (fy > 1226)
    selR = (fx > 846) & (fy > 1226)
    xL0 = fx[selL].max(); yL0 = fy[selL][np.argmax(fx[selL])]
    xR0 = fx[selR].min(); yR0 = fy[selR][np.argmin(fx[selR])]
    g['Yl'] = (np.array(yl + [yL0], float), np.array(xl + [xL0], float))
    g['Yr'] = (np.array(yr + [yR0], float), np.array(xr + [xR0], float))
    return g


def fold_fn(g, side):
    fx, fy = g['fold']
    if side == 'L':
        sel = (fx < 812) & (fy > 1226)
    else:
        sel = (fx > 850) & (fy > 1226)
    xs, ys = fx[sel], fy[sel]
    cf = np.polyfit(xs, ys, 3)
    ys_s = ndi.uniform_filter1d(ys, 5, mode='nearest')
    lo, hi = xs.min(), xs.max()

    def f(x):
        x = np.asarray(x, float)
        inside = np.interp(x, xs, ys_s)
        ext = np.polyval(cf, x)
        return np.where((x >= lo) & (x <= hi), inside, ext)
    return f, lo, hi


def boundary_polyline(g, side):
    """Cleft (top->bottom) + Y line of that side (inner->crotch): the inner boundary of the cheek."""
    cy, cx = g['cleft']
    pts = [(cx[i], cy[i]) for i in range(0, len(cy), 3)]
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
        dd = np.hypot(X - (x0 + t * vx), Y - (y0 + t * vy))
        d = np.minimum(d, dd)
    return d


def cheek_region(g, side, shape):
    """Closed polygon of the cheek: cleft (extended up), Y line, fold ink centre, out and up."""
    H, W = shape
    cy, cx = g['cleft']
    yy, xx = g['Yl'] if side == 'L' else g['Yr']
    f, lo, hi = fold_fn(g, side)
    poly = [(cx[0], 980.0)]
    poly += [(cx[i], cy[i]) for i in range(len(cy))]
    poly += [(xx[i], yy[i]) for i in range(len(yy))]
    if side == 'L':
        xs = np.arange(int(xx[-1]) - 1, 600, -2)
        poly += [(float(x), float(f(x))) for x in xs]
        poly += [(600.0, 980.0)]
    else:
        xs = np.arange(int(xx[-1]) + 1, 1060, 2)
        poly += [(float(x), float(f(x))) for x in xs]
        poly += [(1060.0, 980.0)]
    ss_ = 4
    m = np.zeros((H * 1, W * 1), np.uint8)
    pts = np.round(np.array(poly) * 16).astype(np.int32)
    cv2.fillPoly(m, [pts], 1, lineType=cv2.LINE_8, shift=4)
    return m.astype(bool)


# ------------------------------------------------------------------- masks ----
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


def save16(path, a):
    Image.fromarray(np.clip(np.rint(a * 65535), 0, 65535).astype(np.uint16)).save(path)


def kappa_map(base, c=SHADE):
    """Relative luma drop per unit multiply coverage, from the smoothed base colour."""
    a = cv2.GaussianBlur(base.astype(np.float32), (0, 0), 6)
    Lb = dl.luma(a)
    return dl.luma(a * (1 - c / 255.0)) / np.maximum(Lb, 1)


def harmonic_fill(Bc, dom):
    H, W = Bc.shape
    idx = -np.ones((H, W), int)
    ys, xs = np.nonzero(dom)
    idx[ys, xs] = np.arange(len(ys))
    n = len(ys)
    A = lil_matrix((n, n))
    rhs = np.zeros(n)
    for k, (y, x) in enumerate(zip(ys, xs)):
        A[k, k] = 4
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            yy, xx = y + dy, x + dx
            if dom[yy, xx]:
                A[k, idx[yy, xx]] = -1
            else:
                rhs[k] += Bc[yy, xx]
    sol = spsolve(A.tocsr(), rhs)
    out = Bc.copy()
    out[ys, xs] = sol
    return out


def skin_luma_clean(base, L, region):
    """Median luma with ink and freckles excluded (normalised median over skin-like pixels)."""
    Lm = ndi.median_filter(L, 9)
    ok = L > Lm - 12          # drop freckles / ink (darker than the local median)
    Lx = np.where(ok, L, np.nan)
    y0, y1 = np.nonzero(region.any(1))[0][[0, -1]]
    x0, x1 = np.nonzero(region.any(0))[0][[0, -1]]
    y0, y1, x0, x1 = y0 - 6, y1 + 7, x0 - 6, x1 + 7
    sub = Lx[y0:y1, x0:x1]
    med = ndi.generic_filter(sub, np.nanmedian, size=7, mode='nearest')
    out = Lm.copy()
    out[y0:y1, x0:x1] = np.where(np.isfinite(med), med, Lm[y0:y1, x0:x1])
    return out


# --------------------------------------------------------------- band design ----
P = dict(
    # inner contour along the cleft / Y line: (y, amplitude, broad width, core width)
    innerL=[(1030, 0.015, 10, 5), (1060, 0.040, 18, 7), (1100, 0.075, 42, 10), (1130, 0.100, 62, 12),
            (1160, 0.120, 74, 14), (1190, 0.130, 76, 16), (1230, 0.135, 72, 18)],
    innerR=[(1030, 0.015, 10, 5), (1060, 0.045, 16, 7), (1100, 0.080, 30, 10), (1130, 0.100, 42, 12),
            (1160, 0.115, 54, 14), (1190, 0.130, 62, 16), (1230, 0.140, 66, 18)],
    core_fracL=0.30, core_fracR=0.45,
    # fold core shadow: (x, amplitude, band height, transition)
    foldL=[(650, 0.0, 10, 8), (668, 0.0, 12, 10), (690, 0.06, 20, 14), (720, 0.105, 25, 14), (760, 0.115, 25, 11),
           (790, 0.115, 25, 10), (812, 0.11, 24, 10)],
    foldR=[(846, 0.15, 24, 10), (870, 0.16, 25, 10), (900, 0.17, 25, 10), (930, 0.165, 25, 12), (955, 0.14, 23, 14),
           (980, 0.07, 17, 14), (996, 0.0, 12, 10), (1010, 0.0, 10, 8)],
    p=3.0, capL=0.155, capR=0.185, blur=1.2,
    # blob domain (left cheek): x range and y range; right edge follows the cleft
    blob_x0=760, blob_y0=1096, blob_y1=1214,
)


def interp_tab(tab, v, col):
    k = np.array([t[0] for t in tab], float)
    c = np.array([t[col] for t in tab], float)
    return np.interp(v, k, c)


def lowbutt_map(base, g, side, fm):
    H, W = fm['skin'].shape
    L = dl.luma(base.astype(float))
    reg = cheek_region(g, side, (H, W))
    x0, x1 = (600, 840) if side == 'L' else (820, 1060)
    y0, y1 = 1000, 1262
    Y, X = np.mgrid[y0:y1, x0:x1].astype(float)
    Pb = boundary_polyline(g, side)
    di = dist_to_polyline(X, Y, Pb)
    tab = P['inner' + side]
    A = interp_tab(tab, Y, 1)
    wb = interp_tab(tab, Y, 2)
    wc = interp_tab(tab, Y, 3)
    cf = P['core_frac' + side]
    Di = A * ((1 - cf) * (1 - ss(di / wb)) + cf * (1 - ss(di / wc)))
    f, lo, hi = fold_fn(g, side)
    df = f(X[0])[None, :] - Y
    ftab = P['fold' + side]
    Af = interp_tab(ftab, X, 1)
    wf = interp_tab(ftab, X, 2)
    tr = interp_tab(ftab, X, 3)
    Df = Af * (1 - ss((df - (wf - tr)) / np.maximum(tr, 1)))
    Df[df < -2] = 0
    p = P['p']
    D = (Di ** p + Df ** p) ** (1 / p)
    cap = P['cap' + side]
    D = D / (1 + (D / cap) ** 6) ** (1 / 6)
    D = cv2.GaussianBlur(D.astype(np.float32), (0, 0), P['blur'])
    Dfull = np.zeros((H, W), np.float32)
    Dfull[y0:y1, x0:x1] = D
    Dfull[~reg] = 0
    kap = kappa_map(base)
    info = {}
    if side == 'L':
        # blob absorption: target = harmonic fill of v14 (blob-free) times (1 - D)
        cy, cx = g['cleft']
        dom = np.zeros((H, W), bool)
        for y in range(P['blob_y0'], P['blob_y1']):
            if y <= cy[-1]:
                xr = int(np.floor(np.interp(y, cy, cx))) - 3
            else:
                yy, xx = g['Yl']
                xr = int(np.floor(np.interp(y, yy, xx))) - 3
            dom[y, P['blob_x0']:xr] = True
        dom &= reg
        Bc = skin_luma_clean(base, L, dom | ndi.binary_dilation(dom, iterations=3))
        Bh = harmonic_fill(Bc, dom)
        depth = 1 - Bc / Bh
        r = (Bh * (1 - Dfull)) / np.maximum(Bc, 1)
        clamp = r > 1
        r = np.minimum(r, 1.0)
        drop = 1 - r
        drop[~dom] = Dfull[~dom]
        info = dict(depth_max=float(depth[dom].max()), clamped_px=int((clamp & dom).sum()),
                    short_px=int(((depth > Dfull) & dom).sum()),
                    worst_short=float((depth - Dfull)[dom].max()))
        np.save(os.path.join(HERE, 'r1', 'blob_dom.npy'), dom)
    else:
        drop = Dfull
    cov = drop / np.maximum(kap, 0.05)
    cov[~reg] = 0
    return np.clip(cov, 0, 1), Dfull, info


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
    kap = kappa_map(base)
    cov = np.where(reg, D / np.maximum(kap, 0.05), 0)
    return np.clip(cov, 0, 1)


def hair_cast_polygons(base, fm, dx=-3, dy=16):
    """Hair tips (lower back) unioned with themselves shifted down-left, minus the lit central
    lumbar plane (x 770-890 below y 903). The skin clip removes the hair part."""
    x0, x1, y0, y1 = 676, 990, 790, 945
    sub_skin = fm['skin'][y0:y1, x0:x1]
    sub_bg = fm['bg'][y0:y1, x0:x1]
    hair = (~sub_skin) & (~sub_bg)
    lab, n = ndi.label(hair)
    top = set(np.unique(lab[0])) - {0}
    hair = np.isin(lab, list(top))
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    sh = cv2.warpAffine(hair.astype(np.uint8), M, (x1 - x0, y1 - y0), flags=cv2.INTER_NEAREST) > 0
    u = (hair | sh)
    u[:2] = True
    # keep the central plane lit
    yy, xx = np.mgrid[y0:y1, x0:x1]
    plane = (xx >= 770) & (xx <= 890) & (yy >= 903)
    u &= ~plane
    u = u.astype(np.uint8)
    u = cv2.morphologyEx(u, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    cs, _ = cv2.findContours(u, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    polys = []
    for c in cs:
        if cv2.contourArea(c) < 60:
            continue
        c = cv2.approxPolyDP(c, 0.8, True)
        polys.append([[float(q[0][0] + x0), float(q[0][1] + y0)] for q in c])
    return polys


# ------------------------------------------------------------------- items ----
def items_for(kind, clip_grown, maps, hair_polys):
    it = []
    for i, poly in enumerate(hair_polys):
        it.append(dict(type='shade', name=f'lumbar_hair_cast_{i}', polygon=poly, strength=0.25, feather=10))
    # spine line (family B): identical points and widths in both images; the clothed skin mask
    # ends at the waistband ink (y 944), below the line's tapered end (y 942).
    it.append(dict(type='line', name='spine', curve='spline', color=LINE_INK,
                   points=[[832.0, 895.0], [832.0, 905.0], [831.8, 915.0], [831.5, 925.0], [831.2, 934.0],
                           [831.0, 942.0]],
                   widths=[0.25, 0.9, 1.4, 1.55, 1.5, 1.3, 1.0, 0.65, 0.35, 0.12]))
    # sacral V: soft peaked band on the tan (tapering to a point at the tan line), a faint 1/3
    # continuation on the pale strip leading into each dimple, and a thin family-B accent line.
    VL_tan = [[754.5, 909.5], [759.0, 916.0], [764.5, 922.5], [770.0, 928.0], [775.5, 933.5]]
    VR_tan = [[901.5, 912.0], [897.0, 918.0], [891.5, 924.0], [886.0, 929.5], [881.0, 935.0]]
    VL_pale = [[771.0, 927.0], [776.5, 934.0], [780.5, 941.0], [782.0, 949.0], [782.0, 958.0]]
    VR_pale = [[885.0, 928.5], [880.5, 935.0], [877.5, 942.0], [876.5, 950.0], [877.5, 958.0]]
    vt_w = [0.3, 2.2, 4.0, 4.8, 4.8, 4.2, 3.0, 1.2, 0.2]
    vp_w = [0.5, 4.0, 4.6, 4.2, 3.4, 2.4, 1.2, 0.3]
    it.append(dict(type='shade', name='sacral_V_L', curve='spline', points=VL_tan, widths=vt_w,
                   color=VWARM, strength=0.95, feather=3.5))
    it.append(dict(type='shade', name='sacral_V_R', curve='spline', points=VR_tan, widths=vt_w,
                   color=VWARM, strength=0.95, feather=3.5))
    it.append(dict(type='shade', name='sacral_V_L_pale', curve='spline', points=VL_pale, widths=vp_w,
                   color=VWARM, strength=0.27, feather=3.5, clip='pale'))
    it.append(dict(type='shade', name='sacral_V_R_pale', curve='spline', points=VR_pale, widths=vp_w,
                   color=VWARM, strength=0.27, feather=3.5, clip='pale'))
    it.append(dict(type='line', name='sacral_V_L_accent', curve='spline', color=LINE_INK, opacity=0.65,
                   points=[[763.0, 918.5], [767.5, 924.0], [772.0, 929.5]],
                   widths=[0.15, 0.6, 1.0, 1.15, 1.05, 0.7, 0.15]))
    it.append(dict(type='line', name='sacral_V_R_accent', curve='spline', color=LINE_INK, opacity=0.65,
                   points=[[895.5, 920.0], [891.5, 925.0], [887.5, 930.5]],
                   widths=[0.15, 0.6, 1.0, 1.15, 1.05, 0.7, 0.15]))
    it.append(dict(type='shade', name='spine_groove_soft', curve='spline',
                   points=[[831.2, 936], [830.8, 950], [830.5, 965], [830.2, 978], [830, 988]],
                   width=[0.5, 6.0, 0.5], strength=0.10, feather=5))
    if kind == 'bare':
        dw = [2.0, 5.0, 8.0, 11.0, 13.0, 12.0, 6.0]
        it.append(dict(type='shade', name='sacral_diamond_L', curve='spline',
                       points=[[781, 976], [791, 986], [800, 995], [810, 1002], [818, 1008], [825, 1014], [828, 1018]],
                       widths=dw, strength=0.17, feather=9))
        it.append(dict(type='shade', name='sacral_diamond_R', curve='spline',
                       points=[[879, 976], [870, 986], [862, 995], [852, 1002], [844, 1008], [837, 1014], [833, 1018]],
                       widths=dw, strength=0.17, feather=9))
    # lower buttocks: inner contour + fold core shadow per side (one smooth map each), same map files
    # for both images, clipped to this image's grown skin
    it.append(dict(type='shade', name='lowbutt_L', map=maps['L'], color=SHADE.tolist(), strength=1.0,
                   feather=0, clip=clip_grown,
                   note='inner contour of the left cheek along the cleft and Y line, widening downward, plus the '
                        'core shadow above the left gluteal fold; absorbs the v14 left-cheek blob'))
    it.append(dict(type='shade', name='lowbutt_R', map=maps['R'], color=SHADE.tolist(), strength=1.0,
                   feather=0, clip=clip_grown,
                   note='inner contour of the right cheek along the cleft and Y line, plus the core shadow above '
                        'the right gluteal fold, falling off steadily from the Y line'))
    if kind == 'bare' and maps.get('crotch'):
        it.append(dict(type='shade', name='crotch_closure', map=maps['crotch'], color=SHADE.tolist(),
                       strength=1.0, feather=0, clip=clip_grown))
    if True:   # ankle bones: the ankle skin is identical in both bases
        it.append(dict(type='shade', name='ankle_R_lateral', curve='spline', points=[[1003, 2296], [997, 2310], [990, 2324]],
                       width=[0.5, 4.5, 0.5], strength=0.3, feather=2.5))
        it.append(dict(type='shade', name='ankle_L_lateral', curve='spline', points=[[656, 2296], [661, 2310], [667, 2324]],
                       width=[0.5, 4.5, 0.5], strength=0.3, feather=2.5))
    return it


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--bare', default=f'{T}/fix14/back/bare_v14.png')
    ap.add_argument('--clothed', default=f'{T}/fix14/back/clothed_v14.png')
    ap.add_argument('--suffix', default='', help='suffix for the mask/map files and strokes JSON (e.g. _v15)')
    a = ap.parse_args()
    os.makedirs(os.path.join(HERE, 'r1'), exist_ok=True)
    bare = dl.load_rgb(a.bare)
    fmb = dl.figure_masks(bare)
    Lb = dl.luma(bare.astype(float))
    g = trace_geometry(Lb)
    maps = {}
    infos = {}
    for side in ('L', 'R'):
        cov, D, info = lowbutt_map(bare, g, side, fmb)
        pth = os.path.join(MASKS, f'lowbutt_{side}{a.suffix}.png')
        save16(pth, cov)
        maps[side] = pth
        np.save(os.path.join(HERE, 'r1', f'D_{side}.npy'), D)
        infos[side] = info
    cm = crotch_map(bare, fmb)
    if cm is not None:
        pth = os.path.join(MASKS, f'crotch_closure{a.suffix}.png')
        save16(pth, cm)
        maps['crotch'] = pth
    for kind, path in (('bare', a.bare), ('clothed', a.clothed)):
        base = bare if kind == 'bare' else dl.load_rgb(path)
        fm = fmb if kind == 'bare' else dl.figure_masks(base)
        grown = grow_skin(base, fm)
        gp = os.path.join(MASKS, f'skin_grown_{kind}{a.suffix}.png')
        dl.save_mask(gp, grown)
        hp = hair_cast_polygons(base, fm)
        items = items_for(kind, gp, maps, hp)
        data = dict(view=f'back_{kind}',
                    note='DECISIONS O: restored back-view definition (fix16/defs/back, fix round 1). Coordinates in '
                         'v14 back pixels. Map items reference rasters made by work/gen.py; for v15 re-run gen.py '
                         'on the merged bases, then render with defline.py.',
                    items=items)
        with open(os.path.join(OUT, f'{kind}_strokes{a.suffix}.json'), 'w') as f:
            json.dump(data, f, indent=1)
        print(kind, len(items), 'items; hair polys', len(hp))
    print('blob info', infos['L'])


if __name__ == '__main__':
    main()
