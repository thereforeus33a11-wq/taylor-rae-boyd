#!/usr/bin/env python3
"""deflib.py - shared code for the fix16 definition-line tools.

Used by measure_style.py, masks.py, defline.py, trace_ref.py and gate.py.

Coordinate convention (all tools, all JSON): base-image pixel coordinates,
x = column, y = row, pixel CENTRES at integer coordinates (pixel (x, y)
covers [x-0.5, x+0.5) x [y-0.5, y+0.5)). Same as numpy / scipy / OpenCV.
"""
import json
import math
import os
import warnings

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from scipy.spatial import cKDTree

warnings.filterwarnings('ignore', category=FutureWarning)
warnings.filterwarnings('ignore', category=DeprecationWarning)

HERE = os.path.dirname(os.path.abspath(__file__))
TAYLOR = os.path.abspath(os.path.join(HERE, '..', '..', '..'))      # .../scratchpad/taylor
FIX14 = os.path.join(TAYLOR, 'fix14')
DEFS = os.path.join(TAYLOR, 'fix16', 'defs')
MASKDIR = os.path.join(HERE, 'masks')
STYLE_JSON = os.path.join(HERE, 'style.json')

VIEWS = ('front', 'back', 'herleft', 'herright')
KINDS = ('clothed', 'bare')

# Other jobs' areas (DECISIONS O4). Never paint inside them.
FRONT_HEAD_MASK = os.path.join(TAYLOR, 'fix16', 'front', 'measure', 'allowed_mask.png')
CHEST_MASK_V16 = os.path.join(TAYLOR, 'fix16', 'chest', 'mask_v16chest.png')
# Measured here because mask_v16chest.png did not exist yet (2026-12-05 ~03:15):
# top of the bust mound y~520 (2x zoom), lowest underbust-fold ink y=645
# (x 700-720 and 880-900, bare and clothed), +12 px -> 657; breast side
# contours x~637 and ~962. Box with a small margin, end-exclusive.
FRONT_CHEST_BOX = (625, 505, 976, 658)
# Head / neck for the other views: everything above the neck base (the
# hair is also excluded by the skin mask). Front uses FRONT_HEAD_MASK.
NECK_BASE_Y = {'back': 446, 'herleft': 473, 'herright': 473}

# Vertical bands shared by all views (the four views are height-aligned:
# head top y 10-26, soles y 2380-2436).
BANDS = [
    ('shoulders_upperback', 446, 660),
    ('torso_waist', 660, 960),
    ('hips_groin_buttocks', 960, 1235),
    ('thighs', 1235, 1580),
    ('knees', 1580, 1800),
    ('lower_legs', 1800, 2250),
    ('feet', 2250, 2528),
]


# ----------------------------------------------------------------- io ----
def load_rgb(path):
    return np.array(Image.open(path).convert('RGB'))


def load_mask(path, shape=None):
    m = np.array(Image.open(path).convert('L')) > 127
    if shape is not None and m.shape != tuple(shape[:2]):
        raise ValueError(f'mask {path} is {m.shape}, image is {shape[:2]}')
    return m


def save_mask(path, m):
    Image.fromarray((np.asarray(m) > 0).astype(np.uint8) * 255).save(path)


def save_rgb(path, a):
    Image.fromarray(np.clip(np.rint(a), 0, 255).astype(np.uint8)).save(path)


def guess_view_kind(path):
    p = os.path.basename(path).lower() + ' ' + path.lower()
    view = next((v for v in ('herleft', 'herright', 'front', 'back') if v in p), None)
    kind = 'bare' if 'bare' in os.path.basename(path).lower() else (
        'clothed' if 'clothed' in os.path.basename(path).lower() else None)
    return view, kind


def base_path(view, kind):
    return os.path.join(FIX14, view, f'{kind}_v14.png')


def load_style():
    if os.path.exists(STYLE_JSON):
        with open(STYLE_JSON) as f:
            return json.load(f)
    return None


# -------------------------------------------------------------- colour ----
def luma(rgb):
    rgb = np.asarray(rgb, np.float64)
    return 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]


def srgb_to_lab(rgb):
    """rgb (...,3) 0-255 -> CIE L*a*b* (D65)."""
    c = np.asarray(rgb, np.float64) / 255.0
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = c @ M.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > (6 / 29) ** 3, np.cbrt(xyz), xyz / (3 * (6 / 29) ** 2) + 4 / 29)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def delta_e(a, b):
    return float(np.linalg.norm(srgb_to_lab(a) - srgb_to_lab(b), axis=-1))


# --------------------------------------------------------------- masks ----
def background_mask(rgb):
    """Flat grey background connected to the image border."""
    a = rgb.astype(np.float32)
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    L = luma(a)
    grey = (np.abs(R - G) < 7) & (np.abs(G - B) < 7) & (L > 185) & (L < 220)
    lab, n = ndi.label(grey)
    edge = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    edge = edge[edge > 0]
    return np.isin(lab, edge)


def darkness(L, size=9):
    """Line darkness: grey closing minus luma (thin dark lines -> positive)."""
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (size, size))
    L32 = np.asarray(L, np.float32)
    return cv2.morphologyEx(L32, cv2.MORPH_CLOSE, k) - L32


def figure_masks(rgb):
    """Classify the figure.

    Returns dict of bool arrays:
      bg      flat background
      outline thick black outline zone (core with width >= ~4 px, dilated 2 px
              to take its anti-aliased edge)
      rim     blue-grey rim band / cool pixels (B >= R)
      skin    skin pixels (tan and pale), interior lines and freckles inside
              skin included (closed), outline / rim / hair / clothes excluded
      body    skin + outline zone + rim (where a line may run into the outline)
      tan     skin that is tanned (vs pale), from the smoothed hue ratio
    Region-based: pixels that are not on a line are grouped into connected
    regions (lines separate them) and a region is skin when its median colour
    is skin. A per-pixel veto removes clearly hair-coloured pixels.
    """
    a = rgb.astype(np.float32)
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    L = luma(a)
    bg = background_mask(rgb)
    D = darkness(L, 9)
    q = (R - G) / np.maximum(R - B, 1.0)
    hsv = cv2.cvtColor(rgb.astype(np.uint8), cv2.COLOR_RGB2HSV_FULL).astype(np.float32)
    Hd = hsv[..., 0] * (360.0 / 256.0)
    S = hsv[..., 1] / 255.0
    plain = (D < 14) & (L > 95) & ~bg
    lab, n = ndi.label(plain, structure=[[0, 1, 0], [1, 1, 1], [0, 1, 0]])
    idx = np.arange(1, n + 1)
    if n:
        mq = ndi.median(q, lab, idx)
        mh = ndi.median(Hd, lab, idx)
        ms = ndi.median(S, lab, idx)
        mb = ndi.median(B - R, lab, idx)
        ok = (mq > 0.53) & (mh < 31) & (ms > 0.15) & (ms < 0.66) & (mb < -25)
        cls = np.concatenate([[False], ok])
        seed = cls[lab]
    else:
        seed = np.zeros_like(bg)
    veto = (q < 0.45) | (B >= R - 8) | (S > 0.72) | (Hd > 45) & (Hd < 300)
    seed &= ~veto
    dark = L < 90
    core = cv2.morphologyEx(dark.astype(np.uint8), cv2.MORPH_OPEN,
                            cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))) > 0
    outline = cv2.dilate(core.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))) > 0
    rim = (B >= R - 5) & ~bg & (L > 90)
    skin = cv2.morphologyEx(seed.astype(np.uint8), cv2.MORPH_CLOSE,
                            cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))) > 0
    skin |= ndi.binary_fill_holes(skin) & ~veto
    skin &= ~bg & ~outline & ~rim
    # drop specks
    lab2, n2 = ndi.label(skin)
    if n2:
        sz = ndi.sum(np.ones_like(L), lab2, np.arange(1, n2 + 1))
        skin &= np.concatenate([[False], sz >= 200])[lab2]
    body = skin | ((outline | rim) & cv2.dilate(skin.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool))
    body &= ~bg
    # tan vs pale: hue ratio q smoothed over skin only
    w = skin.astype(np.float32)
    qq = np.where(skin, q, 0).astype(np.float32)
    num = cv2.GaussianBlur(qq, (0, 0), 4)
    den = cv2.GaussianBlur(w, (0, 0), 4)
    qsm = num / np.maximum(den, 1e-3)
    tan = skin & (qsm > 0.665)
    # knee band-aid: a small pale island at knee height (y 1450-1900) inside
    # tanned leg skin. Excluded (with its outline) from skin and body.
    bandaid = np.zeros_like(skin)
    lab3, n3 = ndi.label(skin & ~tan)
    for i in range(1, n3 + 1):
        yy, xx = np.nonzero(lab3 == i)
        if 300 < len(yy) < 20000 and 1450 < yy.mean() < 1900:
            bandaid[yy, xx] = True
    if bandaid.any():
        bandaid = cv2.dilate(ndi.binary_fill_holes(cv2.dilate(bandaid.astype(np.uint8), np.ones((5, 5), np.uint8)))
                             .astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))) > 0
        skin &= ~bandaid
        body &= ~bandaid
        tan &= ~bandaid
    return dict(bg=bg, outline=outline, rim=rim, skin=skin, body=body, tan=tan, bandaid=bandaid, D=D, L=L, q=q)


def protect_masks(shape, view, kind=None, chest=True):
    """Head/neck (all views) and front chest protect masks -> dict name->bool."""
    H, W = shape[:2]
    out = {}
    if view == 'front':
        out['head_neck'] = load_mask(FRONT_HEAD_MASK, shape)
        if chest:
            if os.path.exists(CHEST_MASK_V16):
                out['chest'] = load_mask(CHEST_MASK_V16, shape)
            else:
                m = np.zeros((H, W), bool)
                x0, y0, x1, y1 = FRONT_CHEST_BOX
                m[y0:y1, x0:x1] = True
                out['chest'] = m
    elif view in NECK_BASE_Y:
        m = np.zeros((H, W), bool)
        m[:NECK_BASE_Y[view], :] = True
        out['head_neck'] = m
    return out


# ------------------------------------------------- line cross-sections ----
def hessian_normals(L, pts, sigma=1.2):
    """Unit normals (across the line) at integer points (N,2 as x,y)."""
    Ls = ndi.gaussian_filter(np.asarray(L, np.float64), sigma)
    Lxx = ndi.correlate1d(ndi.correlate1d(Ls, [1, -2, 1], axis=1), [1, 2, 1], axis=0) / 4
    Lyy = ndi.correlate1d(ndi.correlate1d(Ls, [1, -2, 1], axis=0), [1, 2, 1], axis=1) / 4
    Lxy = ndi.correlate1d(ndi.correlate1d(Ls, [-1, 0, 1], axis=1), [-1, 0, 1], axis=0) / 4
    x = pts[:, 0].astype(int)
    y = pts[:, 1].astype(int)
    a, b, c = Lxx[y, x], Lxy[y, x], Lyy[y, x]
    # largest eigenvalue's eigenvector (dark line: large positive curvature across)
    tr = a + c
    det = a * c - b * b
    lam1 = tr / 2 + np.sqrt(np.maximum(tr * tr / 4 - det, 0))
    vx = b
    vy = lam1 - a
    alt = np.abs(vx) + np.abs(vy) < 1e-9
    vx = np.where(alt, lam1 - c, vx)
    vy = np.where(alt, b, vy)
    alt2 = np.abs(vx) + np.abs(vy) < 1e-9
    vx = np.where(alt2, 1.0, vx)
    vy = np.where(alt2, 0.0, vy)
    nrm = np.hypot(vx, vy)
    return np.stack([vx / nrm, vy / nrm], 1), lam1


def sample_lines(img, P, N, t):
    """Bilinear samples of img (H,W) or (H,W,C) at P + t*N. -> (n, T[, C])."""
    px = P[:, 0:1] + t[None, :] * N[:, 0:1]
    py = P[:, 1:2] + t[None, :] * N[:, 1:2]
    if img.ndim == 2:
        return ndi.map_coordinates(img, [py.ravel(), px.ravel()], order=1, mode='nearest').reshape(px.shape)
    return np.stack([ndi.map_coordinates(img[..., k], [py.ravel(), px.ravel()], order=1, mode='nearest')
                     .reshape(px.shape) for k in range(img.shape[2])], -1)


def refine_centres(L, P, N, half=2.0, step=0.05):
    """Move each point along its normal to the profile minimum (sub-pixel)."""
    t = np.arange(-half, half + step / 2, step)
    prof = sample_lines(L, P, N, t)
    k = np.argmin(prof, 1)
    k = np.clip(k, 1, len(t) - 2)
    r = np.arange(len(P))
    y0, y1, y2 = prof[r, k - 1], prof[r, k], prof[r, k + 1]
    den = y0 - 2 * y1 + y2
    with np.errstate(divide='ignore', invalid='ignore'):
        off = np.where(np.abs(den) > 1e-9, 0.5 * (y0 - y2) / den, 0.0)
    tm = t[k] + np.clip(off, -1, 1) * step
    return P + tm[:, None] * N, tm


def _walk(p, k, d, tol, step, flat_slope, flat_frac):
    """Index where the rise from the core at k (direction d) ends."""
    T = len(p)
    j = k
    smax = 0.0
    passed = False
    while 0 < j < T - 1 if d < 0 else j < T - 1:
        if d < 0 and j == 0:
            break
        dv = p[j + d] - p[j]
        if dv < -tol:
            break
        sl = dv / step
        if sl > smax:
            smax = sl
        elif smax > 0:
            passed = True
        if passed and sl < max(flat_slope, flat_frac * smax):
            break
        j += d
    return j


def measure_profiles(rgb, P, N, half=7.0, step=0.1, tol=0.6, min_depth=20.0, plateau=0.8,
                     plateau_tol=6.0, flat_slope=4.0, flat_frac=0.08, L=None):
    """Cross-section metrics of dark lines at sub-pixel centres P with normals N.

    For each profile (luma, bilinear, step 0.1 px):
      core     the minimum within +-1.5 px of the centre
      sides    walk outwards while the profile keeps rising (tol 0.6/step),
               past the steepest point, until the slope flattens below
               max(flat_slope levels/px, flat_frac * steepest slope): that is
               the side's skin level (slow skin shading is not followed). The
               side is valid when the skin level then holds (within
               plateau_tol levels) for `plateau` px further out (no second
               line touching).
      depth    side skin level - core (per side)
      ew       10-90 % rise distance per side (px), on the monotone envelope
      fwhm     distance between the 50 % points of the two sides (px)
      area     integral of (linear skin baseline - profile) (levels*px)
    Returns dict of arrays (n,), invalid profiles flagged by ok=False.
    """
    a = rgb.astype(np.float64)
    if L is None:
        L = luma(a)
    t = np.arange(-half, half + step / 2, step)
    T = len(t)
    c0 = int(round(half / step))
    prof = sample_lines(L, P, N, t)
    n = len(P)
    w15 = int(round(1.5 / step))
    sub = prof[:, c0 - w15:c0 + w15 + 1]
    kc = np.argmin(sub, 1) + c0 - w15
    Lc = prof[np.arange(n), kc]
    out = {k: np.full(n, np.nan) for k in ('Lc', 'bgl', 'bgr', 'ewl', 'ewr', 'fwhm', 'area', 'tl', 'tr', 'tc')}
    ok = np.zeros(n, bool)
    pl = int(round(plateau / step))
    for i in range(n):
        p = prof[i]
        k = kc[i]
        kl = _walk(p, k, -1, tol, step, flat_slope, flat_frac)
        kr = _walk(p, k, +1, tol, step, flat_slope, flat_frac)
        if kl - pl < 0 or kr + pl > T - 1:
            continue
        bl, br = p[kl], p[kr]
        if np.abs(p[kl - pl:kl] - bl).max() > plateau_tol or np.abs(p[kr + 1:kr + pl + 1] - br).max() > plateau_tol:
            continue
        dl, dr = bl - p[k], br - p[k]
        if min(dl, dr) < min_depth:
            continue
        # left rise, outward from core: envelope
        segl = np.maximum.accumulate(p[kl:k + 1][::-1])     # from core outward
        tlv = t[kl:k + 1][::-1]
        segr = np.maximum.accumulate(p[k:kr + 1])
        trv = t[k:kr + 1]

        def cross(seg, tv, lev):
            jj = np.nonzero(seg >= lev)[0]
            if len(jj) == 0:
                return np.nan
            j1 = jj[0]
            if j1 == 0:
                return tv[0]
            f = (lev - seg[j1 - 1]) / max(seg[j1] - seg[j1 - 1], 1e-9)
            return tv[j1 - 1] + f * (tv[j1] - tv[j1 - 1])
        lo = p[k]
        l10, l90, l50 = cross(segl, tlv, lo + 0.1 * dl), cross(segl, tlv, lo + 0.9 * dl), cross(segl, tlv, lo + 0.5 * dl)
        r10, r90, r50 = cross(segr, trv, lo + 0.1 * dr), cross(segr, trv, lo + 0.9 * dr), cross(segr, trv, lo + 0.5 * dr)
        base = bl + (br - bl) * (t[kl:kr + 1] - t[kl]) / max(t[kr] - t[kl], 1e-9)
        area = float(np.sum(base - p[kl:kr + 1]) * step)
        out['Lc'][i] = lo
        out['bgl'][i], out['bgr'][i] = bl, br
        out['ewl'][i], out['ewr'][i] = abs(l90 - l10), abs(r90 - r10)
        out['fwhm'][i] = r50 - l50
        out['area'][i] = area
        out['tl'][i], out['tr'][i], out['tc'][i] = t[kl], t[kr], t[k]
        ok[i] = True
    out['ok'] = ok
    # colours: core and the two skin ends
    tc = np.nan_to_num(out['tc'])
    Pc = P + tc[:, None] * N
    out['core_rgb'] = np.stack([ndi.map_coordinates(a[..., ch], [Pc[:, 1], Pc[:, 0]], order=1, mode='nearest')
                                for ch in range(3)], 1)
    Pl = P + np.nan_to_num(out['tl'])[:, None] * N
    Pr = P + np.nan_to_num(out['tr'])[:, None] * N
    sl = np.stack([ndi.map_coordinates(a[..., ch], [Pl[:, 1], Pl[:, 0]], order=1, mode='nearest') for ch in range(3)], 1)
    sr = np.stack([ndi.map_coordinates(a[..., ch], [Pr[:, 1], Pr[:, 0]], order=1, mode='nearest') for ch in range(3)], 1)
    out['skin_rgb'] = (sl + sr) / 2
    out['P'] = P
    out['N'] = N
    return out


def skeleton_points(cand, min_area=6, junction_clear=2):
    """Skeleton pixels of a candidate mask, junction neighbourhoods removed.

    Returns (pts (n,2) x,y int, skel bool, deg int array)."""
    from skimage.morphology import skeletonize, remove_small_objects
    c = remove_small_objects(cand.astype(bool), max_size=max(min_area - 1, 0))
    sk = skeletonize(c)
    nb = ndi.convolve(sk.astype(np.uint8), np.ones((3, 3), np.uint8), mode='constant') - sk
    deg = np.where(sk, nb, 0)
    junc = sk & (deg > 2)
    if junction_clear > 0 and junc.any():
        jz = cv2.dilate(junc.astype(np.uint8), np.ones((2 * junction_clear + 1,) * 2, np.uint8)) > 0
    else:
        jz = np.zeros_like(sk)
    good = sk & ~jz
    ys, xs = np.nonzero(good)
    return np.stack([xs, ys], 1), sk, deg


def detect_lines(rgb, region, dthr=25.0, L=None, D=None):
    """Interior line candidates within `region` (bool). Returns pts, normals."""
    if L is None:
        L = luma(rgb.astype(np.float64))
    if D is None:
        D = darkness(L, 9)
    cand = (D > dthr) & region
    pts, sk, deg = skeleton_points(cand)
    if len(pts) == 0:
        return pts, np.zeros((0, 2)), sk
    Nn, lam = hessian_normals(L, pts)
    keep = lam > 0
    return pts[keep], Nn[keep], sk


def line_stats(m, ink_L=None, sel=None):
    """Summaries of measure_profiles output (valid profiles only)."""
    ok = m['ok'] if sel is None else (m['ok'] & sel)
    if ok.sum() == 0:
        return dict(n=0)
    ew = np.concatenate([m['ewl'][ok], m['ewr'][ok]])
    depth = np.minimum(m['bgl'][ok], m['bgr'][ok]) - m['Lc'][ok]
    skinL = (m['bgl'][ok] + m['bgr'][ok]) / 2
    res = dict(
        n=int(ok.sum()),
        edge_w_median=float(np.median(ew)), edge_w_p25=float(np.percentile(ew, 25)),
        edge_w_p75=float(np.percentile(ew, 75)),
        fwhm_median=float(np.median(m['fwhm'][ok])), fwhm_p90=float(np.percentile(m['fwhm'][ok], 90)),
        depth_median=float(np.median(depth)),
        core_L_median=float(np.median(m['Lc'][ok])), core_L_p10=float(np.percentile(m['Lc'][ok], 10)),
        skin_L_median=float(np.median(skinL)),
    )
    if ink_L is not None:
        cov = m['area'][ok] / np.maximum(skinL - ink_L, 10)
        res['cov_w_median'] = float(np.median(cov))
        res['cov_w_p90'] = float(np.percentile(cov, 90))
    return res


def ink_estimate(m, sel=None, frac=0.15):
    """Full-coverage ink colour: core RGB of the darkest `frac` of profiles
    among the wider ones (fwhm >= 1.6 px, so the core pixel is fully inked)."""
    ok = m['ok'] if sel is None else (m['ok'] & sel)
    wide = ok & (m['fwhm'] >= 1.6)
    if wide.sum() < 20:
        wide = ok
    if wide.sum() == 0:
        return None
    Lc = m['Lc'][wide]
    thr = np.percentile(Lc, frac * 100)
    pick = wide.copy()
    pick[wide] = Lc <= thr
    rgb = np.median(m['core_rgb'][pick], 0)
    return dict(rgb=[float(v) for v in rgb], L=float(luma(rgb)), n=int(pick.sum()))


# ----------------------------------------------------------- skeleton paths
def trace_paths(sk):
    """Split a skeleton into simple paths (lists of (x,y)) between end points
    and junctions. Returns list of dict(path=np.array(n,2), ends=(deg0,degN))."""
    sk = sk.astype(bool).copy()
    H, W = sk.shape
    nb = ndi.convolve(sk.astype(np.uint8), np.ones((3, 3), np.uint8), mode='constant') - sk
    deg = np.where(sk, nb, 0)
    node = sk & (deg != 2)
    visited = np.zeros_like(sk)
    offs = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
    paths = []

    def nbrs(y, x):
        for dy, dx in offs:
            yy, xx = y + dy, x + dx
            if 0 <= yy < H and 0 <= xx < W and sk[yy, xx]:
                yield yy, xx
    ys, xs = np.nonzero(node)
    for y0, x0 in zip(ys, xs):
        for y1, x1 in nbrs(y0, x0):
            if visited[y1, x1] and not node[y1, x1]:
                continue
            path = [(x0, y0)]
            py, px = y0, x0
            cy, cx = y1, x1
            while True:
                path.append((cx, cy))
                if node[cy, cx]:
                    break
                visited[cy, cx] = True
                nxt = None
                for yy, xx in nbrs(cy, cx):
                    if (yy, xx) != (py, px) and not (visited[yy, xx] and not node[yy, xx]):
                        if nxt is None or (abs(yy - cy) + abs(xx - cx) == 1):
                            nxt = (yy, xx)
                if nxt is None:
                    break
                py, px = cy, cx
                cy, cx = nxt
            if len(path) >= 2:
                key = (min(path[0], path[-1]), max(path[0], path[-1]), len(path))
                paths.append(dict(path=np.array(path, float), d0=int(deg[path[0][1], path[0][0]]),
                                  d1=int(deg[path[-1][1], path[-1][0]]), key=key))
    # isolated loops (no nodes)
    rest = sk & ~visited & ~node
    lab, n = ndi.label(rest, np.ones((3, 3)))
    for i in range(1, n + 1):
        yy, xx = np.nonzero(lab == i)
        if len(yy) < 8:
            continue
        comp = set(zip(yy.tolist(), xx.tolist()))
        cy, cx = yy[0], xx[0]
        order = [(cx, cy)]
        seen_l = {(cy, cx)}
        while True:
            nxt = None
            for dy, dx in offs:
                q = (cy + dy, cx + dx)
                if q in comp and q not in seen_l:
                    if nxt is None or abs(dy) + abs(dx) == 1:
                        nxt = q
            if nxt is None:
                break
            seen_l.add(nxt)
            cy, cx = nxt
            order.append((cx, cy))
        paths.append(dict(path=np.array(order, float), d0=2, d1=2, key=None))
    # dedupe paths found from both ends
    seen = set()
    out = []
    for p in paths:
        if p['key'] is not None:
            if p['key'] in seen:
                continue
            seen.add(p['key'])
        out.append(p)
    return out


# ------------------------------------------------------------ geometry ----
def _catmull_rom(P, n_per=24, alpha=0.5):
    P = np.asarray(P, float)
    if len(P) < 3:
        return P
    ext = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        t0 = 0.0
        t1 = t0 + max(np.linalg.norm(p1 - p0), 1e-6) ** alpha
        t2 = t1 + max(np.linalg.norm(p2 - p1), 1e-6) ** alpha
        t3 = t2 + max(np.linalg.norm(p3 - p2), 1e-6) ** alpha
        tt = np.linspace(t1, t2, n_per, endpoint=False)[:, None]
        A1 = (t1 - tt) / (t1 - t0) * p0 + (tt - t0) / (t1 - t0) * p1
        A2 = (t2 - tt) / (t2 - t1) * p1 + (tt - t1) / (t2 - t1) * p2
        A3 = (t3 - tt) / (t3 - t2) * p2 + (tt - t2) / (t3 - t2) * p3
        B1 = (t2 - tt) / (t2 - t0) * A1 + (tt - t0) / (t2 - t0) * A2
        B2 = (t3 - tt) / (t3 - t1) * A2 + (tt - t1) / (t3 - t1) * A3
        out.append((t2 - tt) / (t2 - t1) * B1 + (tt - t1) / (t2 - t1) * B2)
    out.append(P[-1:])
    return np.vstack(out)


def _bezier(P, n_per=64):
    P = np.asarray(P, float)
    if (len(P) - 1) % 3 != 0 or len(P) < 4:
        raise ValueError('bezier needs 3n+1 control points (P0 C1 C2 P1 C1 C2 P2 ...)')
    out = []
    t = np.linspace(0, 1, n_per, endpoint=False)[:, None]
    for i in range(0, len(P) - 1, 3):
        p0, c1, c2, p1 = P[i], P[i + 1], P[i + 2], P[i + 3]
        out.append((1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * c1 + 3 * (1 - t) * t ** 2 * c2 + t ** 3 * p1)
    out.append(P[-1:])
    return np.vstack(out)


def curve_points(item, spacing=0.05):
    """Dense centreline (n,2) at ~`spacing` px arc-length steps, and s (n,)."""
    P = np.asarray(item.get('points') or item.get('bezier') or item.get('polyline'), float)
    kind = item.get('curve', 'bezier' if 'bezier' in item else 'polyline')
    if kind == 'bezier':
        C = _bezier(P)
    elif kind in ('spline', 'catmull'):
        C = _catmull_rom(P)
    else:
        C = P
    if len(C) == 1:
        return C, np.zeros(1)
    seg = np.linalg.norm(np.diff(C, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    total = s[-1]
    if total <= 0:
        return C[:1], np.zeros(1)
    m = max(int(math.ceil(total / spacing)) + 1, 2)
    ss = np.linspace(0, total, m)
    x = np.interp(ss, s, C[:, 0])
    y = np.interp(ss, s, C[:, 1])
    return np.stack([x, y], 1), ss


def width_profile(item, s, default_taper=None):
    """Full stroke width (px) at arc lengths s.

    Accepted forms:
      "width": 2.0                         constant
      "width": [start, peak, end]           cosine ease start->peak->end,
                                            peak at "peak_at" (fraction, 0.5)
      "width": {"start":..,"peak":..,"end":.., "peak_at":0.5,
                "taper_in": px, "taper_out": px, "shape": "cos"|"linear"|"sqrt"}
                with taper_in/out: rises over taper_in px, plateau, falls
                over the last taper_out px.
      "widths": [w0, w1, ... wn]            at equal arc-length fractions
                                            (smooth PCHIP interpolation)
    """
    total = s[-1] if len(s) else 0.0
    u = s / total if total > 0 else np.zeros_like(s)
    if 'widths' in item:
        from scipy.interpolate import PchipInterpolator
        w = np.asarray(item['widths'], float)
        if len(w) == 1:
            return np.full_like(s, w[0])
        x = np.linspace(0, 1, len(w))
        return np.maximum(PchipInterpolator(x, w)(u), 0)
    W = item.get('width', default_taper if default_taper is not None else 2.0)
    if np.isscalar(W):
        return np.full_like(s, float(W))
    if isinstance(W, (list, tuple)):
        W = dict(start=W[0], peak=W[1], end=W[2] if len(W) > 2 else W[0])
    st, pk, en = float(W.get('start', 0.3)), float(W.get('peak', 2.0)), float(W.get('end', W.get('start', 0.3)))
    shape = W.get('shape', 'cos')

    def ease(v):
        v = np.clip(v, 0, 1)
        if shape == 'linear':
            return v
        if shape == 'sqrt':
            return np.sqrt(v)
        if shape == 'pow':
            return v ** float(W.get('power', 0.7))
        return 0.5 - 0.5 * np.cos(np.pi * v)
    if 'taper_in' in W or 'taper_out' in W:
        ti = float(W.get('taper_in', total / 2))
        to = float(W.get('taper_out', total / 2))
        ti = min(ti, total)
        to = min(to, total)
        w = np.full_like(s, pk)
        if ti > 0:
            w = np.where(s < ti, st + (pk - st) * ease(s / ti), w)
        if to > 0:
            r = total - s
            w = np.where(r < to, np.minimum(w, en + (pk - en) * ease(r / to)), w)
        return w
    pa = float(W.get('peak_at', 0.5))
    pa = min(max(pa, 1e-3), 1 - 1e-3)
    return np.where(u <= pa, st + (pk - st) * ease(u / pa), en + (pk - en) * ease((1 - u) / (1 - pa)))


def stroke_coverage(C, w, shape, ss=4, filt='box'):
    """Anti-aliased coverage (H,W float 0..1) of a variable-width stroke.

    C: dense centreline (n,2) base px; w: full widths (n,). The stroke is the
    union of discs radius w/2 along C. Evaluated at ss x ss sub-pixels with a
    1-sub-pixel linear edge ramp, then box-averaged (or Lanczos) to base px.
    """
    H, W = shape[:2]
    r = np.asarray(w, float) / 2.0
    keep = r > 1e-4
    if keep.sum() == 0:
        return np.zeros((H, W), np.float32), None
    rmax = r.max()
    x0 = int(math.floor(C[:, 0].min() - rmax - 2))
    x1 = int(math.ceil(C[:, 0].max() + rmax + 2))
    y0 = int(math.floor(C[:, 1].min() - rmax - 2))
    y1 = int(math.ceil(C[:, 1].max() + rmax + 2))
    x0, y0 = max(x0, 0), max(y0, 0)
    x1, y1 = min(x1, W - 1), min(y1, H - 1)
    if x1 < x0 or y1 < y0:
        return np.zeros((H, W), np.float32), None
    bw, bh = x1 - x0 + 1, y1 - y0 + 1
    gx = x0 - 0.5 + (np.arange(bw * ss) + 0.5) / ss
    gy = y0 - 0.5 + (np.arange(bh * ss) + 0.5) / ss
    XX, YY = np.meshgrid(gx, gy)
    Q = np.stack([XX.ravel(), YY.ravel()], 1)
    tree = cKDTree(C[keep])
    rk = r[keep]
    k = min(6, keep.sum())
    d, idx = tree.query(Q, k=k, distance_upper_bound=rmax + 2.0 / ss)
    if k == 1:
        d, idx = d[:, None], idx[:, None]
    valid = np.isfinite(d)
    idx = np.where(valid, idx, 0)
    val = np.where(valid, rk[idx] - d, -1e9).max(1)
    cov_hi = np.clip(val * ss + 0.5, 0.0, 1.0).reshape(bh * ss, bw * ss).astype(np.float32)
    cov = downsample(cov_hi, ss, filt)
    out = np.zeros((H, W), np.float32)
    out[y0:y1 + 1, x0:x1 + 1] = cov
    return out, (x0, y0, x1, y1)


def downsample(hi, ss, filt='box'):
    h, w = hi.shape[0] // ss, hi.shape[1] // ss
    if filt == 'lanczos':
        return np.clip(cv2.resize(hi, (w, h), interpolation=cv2.INTER_LANCZOS4), 0, 1)
    return hi[:h * ss, :w * ss].reshape(h, ss, w, ss).mean((1, 3))


def polygon_coverage(poly, shape, ss=4, filt='box'):
    """AA coverage of a filled polygon (list of (x,y) base px)."""
    H, W = shape[:2]
    P = np.asarray(poly, float)
    x0 = max(int(math.floor(P[:, 0].min())) - 2, 0)
    y0 = max(int(math.floor(P[:, 1].min())) - 2, 0)
    x1 = min(int(math.ceil(P[:, 0].max())) + 2, W - 1)
    y1 = min(int(math.ceil(P[:, 1].max())) + 2, H - 1)
    bw, bh = x1 - x0 + 1, y1 - y0 + 1
    hi = np.zeros((bh * ss, bw * ss), np.uint8)
    # sub-pixel centre of hi-res pixel j is at x0 - 0.5 + (j + 0.5)/ss, so the
    # hi-res coordinate of base x is (x - x0 + 0.5) * ss - 0.5
    shift = 4
    hp = ((P - [x0, y0] + 0.5) * ss - 0.5) * (1 << shift)
    cv2.fillPoly(hi, [np.rint(hp).astype(np.int32)], 255, lineType=cv2.LINE_8, shift=shift)
    cov = downsample(hi.astype(np.float32) / 255.0, ss, filt)
    out = np.zeros((H, W), np.float32)
    out[y0:y1 + 1, x0:x1 + 1] = cov
    return out


def feather(cov, radius):
    if radius <= 0:
        return cov
    return cv2.GaussianBlur(cov, (0, 0), radius / 2.0)


# ---------------------------------------------------------- compositing ----
def composite_layer(base_rgb, layer_rgba):
    """Final composite: PIL alpha_composite of the 8-bit straight-alpha layer
    over the opaque base. Pixels with alpha 0 are returned unchanged."""
    b = Image.fromarray(base_rgb.astype(np.uint8)).convert('RGBA')
    l = Image.fromarray(layer_rgba.astype(np.uint8), 'RGBA')
    out = np.array(Image.alpha_composite(b, l).convert('RGB'))
    a0 = layer_rgba[..., 3] == 0
    out[a0] = base_rgb[a0]
    return out


def crop_sheet(base, comp, boxes, scale=3, max_w=1800, label=None, pad_lab=18):
    """Side-by-side nearest-neighbour crops (base | composite) for each box."""
    from PIL import ImageDraw
    tiles = []
    for i, (x0, y0, x1, y1) in enumerate(boxes):
        a = Image.fromarray(base[y0:y1, x0:x1]).resize(((x1 - x0) * scale, (y1 - y0) * scale), Image.NEAREST)
        b = Image.fromarray(comp[y0:y1, x0:x1]).resize(((x1 - x0) * scale, (y1 - y0) * scale), Image.NEAREST)
        t = Image.new('RGB', (a.width * 2 + 6, a.height + pad_lab), (40, 40, 40))
        t.paste(a, (0, pad_lab))
        t.paste(b, (a.width + 6, pad_lab))
        d = ImageDraw.Draw(t)
        d.text((4, 3), f'#{i} box x{x0}-{x1} y{y0}-{y1}  base | composite  {scale}x', fill=(255, 255, 0))
        tiles.append(t)
    cur, row, rows = [], [], []
    # simple row packing
    x = 0
    for t in tiles:
        if row and x + t.width > max_w:
            rows.append(row)
            row, x = [], 0
        row.append(t)
        x += t.width + 6
    if row:
        rows.append(row)
    for r in rows:
        w = sum(t.width for t in r) + 6 * (len(r) - 1)
        h = max(t.height for t in r)
        im = Image.new('RGB', (w, h), (25, 25, 25))
        xx = 0
        for t in r:
            im.paste(t, (xx, 0))
            xx += t.width + 6
        cur.append(im)
    return cur


# ------------------------------------------------ shared line measurement --
EDGE_BINS = [0.0, 1.4, 1.9, 2.6, 99.0]      # FWHM bins for like-for-like edge comparison


def interior_region(fm, protect=None, erode=4):
    """Skin eroded `erode` px (outline AA / rim never count), minus protect."""
    reg = fm['skin'].copy()
    if erode:
        reg = cv2.erode(reg.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * erode + 1,) * 2)) > 0
    if protect is not None:
        if isinstance(protect, dict):
            for m in protect.values():
                reg &= ~m
        else:
            reg &= ~protect
    return reg


def line_components(cand, min_len=12, max_meanw=4.0):
    """Keep candidate components that are line-like (skeleton >= min_len px,
    area / skeleton length <= max_meanw px): rejects freckle dots."""
    from skimage.morphology import skeletonize
    lab, n = ndi.label(cand, np.ones((3, 3)))
    if n == 0:
        return cand & False
    sk = skeletonize(cand)
    idx = np.arange(1, n + 1)
    area = ndi.sum(np.ones(cand.shape), lab, idx)
    sl = ndi.sum(sk, lab, idx)
    ok = (sl >= min_len) & (area / np.maximum(sl, 1) <= max_meanw)
    return np.concatenate([[False], ok])[lab]


def measure_region(rgb, region, L=None, D=None, dthr=25.0, line_like=True, min_len=12):
    """Detect interior lines inside `region` and measure their cross-sections.
    The one routine used for v14's reference (measure_style.py) and for new
    strokes (gate.py). Returns (m, pts, cand)."""
    a = rgb.astype(np.float64)
    if L is None:
        L = luma(a)
    if D is None:
        D = darkness(L, 9)
    cand = (D > dthr) & region
    if line_like:
        cand = line_components(cand, min_len=min_len)
    pts, sk, deg = skeleton_points(cand, min_area=6)
    if len(pts) == 0:
        return None, pts, cand
    Nn, lam = hessian_normals(L, pts)
    keep = lam > 0
    pts, Nn = pts[keep], Nn[keep]
    if len(pts) == 0:
        return None, pts, cand
    P, _ = refine_centres(L, pts.astype(float), Nn)
    m = measure_profiles(a, P, Nn, L=L)
    return m, pts, cand


def edge_by_fwhm(m, sel=None, bins=EDGE_BINS):
    """Median 10-90 edge width per FWHM bin -> list of (median or None, n)."""
    ok = m['ok'] if sel is None else (m['ok'] & sel)
    out = []
    for b0, b1 in zip(bins[:-1], bins[1:]):
        s = ok & (m['fwhm'] >= b0) & (m['fwhm'] < b1)
        ew = np.concatenate([m['ewl'][s], m['ewr'][s]])
        out.append((float(np.median(ew)) if len(ew) else None, int(s.sum())))
    return out
