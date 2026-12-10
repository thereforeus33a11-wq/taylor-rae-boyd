#!/usr/bin/env python3
"""level_B.py - level the head of the FRONT display view and remove the small turn.

usage:  python3 level_B.py IN.png OUT.png [--debug DIR] [--resample lanczos1x|cubic4x]

Method B = method A (head roll) + straight ahead:
  1. split the picture into a head layer (hair, face, ears + ear pieces, nape tips,
     strand top) and a fixed layer (neck, choker, shoulders, tee, background, free strand)
  2. rotate the head layer about the chin/neck pivot so the eye line is level
  3. in the levelled frame, a smooth local warp moves the nose/septum/mouth/bites/chin
     cluster onto the face-oval axis, and a tiny iris-only warp centres the gaze
     (rotation and warps are composed into ONE resample)
  4. fixed layer: background under the old head is rebuilt from a smooth plane + the
     image's own mottle; the neck strip under the jaw is stretched column by column
     to meet the new jaw line
  5. the long strand is re-hung plumb (row shift of its own pixels), its old path is
     refilled, and it is composited on top
Everything outside the head / strand / fill masks is byte-identical to the input.
All coordinates are for the 1664x2496 front view.
"""
import argparse, json, os, sys
import numpy as np
import cv2
from PIL import Image

# ---------------------------------------------------------------- parameters
P = dict(
    pivot=(846.0, 500.0),
    angle_deg=5.75,            # clockwise on screen (image-right side goes down); measured 5.58 (5.2-5.9), eyes 5.9-6.1
    roi=(520, 0, 1180, 640),   # x0,y0,x1,y1 working box
    head_ycut=522,
    choker_end_body=[(794, 801, 505), (895, 902, 502)],             # head layer never goes below this row (outside the neck)
    neck_x=(802, 894),         # neck columns incl. the two neck outlines (jaw line above, neck skin below)
    # feature cluster shift (levelled frame): nose, septum, mouth, bites, chin
    feat_dx=5.0,
    feat_x=(820.0, 878.0),     # plateau (full shift) columns, face rows (y <= feat_ychin[0])
    feat_xtaper=(52.0, 50.0),  # taper widths to the cheek outlines (left, right)
    feat_ychin=(470.0, 490.0), # between these rows the plateau narrows to the chin ...
    feat_x_chin=(836.0, 860.0),
    feat_x0_chin=(805.0, 892.0),  # ... and the shift falls to 0 at the jaw/neck corners (neck outlines)
    feat_y=(400.0, 600.0),     # plateau rows (bottom open: head alpha ends at the jaw)
    feat_ytaper=17.0,          # taper above the plateau (toward the eyes)
    # gaze: shift both irises (levelled frame)
    eye_dx=-2.0,
    eyes=[  # iris centre, r, outer corner x, inner corner x  (levelled frame)
        dict(c=(788.3, 369.2), r=14.0, xa=750.3, xb=814.4),
        dict(c=(911.8, 369.2), r=12.6, xa=881.2, xb=946.4),
    ],
    eye_yhalf=(24.0, 17.0),    # plateau above / below the iris centre
    eye_ytaper=10.0,
    # strand
    strand_join_y=352,         # original row where the re-hung strand takes over
    strand_x=954.5,            # plumb centre x (the strand's right edge just meets the levelled lobe hoop, as before)
    strand_plumb_from=425.0,   # new-frame row where it is fully plumb
    strand_split_y=438,        # orig row: above, the hole behind the strand is filled from the ear side; below, it is background
    strand_pad=1.1, strand_pad_hoop=0.4, hoop_rows=(404, 448),
    strand_curl_y=548,         # below this row (orig) the curl is translated rigidly
    catch_box=(766, 367, 781, 381),  # his right pupil catchlight in the input
)

def load(p):
    return np.asarray(Image.open(p).convert('RGB')).astype(np.float32)

def save(p, a):
    Image.fromarray(np.clip(np.rint(a), 0, 255).astype(np.uint8)).save(p)

def lum(a):
    return a.mean(axis=2)

# ---------------------------------------------------------------- geometry
def rot_mats(P):
    th = np.deg2rad(P['angle_deg']); c, s = np.cos(th), np.sin(th)
    px, py = P['pivot']
    # old -> new (image coords, y down; positive = clockwise on screen)
    A = np.array([[c, -s, px - c * px + s * py], [s, c, py - s * px - c * py]])
    Ai = cv2.invertAffineTransform(A)
    return A, Ai

def apply_aff(A, x, y):
    return A[0, 0] * x + A[0, 1] * y + A[0, 2], A[1, 0] * x + A[1, 1] * y + A[1, 2]

def smooth_step(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)

def ramp(v, a, b, ta, tb):
    """1 on [a,b], cosine-ish smoothstep down to 0 over ta below a and tb above b"""
    up = smooth_step((v - (a - ta)) / max(ta, 1e-6))
    dn = smooth_step(((b + tb) - v) / max(tb, 1e-6))
    return np.minimum(up, dn)

def feature_field(X, Y, P):
    """forward displacement (dx only) in the levelled frame"""
    d = np.zeros_like(X)
    u = smooth_step((Y - P['feat_ychin'][0]) / (P['feat_ychin'][1] - P['feat_ychin'][0]))
    a = P['feat_x'][0] * (1 - u) + P['feat_x_chin'][0] * u
    b = P['feat_x'][1] * (1 - u) + P['feat_x_chin'][1] * u
    a0 = (P['feat_x'][0] - P['feat_xtaper'][0]) * (1 - u) + P['feat_x0_chin'][0] * u
    b0 = (P['feat_x'][1] + P['feat_xtaper'][1]) * (1 - u) + P['feat_x0_chin'][1] * u
    up = smooth_step((X - a0) / (a - a0)); dn = smooth_step((b0 - X) / (b0 - b))
    fx = np.minimum(up, dn)
    fy = ramp(Y, P['feat_y'][0], P['feat_y'][1], P['feat_ytaper'], 1.0)
    d += P['feat_dx'] * fx * fy
    for e in P['eyes']:
        cx, cy = e['c']; r = e['r'] + 2.0
        a0, b0 = cx - r, cx + r
        gx = ramp(X, a0, b0, a0 - e['xa'], e['xb'] - b0)
        gy = ramp(Y, cy - P['eye_yhalf'][0], cy + P['eye_yhalf'][1], P['eye_ytaper'], P['eye_ytaper'])
        d += P['eye_dx'] * gx * gy
    return d

def inverse_map(P, H, W, box, scale=1):
    """for output pixels in box (at 'scale'), source coords in the ORIGINAL image (1x units)"""
    x0, y0, x1, y1 = box
    xs = (np.arange(x0 * scale, x1 * scale) + 0.5) / scale - 0.5
    ys = (np.arange(y0 * scale, y1 * scale) + 0.5) / scale - 0.5
    X, Y = np.meshgrid(xs, ys)
    q = X.copy()
    for _ in range(6):                     # invert q + D(q) = p  (dx only)
        q = X - feature_field(q, Y, P)
    A, Ai = rot_mats(P)
    sx, sy = apply_aff(Ai, q, Y)
    return sx.astype(np.float32), sy.astype(np.float32)

# ---------------------------------------------------------------- background model
def bg_model(I, P):
    x0, y0, x1, y1 = P['roi']
    sub = I[y0:y1, x0:x1]
    H, W = sub.shape[:2]
    # far-from-head sample region: global bg colour test
    med = np.median(I[0:200, 0:300].reshape(-1, 3), axis=0)
    cand = (np.abs(sub - med).max(axis=2) < 14)
    # polynomial (deg 3) fit per channel on candidates, two passes
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u, v = xx / W, yy / H
    terms = [np.ones_like(u), u, v, u * u, u * v, v * v, u ** 3, u * u * v, u * v * v, v ** 3]
    M = np.stack([t.ravel() for t in terms], 1)
    Bp = np.zeros_like(sub)
    m = cand.ravel()
    for it in range(2):
        for ch in range(3):
            coef, *_ = np.linalg.lstsq(M[m], sub[..., ch].ravel()[m], rcond=None)
            Bp[..., ch] = (M @ coef).reshape(H, W)
        m = (np.abs(sub - Bp).max(axis=2) < 7).ravel()
    # local correction: normalised convolution of residual over bg pixels (sigma 18)
    bgm = (np.abs(sub - Bp).max(axis=2) < 7).astype(np.float32)
    res = (sub - Bp) * bgm[..., None]
    k = (0, 0)
    num = cv2.GaussianBlur(res, k, 18)
    den = cv2.GaussianBlur(bgm, k, 18)[..., None]
    Bl = Bp + num / np.maximum(den, 0.05) * np.clip(den / 0.05, 0, 1)
    B = I.copy()
    B[y0:y1, x0:x1] = Bl
    return B

def bg_texture(I, B, P, shape_box):
    """mottle residual taken from a pure-background block, tiled with mirroring"""
    src = (I[20:620, 40:500] - B[20:620, 40:500]) if False else None
    # residual of a far block against its own smooth fit
    blk = I[20:600, 30:480]
    sm = cv2.GaussianBlur(blk, (0, 0), 18)
    res = blk - sm
    x0, y0, x1, y1 = shape_box
    h, w = y1 - y0, x1 - x0
    rh, rw = res.shape[:2]
    reps_y = int(np.ceil(h / rh)) + 1; reps_x = int(np.ceil(w / rw)) + 1
    tile = np.concatenate([res, res[::-1]], 0)
    tile = np.concatenate([tile, tile[:, ::-1]], 1)
    tile = np.tile(tile, (reps_y, reps_x, 1))
    return tile[:h, :w]

# ---------------------------------------------------------------- segmentation
def neck_lines(I, P):
    """jaw bottom (first neck-skin row) and choker top per neck column"""
    L = lum(I)
    xa, xb = P['neck_x']
    jb = {}; ch = {}
    for x in range(xa, xb + 1):
        col = L[:, x]
        y = 468
        if 812 < x < 870: y = 480          # below the lip studs
        while True:
            while y < 530 and col[y] >= 95: y += 1
            ys = y
            while y < 545 and col[y] < 95: y += 1
            if y >= 530 or col[y] < 165 or y - ys > 9: break   # neck skin follows the jaw line
        run = y - ys
        jb[x] = y if run <= 9 else None
        # choker top: first row below jaw where 6 rows stay < 55
        yc = (jb[x] or ys) + 2
        found = None
        while yc < 560:
            if np.all(col[yc:yc + 6] < 55): found = yc; break
            yc += 1
        ch[x] = found if (found is not None and found > 500 and jb[x] is not None) else None
    xs = np.arange(xa, xb + 1)
    def fill(d):
        v = np.array([np.nan if d[x] is None else d[x] for x in xs], float)
        ok = ~np.isnan(v)
        return np.interp(xs, xs[ok], v[ok])
    return xs, fill(jb), fill(ch)

def strand_track(I, y0=334, y1=600, c0=954.0):
    a = I; L = lum(a); R, G, Bc = a[..., 0], a[..., 1], a[..., 2]
    white = (L > 190) & (np.abs(R - Bc) < 35)
    crim = (R > 90) & (G < 75) & (R - G > 50)
    core = white | crim
    c = float(c0); rows = {}
    for y in range(y0, y1):
        xs = np.arange(int(c) - 7, int(c) + 8)
        m = core[y, xs]
        if m.sum() == 0:
            continue
        idx = np.where(m)[0]; k = idx[np.argmin(np.abs(xs[idx] - c))]
        l = k; r = k
        while l - 1 >= 0 and m[l - 1]: l -= 1
        while r + 1 < len(m) and m[r + 1]: r += 1
        xl, xr = xs[l], xs[r]
        while core[y, xl - 1] and xl - 1 > c - 14: xl -= 1
        while core[y, xr + 1] and xr + 1 < c + 14: xr += 1
        ol = xl - 4 + int(np.argmin(L[y, xl - 4:xl]))
        orr = xr + 1 + int(np.argmin(L[y, xr + 1:xr + 5]))
        rows[y] = (ol, orr)
        c = 0.5 * (ol + orr)
    return rows

def strand_fit(I, P):
    rows = strand_track(I)
    ys = np.array(sorted(rows)); ol = np.array([rows[y][0] for y in ys]); orr = np.array([rows[y][1] for y in ys])
    c = (ol + orr) / 2.0; w = (orr - ol).astype(float)
    sel = (ys >= 350) & (ys <= 578)
    for it in range(3):
        pc = np.polyfit(ys[sel], c[sel], 4); r = c - np.polyval(pc, ys)
        s = np.std(r[sel]); sel &= np.abs(r) < 2.5 * s + 0.5
    pw = np.polyfit(ys[sel], w[sel], 3)
    return pc, pw

def strand_mask(I, P, pc, pw, pad=None):
    """soft mask of the long strand in the ORIGINAL frame, rows >= join-8 down to the tip"""
    H, W = I.shape[:2]
    m = np.zeros((H, W), np.float32)
    y0 = P['strand_join_y'] - 14
    X = np.arange(W, dtype=np.float32)
    pad = P['strand_pad'] if pad is None else pad
    for y in range(y0, 566):
        c = np.polyval(pc, y); hw = np.polyval(pw, y) / 2.0
        pr = P['strand_pad_hoop'] if P['hoop_rows'][0] <= y <= P['hoop_rows'][1] else pad
        m[y] = np.minimum(np.clip(hw + pad + 0.5 - (c - X), 0, 1), np.clip(hw + pr + 0.5 - (X - c), 0, 1))
    # tip: dark / crimson pixels connected to the strand, box x 922-980, y 560-606
    from scipy import ndimage as ndi
    L = lum(I); R, G = I[..., 0], I[..., 1]
    bx0, by0, bx1, by1 = 922, 556, 982, 606
    sub = (L[by0:by1, bx0:bx1] < 172) | ((R - G)[by0:by1, bx0:bx1] > 60) & (L[by0:by1, bx0:bx1] < 185)
    seed = m[by0:by1, bx0:bx1] > 0.5
    lab, n = ndi.label(sub | seed)
    keep = np.isin(lab, np.unique(lab[seed & (lab > 0)]))
    # drop thin skin lines: keep only pixels within the strand fan (below the seed rows)
    keep = ndi.binary_dilation(keep, iterations=2)
    keep[-12:] = ndi.binary_dilation(keep, iterations=3)[-12:]
    tip = np.zeros((H, W), bool); tip[by0:by1, bx0:bx1] = keep
    tip[:, :]  &= True
    mt = cv2.GaussianBlur(tip.astype(np.float32), (0, 0), 0.6)
    m[by0:by1] = np.maximum(m[by0:by1], mt[by0:by1])
    return m

# ---------------------------------------------------------------- hole filling
def _runs(row):
    idx = np.where(row)[0]
    if len(idx) == 0: return []
    br = np.where(np.diff(idx) > 1)[0]
    starts = np.r_[idx[0], idx[br + 1]]; ends = np.r_[idx[br], idx[-1]]
    return list(zip(starts, ends))

def _samp(img, x, y):
    y0 = int(np.floor(y)); f = y - y0
    return img[y0, x] * (1 - f) + img[y0 + 1, x] * f

def row_fill(img, hole, rows, side='both', k_of_y=None, margin=(1, 2, 3)):
    """fill each horizontal run of 'hole' from the pixels just outside it (median of 3),
    linearly across the run; k_of_y gives a slope so lines crossing the gap stay joined"""
    out = img.copy()
    for y in rows:
        k = k_of_y(y) if k_of_y else 0.0
        for a, b in _runs(hole[y]):
            for x in range(a, b + 1):
                t = (x - a + 1) / (b - a + 2)
                Ls = [_samp(img, a - m, y - k * (x - (a - m))) for m in margin]
                Rs = [_samp(img, b + m, y + k * ((b + m) - x)) for m in margin]
                Lv = np.median(np.array(Ls), axis=0); Rv = np.median(np.array(Rs), axis=0)
                if side == 'right': out[y, x] = Rv
                elif side == 'left': out[y, x] = Lv
                else: out[y, x] = (1 - t) * Lv + t * Rv
    return out

# ---------------------------------------------------------------- resampling
def remap_box(img, sx, sy, mode):
    """sample img (HxWxC float) at (sx,sy) original-pixel coords"""
    if mode == 'lanczos1x':
        return cv2.remap(img, sx, sy, cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
    raise ValueError(mode)

def remap_box_4x(img, P, box, crop_pad=40):
    """Lanczos x4 up, cubic warp at 4x, area down"""
    x0, y0, x1, y1 = box
    cx0, cy0 = max(0, x0 - crop_pad), max(0, y0 - crop_pad)
    cx1, cy1 = min(img.shape[1], x1 + crop_pad), min(img.shape[0], y1 + crop_pad)
    sub = img[cy0:cy1, cx0:cx1]
    up = cv2.resize(sub, None, fx=4, fy=4, interpolation=cv2.INTER_LANCZOS4)
    sx, sy = inverse_map(P, None, None, box, scale=4)
    ux = ((sx - cx0) + 0.5) * 4 - 0.5; uy = ((sy - cy0) + 0.5) * 4 - 0.5
    w4 = cv2.remap(up, ux.astype(np.float32), uy.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    return cv2.resize(w4, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)

def hermite(t, p0, p1, m0, m1):
    t2, t3 = t * t, t * t * t
    return (2 * t3 - 3 * t2 + 1) * p0 + (t3 - 2 * t2 + t) * m0 + (-2 * t3 + 3 * t2) * p1 + (t3 - t2) * m1

# ---------------------------------------------------------------- main build
def build(I, P, mode='lanczos1x', dbg=None):
    from scipy import ndimage as ndi
    H, W = I.shape[:2]
    A, Ai = rot_mats(P)
    x0, y0, x1, y1 = P['roi']
    B = bg_model(I, P)
    tex = np.zeros_like(I); tex[y0:y1, x0:x1] = bg_texture(I, B, P, P['roi'])
    BG = B + tex
    Y, X = np.mgrid[0:H, 0:W]
    inroi = (X >= x0) & (X < x1) & (Y >= y0) & (Y < y1)

    # ---- masks in the original frame
    nonbg = (np.abs(I - B).max(axis=2) > 6) & inroi
    xs, jb, ch = neck_lines(I, P)
    body = (Y >= P['head_ycut'])
    neck = np.zeros((H, W), bool)
    for x, j, c in zip(xs, jb, ch):
        body[int(round(j)):, x] = True
        neck[int(round(j)):int(round(c)) + 1, x] = True
    # choker ends reach just past the neck outlines; they belong to the body
    for xa_, xb_, yb_ in P['choker_end_body']:
        body[yb_:, xa_:xb_ + 1] = True
    pc, pw = strand_fit(I, P)
    S = strand_mask(I, P, pc, pw)
    Sb = S > 0.02
    Shead = Sb & (Y >= P['strand_join_y'])
    head0 = nonbg & ~body & ~Shead
    lab, n = ndi.label(head0)
    head0 = lab == lab[300, 846]
    head0 = ndi.binary_fill_holes(head0 | ~inroi) & inroi & ~Shead & ~body
    # hole behind the strand (rows >= join): above split, extend the ear side leftward;
    # below split it is background (alpha 0); the wisps that ran behind it get a soft end
    hole = (ndi.binary_dilation(Shead, iterations=1) & (Y >= P['strand_join_y']) & (Y < P['head_ycut'] + 2))
    hr0, hr1 = P['hoop_rows']
    cy = np.polyval(pc, np.arange(H))[:, None]
    keep_hoop = (Y >= hr0) & (Y <= hr1) & (X > cy) & ~Shead
    hole &= ~keep_hoop
    a_h0 = head0.astype(np.float32)
    rows_hi = range(P['strand_join_y'], P['strand_split_y'])
    rows_lo = range(P['strand_split_y'], P['head_ycut'] + 2)
    Hc = row_fill(I, hole, rows_hi, side='right')
    ap = row_fill(np.dstack([a_h0] * 3), hole, rows_hi, side='right')[..., 0]
    a_head = np.where(hole, ap, a_h0)
    lo = hole & (Y >= P['strand_split_y'])
    # below the split: blend across from both sides (wisps fade out, background meets background)
    Hc = row_fill(Hc, lo, rows_lo, side='both')
    ap2 = row_fill(np.dstack([a_h0] * 3), lo, rows_lo, side='both')[..., 0]
    a_head = np.where(lo, ap2, a_head)
    a_head[body & ~hole] = 0
    grow = ndi.grey_dilation(a_head, size=(3, 3))
    a_head = np.where(~body & ~hole & ~ndi.binary_dilation(lo, iterations=4), np.maximum(a_head, grow), a_head)
    a_head = cv2.GaussianBlur(a_head, (0, 0), 0.6)
    a_head[~inroi] = 0

    # ---- warp the head layer (rotation + feature/gaze warp, one resample)
    pre = np.concatenate([Hc * a_head[..., None], a_head[..., None]], axis=2)
    box = P['roi']
    if mode == 'lanczos1x':
        sx, sy = inverse_map(P, H, W, box)
        w = remap_box(pre, sx, sy, mode)
    else:
        w = remap_box_4x(pre, P, box)
    aw = np.clip(w[..., 3], 0, 1); aw[aw < 0.004] = 0
    Hw = np.zeros_like(I); Aw = np.zeros((H, W), np.float32)
    Hw[y0:y1, x0:x1] = np.clip(w[..., :3], 0, 255) * (aw > 0)[..., None]
    Aw[y0:y1, x0:x1] = aw
    w_alpha_full = Aw.copy()

    # ---- fixed layer
    F = I.copy()
    old_head = ndi.binary_dilation(head0 | (a_head > 0.01), iterations=3) & ~body & inroi
    F[old_head] = BG[old_head]
    # strand path in the fixed layer: inpaint, bg-like parts get the bg plate
    Sfix = ndi.binary_dilation(Sb, iterations=1) | (ndi.binary_dilation(Sb, iterations=2) & (Y >= 520))
    def k_of_y(y):   # shoulder outline crosses the old path at y 541-552, slope about 0.26
        return 0.26 * float(np.clip(1 - abs(y - 547) / 14.0, 0, 1))
    Fi = row_fill(F, Sfix, range(P['strand_join_y'] - 8, 608), side='both', k_of_y=k_of_y)
    bgl = (np.abs(Fi - B).max(axis=2) < 10) & (Y < 552)
    Fi = np.where(bgl[..., None], BG, Fi)
    F = np.where(Sfix[..., None], Fi, F)
    # neck: stretch each column from the new jaw line down to the choker top.
    # new jaw line = old jaw-bottom curve pushed through the same transform as the head
    jx, jy = apply_aff(A, xs.astype(float), jb.astype(float))
    for _ in range(2):
        jx = apply_aff(A, xs.astype(float), jb.astype(float))[0] + feature_field(jx, jy, P)
    jn_all = np.interp(xs, jx, jy)
    jb_new = {}
    for x, j, c, jn in zip(xs, jb, ch, jn_all):
        jb_new[x] = jn
        top = int(np.floor(min(jn, j))) - 3
        for y in range(top, int(round(c)) + 1):
            t = (y - jn) / max(c - jn, 1.0)
            src = np.clip(j + t * (c - j), j, c)
            y0s = int(np.floor(src)); f = src - y0s
            F[y, x] = I[y0s, x] * (1 - f) + I[y0s + 1, x] * f
        # the neck is in front of the nape hair: no head layer below the jaw line
        yy = np.arange(H)
        Aw[:, x] *= np.clip(jn + 1.0 - yy, 0, 1)
    Hw = Hw * (Aw > 0)[..., None] * np.clip(Aw / np.maximum(w_alpha_full, 1e-6), 0, 1)[..., None]
    O = F * (1 - Aw[..., None]) + Hw

    # ---- strand: re-hang plumb
    cj, yj = apply_aff(A, np.polyval(pc, P['strand_join_y']), P['strand_join_y'])
    d = np.polyval(np.polyder(pc), P['strand_join_y'])
    c_, s_ = A[0, 0], A[1, 0]
    slope_j = (c_ * d - s_) / (s_ * d + c_)
    yp = P['strand_plumb_from']; xp = P['strand_x']
    sy0 = int(np.floor(yj)) - 10
    sy1 = 610
    ys_out = np.arange(sy0, sy1).astype(np.float32)
    vshift = (yj - P['strand_join_y']) * (1 - smooth_step((ys_out - yj) / (430 - yj)))
    src_rows = ys_out - vshift
    cnew = np.where(ys_out < yp,
                    hermite(np.clip((ys_out - yj) / (yp - yj), 0, 1), cj, xp, slope_j * (yp - yj), 0.0),
                    xp)
    cnew = np.where(ys_out < yj, cj + slope_j * (ys_out - yj), cnew)
    cold = np.polyval(pc, np.minimum(src_rows, P['strand_curl_y']))
    dx = cnew - cold
    dx = np.where(src_rows >= P['strand_curl_y'], xp - np.polyval(pc, P['strand_curl_y']), dx)
    sx0, sx1 = 880, 1040
    XX, YY = np.meshgrid(np.arange(sx0, sx1, dtype=np.float32), ys_out)
    mapx = (XX - dx[:, None]).astype(np.float32); mapy = np.repeat(src_rows[:, None], sx1 - sx0, 1).astype(np.float32)
    Sm = S.copy(); Sm[:P['strand_join_y'] - 14] = 0
    spre = np.concatenate([I * Sm[..., None], Sm[..., None]], axis=2)
    ws = cv2.remap(spre, mapx, mapy, cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    As = np.clip(ws[..., 3], 0, 1)
    fade = smooth_step((ys_out - (yj - 8)) / 6.0)   # fully opaque before the head-layer hole starts
    As = As * fade[:, None]; As[As < 0.004] = 0
    Sc = np.clip(ws[..., :3], 0, 255) * fade[:, None, None] * (As > 0)[..., None]
    reg = O[sy0:sy1, sx0:sx1]
    O[sy0:sy1, sx0:sx1] = reg * (1 - As[..., None]) + Sc
    # re-stamp the tiny pupil catchlight (his right pupil) so resampling does not dim/spread it
    Lb = lum(I); bx0, by0 = P['catch_box'][:2]; bx1, by1 = P['catch_box'][2:]
    sub = Lb[by0:by1, bx0:bx1]; k = np.unravel_index(np.argmax(sub), sub.shape)
    cyb, cxb = k[0] + by0, k[1] + bx0
    qx, qy = apply_aff(A, cxb, cyb)
    for _ in range(3):
        qx = apply_aff(A, cxb, cyb)[0] + feature_field(np.array([qx]), np.array([qy]), P)[0]
    Lo = lum(O); rx0, ry0 = int(round(qx)) - 2, int(round(qy)) - 2
    sub = Lo[ry0:ry0 + 5, rx0:rx0 + 5]; k = np.unravel_index(np.argmax(sub), sub.shape)
    cyo, cxo = k[0] + ry0, k[1] + rx0
    O[cyo - 1:cyo + 2, cxo - 1:cxo + 3] = I[cyb - 1:cyb + 2, cxb - 1:cxb + 3]
    info_catch = dict(base=(int(cxb), int(cyb)), new=(int(cxo), int(cyo)), predicted=(float(qx), float(qy)))
    info = dict(junction=(float(cj), float(yj)), slope_j=float(slope_j), catchlight=info_catch,
                curl_shift=float(xp - np.polyval(pc, P['strand_curl_y'])),
                jb_new={int(k): float(v) for k, v in jb_new.items()})
    if dbg:
        os.makedirs(dbg, exist_ok=True)
        save(os.path.join(dbg, 'F.png'), F[y0:y1, x0:x1])
        save(os.path.join(dbg, 'Hc.png'), Hc[y0:y1, x0:x1])
        save(os.path.join(dbg, 'a_head.png'), a_head[y0:y1, x0:x1] * 255)
        save(os.path.join(dbg, 'Aw.png'), Aw[y0:y1, x0:x1] * 255)
    return O, info

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('inp'); ap.add_argument('out')
    ap.add_argument('--debug'); ap.add_argument('--resample', default='lanczos1x', choices=['lanczos1x', 'cubic4x'])
    a = ap.parse_args()
    I = load(a.inp)
    O, info = build(I, P, a.resample, a.debug)
    save(a.out, O)
    print(json.dumps({k: v for k, v in info.items() if k != 'jb_new'}))

if __name__ == '__main__':
    main()
