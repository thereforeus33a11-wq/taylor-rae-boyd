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
  5. the long strand (v2, after the 9 Dec review): rigid with the head down past the lobe
     hoop (orig row 440 -> new ~452), so the ear front, lobe and cheek keep their drawn
     relation (no ear/lobe refill); one smooth Hermite ease to plumb over 55 rows (no
     elbow); plumb at the natural end x (~947.6); rows compressed evenly down to the curl;
     the curl moved WHOLE (+9.9 px; no taper, no S-kink, no doubled outline). The tip mask
     leaves the collarbone line on the skin. The drawn layer uses a tight mask on the
     shoulder (no pale rim travels with the curl).
  6. nape wisps beside the strand are stretched (head-layer warp term) to meet the moved
     strand edge, so their tips stay drawn points (no fade, no smear)
  7. the old strand path on the shoulder is cloned from the skin just left of it, shifted
     along the shoulder outline / collarbone line, so lines continue and freckles/grain
     are real (no flat patch, no pale strip)
  8. feature shift starts at y 392 (v1: 383) so the fringe tip at the nose bridge is
     not sheared
  --strand-ref IMG fits the strand on IMG (used by pierce_front.py --make-pos so a
     piercing-detailed copy lands on exactly the same strand path).
  v1 (the reviewed method-B run) is kept as level_B_v1.py.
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
    feat_y=(404.0, 600.0),     # plateau rows (bottom open: head alpha ends at the jaw)
    feat_ytaper=12.0,          # taper above the plateau: 0 above y 392, so the fringe tip at the nose bridge
                               # (x 838-844, y 377-390) is not sheared (v1: 400/17 -> ramp from 383); nose glint y 413.5
    # gaze: shift both irises (levelled frame)
    eye_dx=-2.0,
    eyes=[  # iris centre, r, outer corner x, inner corner x  (levelled frame)
        dict(c=(788.3, 369.2), r=14.0, xa=750.3, xb=814.4),
        dict(c=(911.8, 369.2), r=12.6, xa=881.2, xb=946.4),
    ],
    eye_yhalf=(24.0, 17.0),    # plateau above / below the iris centre
    eye_ytaper=10.0,
    # strand (v2, after review): rigid with the head down past the lobe hoop, so the drawn relation to the cheek,
    # ear front and lobe hoop is kept and no ear/lobe refill is needed; then one smooth ease to plumb, plumb beside
    # the neck, and the curl moved WHOLE (no taper, no S-kink, no doubled outline)
    strand_join_y=440,         # orig row where the strand leaves the head layer (above: rigid in the head layer)
    strand_rigid_extra=2.0,    # new-frame rows past the rotated join row that stay rigid
    strand_ease=55.0,          # new-frame rows of the ease from the rigid lean to plumb
    strand_x=None,             # plumb centre x; None = the natural end of the ease (rigid x + slope * ease / 2)
    strand_split_y=440,        # orig row: hole behind the strand above this filled from the ear side (none now)
    strand_hole_side='left',   # below the split the revealed strip continues the hair/background on the neck side
    strand_pad=1.1, strand_pad_hoop=0.4, hoop_rows=(404, 448),
    strand_pad_curl=0.3,       # tight mask on the shoulder: the drawn pale skin rim is not carried with the curl
    strand_curl_y=548,         # orig row: from here the curl is translated rigidly (whole)
    wisp_span=18.0,            # px left of the old strand edge over which the nape wisps are stretched
    wisp_under=10.0,           # px right of the old left edge (under the strand) that move with the edge
    # shoulder refill by cloning along the crossing lines (measured on the base, left of the strand)
    clone=dict(y0=530, D=13, out_x=930.0, out_y=547.0, out_k=0.45, col_x=930.0, col_y=565.0, col_k=-0.17),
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
    if P.get('_wisp') is not None:
        # nape-wisp stretch beside the moved strand (levelled frame): hair between xl and the old strand edge is
        # stretched so it meets the new strand edge; the wisp tips keep their drawn points (no fill, no smear)
        Yw, eo_, s_ = P['_wisp']
        so = np.interp(Y, Yw, s_, left=0.0, right=0.0); eo = np.interp(Y, Yw, eo_)
        xl = eo - P['wisp_span']
        up = np.clip((X - xl) / (eo - xl), 0, 1)
        dn = 1 - smooth_step((X - (eo + P['wisp_under'])) / 4.0)
        d += so * up * dn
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

def strand_mask(I, P, pc, pw, pad=None, tight=False):
    """soft mask of the long strand in the ORIGINAL frame, rows >= join-8 down to the tip"""
    H, W = I.shape[:2]
    m = np.zeros((H, W), np.float32)
    y0 = P['strand_join_y'] - 14
    X = np.arange(W, dtype=np.float32)
    pad = P['strand_pad'] if pad is None else pad
    for y in range(y0, 566):
        c = np.polyval(pc, y); hw = np.polyval(pw, y) / 2.0
        pr = P['strand_pad_hoop'] if P['hoop_rows'][0] <= y <= P['hoop_rows'][1] else pad
        pl = pad
        if y >= P['strand_curl_y'] and tight: pl = pr = P['strand_pad_curl']
        m[y] = np.minimum(np.clip(hw + pl + 0.5 - (c - X), 0, 1), np.clip(hw + pr + 0.5 - (X - c), 0, 1))
    # tip: dark / crimson pixels connected to the strand, box x 922-980, y 560-606
    from scipy import ndimage as ndi
    L = lum(I); R, G = I[..., 0], I[..., 1]
    bx0, by0, bx1, by1 = 922, 556, 982, 606
    sub = (L[by0:by1, bx0:bx1] < 172) | ((R - G)[by0:by1, bx0:bx1] > 60) & (L[by0:by1, bx0:bx1] < 185)
    # the collarbone line meets the strand's right edge at y 553-566: it is skin line art, not strand
    yy_, xx_ = np.mgrid[by0:by1, bx0:bx1]
    redge = np.polyval(pc, np.minimum(yy_, 566)) + np.polyval(pw, np.minimum(yy_, 566)) / 2.0
    sub &= ~((yy_ < 568) & (xx_ > redge + 1.5))
    seed = m[by0:by1, bx0:bx1] > 0.5
    lab, n = ndi.label(sub | seed)
    keep = np.isin(lab, np.unique(lab[seed & (lab > 0)]))
    # drop thin skin lines: keep only pixels within the strand fan (below the seed rows)
    if tight:   # the drawn layer: outline + its anti-aliasing only (no pale skin rim, no skin)
        keep = keep
    else:       # the footprint to refill: generous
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
    pc, pw = strand_fit(I if P.get('_strand_ref') is None else P['_strand_ref'], P)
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
    Hc = row_fill(Hc, lo, rows_lo, side=P['strand_hole_side'])
    ap2 = row_fill(np.dstack([a_h0] * 3), lo, rows_lo, side=P['strand_hole_side'])[..., 0]
    a_head = np.where(lo, ap2, a_head)
    a_head[body & ~hole] = 0
    grow = ndi.grey_dilation(a_head, size=(3, 3))
    a_head = np.where(~body & ~hole & ~ndi.binary_dilation(lo, iterations=4), np.maximum(a_head, grow), a_head)
    a_head = cv2.GaussianBlur(a_head, (0, 0), 0.6)
    a_head[~inroi] = 0

    # ---- strand (v2): rigid with the head down to Ya, one smooth ease to plumb by Yb, plumb beside the neck,
    # rows compressed evenly between Ya and the curl (the temple end moved down with the head, the curl rests on
    # the shoulder), curl translated whole. One resample: rotation map above Ya blended into the row-shift map.
    cy_ = P['strand_curl_y']
    ts = np.arange(P['strand_join_y'] - 40, cy_ + 1, 0.25)
    xr_pts, yr_pts = apply_aff(A, np.polyval(pc, ts), ts)
    yj = float(np.interp(P['strand_join_y'], ts, yr_pts)); cj = float(np.interp(P['strand_join_y'], ts, xr_pts))
    Ya = yj + P['strand_rigid_extra']; Yb = Ya + P['strand_ease']
    xr = lambda yy: np.interp(yy, yr_pts, xr_pts)
    tsrc = lambda yy: np.interp(yy, yr_pts, ts)
    slope_a = float((xr(Ya + 1.0) - xr(Ya - 1.0)) / 2.0)
    xp = P['strand_x'] if P['strand_x'] is not None else float(xr(Ya) + slope_a * (Yb - Ya) / 2.0)
    sy0 = int(np.floor(yj)) - 16
    sy1 = 612
    ys_out = np.arange(sy0, sy1).astype(np.float32)
    t_e = np.clip((ys_out - Ya) / (Yb - Ya), 0, 1)
    xt = np.where(ys_out < Ya, xr(ys_out), np.where(ys_out < Yb, hermite(t_e, xr(Ya), xp, slope_a * (Yb - Ya), 0.0), xp))
    ta = float(tsrc(Ya))
    src_rows = np.where(ys_out < Ya, tsrc(ys_out),
                        np.where(ys_out < cy_, ta + (ys_out - Ya) * (cy_ - ta) / (cy_ - Ya), ys_out))
    dxs = np.where(src_rows < cy_, xt - np.polyval(pc, np.minimum(src_rows, cy_)), xp - np.polyval(pc, cy_))
    # wisp stretch: old (rigid) left edge and its move, per new-frame row
    Yw = ys_out.astype(np.float64)
    hw_old = np.polyval(pw, np.clip(tsrc(Yw), 350, 578)) / 2.0
    P = dict(P); P['_wisp'] = (Yw, xr(Yw) - hw_old - 1.0, np.where(Yw < P['head_ycut'] + 6, xt - xr(Yw), 0.0))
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
    # shoulder (rows >= clone_y0): the old path is cloned from the skin just left of it, shifted ALONG the line
    # that crosses there (shoulder outline, collarbone line), so lines continue, freckles/grain stay real and no
    # flat or streaky patch is left (v1 used a flat row interpolation here)
    cl = P['clone']
    yc0 = cl['y0']
    gy, gx = np.nonzero(Sfix & (Y >= yc0) & (Y < 612))
    avoid = ndi.binary_dilation(Sfix, iterations=2)
    for y_, x_ in zip(gy, gx):
        yo = cl['out_y'] + cl['out_k'] * (x_ - cl['out_x'])      # shoulder outline extended
        yb = cl['col_y'] + cl['col_k'] * (x_ - cl['col_x'])      # collarbone line extended
        # follow the nearer line (then the source sits as far from that line as the target: no doubled lines)
        k = cl['out_k'] if abs(y_ - yo) <= abs(y_ - yb) else cl['col_k']
        if min(abs(y_ - yo), abs(y_ - yb)) > 12: k = 0.0
        for D in range(cl['D'], 60):
            sxf = x_ - D; syf = y_ - k * D
            y0i = int(np.floor(syf)); f = syf - y0i
            if not (avoid[y0i, sxf] or avoid[y0i + 1, sxf]): break
        F[y_, x_] = I[y0i, sxf] * (1 - f) + I[y0i + 1, sxf] * f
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

    sx0, sx1 = 880, 1040
    XX, YY = np.meshgrid(np.arange(sx0, sx1, dtype=np.float32), ys_out)
    rx, ry = apply_aff(Ai, XX, YY)                       # pure rotation (rigid part)
    shx = XX - dxs[:, None]; shy = np.repeat(src_rows[:, None], sx1 - sx0, 1)
    wb = smooth_step((ys_out - Ya) / 8.0)[:, None]
    mapx = ((1 - wb) * rx + wb * shx).astype(np.float32); mapy = ((1 - wb) * ry + wb * shy).astype(np.float32)
    St = strand_mask(I, P, pc, pw, tight=True)
    Sm = St.copy(); Sm[:P['strand_join_y'] - 14] = 0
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
    info = dict(junction=(float(cj), float(yj)), rigid_to=float(Ya), plumb_from=float(Yb), plumb_x=float(xp),
                slope_at_rigid_end=slope_a, catchlight=info_catch,
                curl_shift=float(xp - np.polyval(pc, P['strand_curl_y'])),
                jb_new={int(k): float(v) for k, v in jb_new.items()})
    if dbg:
        os.makedirs(dbg, exist_ok=True)
        save(os.path.join(dbg, 'F.png'), F[y0:y1, x0:x1])
        save(os.path.join(dbg, 'Hc.png'), Hc[y0:y1, x0:x1])
        save(os.path.join(dbg, 'a_head.png'), a_head[y0:y1, x0:x1] * 255)
        save(os.path.join(dbg, 'Aw.png'), Aw[y0:y1, x0:x1] * 255)
    return O, info

SEAM = dict(roi=(560, 280, 800, 560), box=(640, 380, 740, 500), prof_roi=(300, 0, 1400, 700))


def seam_fix(I, O, cfg=SEAM):
    """v3b review fix: re-plate the background left of his right ear (image-left), where the old ear-rim halo left
    a faint diagonal seam (2-5 levels, x ~677-707, y ~417-447). Only background pixels near what changed, inside
    the feathered box; outlines are never painted over (tools/replate.py)."""
    import cv2
    from scipy import ndimage as ndi
    import replate as RP
    med = np.median(I[0:200, 0:300].reshape(-1, 3), axis=0)
    fgo = ndi.binary_opening(np.abs(I - med).max(-1) > 25, iterations=1)
    fgn = ndi.binary_opening(np.abs(O - med).max(-1) > 25, iterations=1)
    H, W = I.shape[:2]; Y, X = np.mgrid[0:H, 0:W]
    ch = np.abs(np.round(O) - I).max(-1) > 1
    wm = np.clip(cv2.GaussianBlur(ndi.binary_dilation(ch, iterations=10).astype(np.float32), (0, 0), 4), 0, 1)
    b = cfg['box']
    bx = cv2.GaussianBlur(((X >= b[0]) & (X < b[2]) & (Y >= b[1]) & (Y < b[3])).astype(np.float32), (0, 0), 6)
    F = O.astype(np.float32).copy()
    F, Wr, info = RP.replate(F, I, cfg['roi'], fgo, fgn, fgo, fgn, wmask=wm * bx, rmax=40, feather=14,
                             prof_roi=cfg['prof_roi'])
    return F, info


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('inp'); ap.add_argument('out')
    ap.add_argument('--debug'); ap.add_argument('--resample', default='lanczos1x', choices=['lanczos1x', 'cubic4x'])
    ap.add_argument('--strand-ref', help='fit the long strand on this image instead (same strand pixels; used when '
                    'IN differs only by piercing detail, so the strand lands on exactly the same path)')
    ap.add_argument('--no-seam-fix', action='store_true', help='v3a behaviour (no background re-plate by his right ear)')
    a = ap.parse_args()
    I = load(a.inp)
    PP = dict(P); PP['_strand_ref'] = load(a.strand_ref) if a.strand_ref else None
    O, info = build(I, PP, a.resample, a.debug)
    if not a.no_seam_fix:
        O, info['seam_fix'] = seam_fix(I, O)
    save(a.out, O)
    print(json.dumps({k: v for k, v in info.items() if k != 'jb_new'}))

if __name__ == '__main__':
    main()
