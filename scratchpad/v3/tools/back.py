#!/usr/bin/env python3
"""back.py - back display view v3a: detailed ear piercings, level head, head and choker rows matched to the
levelled front.

usage: python3 back.py --in BACK.png --front FRONT_LEVELLED.png --out OUT.png [--work DIR] [--resample up2|l1]

Stages (all pixel / vector work, no image-model call):
  1. piercings: the locked recipe (v3/tools/pd/make_view.py, config clothed_back_test.json, kept model source
     src_views/back/o1_ears.png, 0 calls) on the unlevelled back; guard: 0 px outside the piece boxes.
  2. head layer (hair, ears + ear pieces, nape hair, the strand down to just below the lobe hoop) is moved by
     ONE similarity transform: roll 12.75 deg counter-clockwise on screen about the nape/choker-top pivot (818,466),
     scale 1.106, shift (-2.2, +47.3). Rotation, scale and shift are fitted to the levelled front's rows (crown top,
     helix ball, mid-helix hoop, both lobe hoops, rim hoop) and to the front's ear-piece spans (mirrored); one
     resample (Lanczos at 2x, area down).
  3. fixed layer: the old head area becomes the background plate (smooth fit + the image's own mottle); each neck
     column is stretched from the new hair bottom to the moved choker top; the choker band is shifted per column so
     its top and bottom rows match the front's band (ends +~31 px, centre +~50 px); the upper back gets a smooth
     vertical warp (the neck base / trapezius line moves down with the choker ends and the move fades out toward the
     shoulder balls and down the back), so the choker still sits at the base of the neck.
  4. long strand: it leaves the head layer below his left lobe hoop, eases to plumb and hangs plumb; its white part
     is shortened (rows resampled evenly) so the white->crimson change lands at choker level as in the front; the
     crimson end, curl and its shadow on the shoulder move whole. The old path is refilled (background plate above
     the shoulder line, directional fill along the trapezius line on the skin).
  5. the helix ball (#5) is re-stamped as a glossy BLACK ball (procedural stud, recipe palette, glint upper-left)
     at its levelled centre: the recipe's back source drew it gunmetal grey.
Everything outside the touched masks is byte-identical to the input.
"""
import argparse, json, os, sys
import numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE + '/pd')
V3 = os.path.dirname(HERE)
SCR = os.path.dirname(V3)

# v3b (review fix): ROLL ONLY. The head keeps the base size and position; it is only rolled level about the
# nape/choker-top centre, so the neck, choker, tee strap and shoulder line stay on their base rows. The v3a
# settings (scale 1.106, shift (-2.2, +47.3), choker/neck/upper back pulled down to the front's rows) erased the
# neck; they are kept only for reference (rows_to_front=True, scale=1.106, shift=(-2.2, 47.3)).
P = dict(
    pivot=(818.0, 466.0),
    angle_deg=12.75,          # counter-clockwise on screen (image-right side goes up)
    scale=1.0,
    shift=(0.0, 0.0),
    rows_to_front=False,      # v3a: True (choker band + upper back warped to the front's rows)
    oldhead_pad=4,            # dilation of the old head area that gets the background plate
    replate=True,             # re-plate the old hair halo ring (pale ghost contour 6-12 px out) from clean background
    # nape taper (roll only): the roll is rigid for the crown, ears and the strand's head end; in the nape columns
    # (|x - pivot x| < nape_dx) it eases to 0 between rows nape_y, so the nape hair tips stay on the base neck
    # and the base neck, its drawn hair shadow, its outlines and the choker ends are kept as drawn
    nape_dx=(60.0, 34.0),     # full taper inside 60 px of the neck centre, eased back to the full roll over 34 px
    nape_y=(392.0, 434.0),    # output rows: full roll above 392, identity (no move) from 434 (above the nape hair/neck split)
    roi=(500, 0, 1160, 800),
    choker_x=(760, 878),
    strand_join=403,          # orig row: above it the strand rides in the head layer
    strand_tail=497,          # orig row: from here (crimson start, bend, curl) the strand moves whole
    strand_ease=22.0,         # new rows of the ease from the rotated lean to plumb
    body_taper_x=(650.0, 990.0),  # the upper-back move fades to 0 at these columns (shoulder balls untouched)
    body_y=(330.0, 400.0, 505.0, 760.0),  # vertical profile of the move: 0 -> 1 (330-400), 1 (400-505), 1 -> 0 (505-760)
    trap_k=-0.353,            # slope of the trapezius line where the strand crosses it (dy/dx)
    helix_d=8.7,              # new helix-ball diameter (old ball about 8.7 px x scale; v3a: 9.6 at scale 1.106)
)

def load(p): return np.asarray(Image.open(p).convert('RGB')).astype(np.float32)
def save(p, a): Image.fromarray(np.clip(np.rint(a), 0, 255).astype(np.uint8)).save(p)
def L(a): return a @ np.array([.299, .587, .114], np.float32)
def sat(a): return a.max(-1) - a.min(-1)
def sst(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)

def safe(path):
    ap = os.path.abspath(path)
    ok = ap.startswith(V3 + '/') or ap.startswith('/dev/shm/')
    if not ok: raise SystemExit('REFUSED (write outside v3 or /dev/shm): ' + ap)
    os.makedirs(os.path.dirname(ap), exist_ok=True); return ap

# ------------------------------------------------------------------ geometry
def head_mats(P):
    th = np.deg2rad(P['angle_deg']); c, s = np.cos(th), np.sin(th); k = P['scale']
    px, py = P['pivot']; tx, ty = P['shift']
    # old -> new: p' = pivot + t + k * Rccw (p - pivot);  Rccw (screen, y down) = [[c, s], [-s, c]]
    A = np.array([[k * c, k * s, 0], [-k * s, k * c, 0]], np.float64)
    A[0, 2] = px + tx - A[0, 0] * px - A[0, 1] * py
    A[1, 2] = py + ty - A[1, 0] * px - A[1, 1] * py
    return A, cv2.invertAffineTransform(A)

def ap(A, x, y): return A[0, 0] * x + A[0, 1] * y + A[0, 2], A[1, 0] * x + A[1, 1] * y + A[1, 2]

def remap(src, mx, my, mode):
    """sample src (1x float, HxWxC) at 1x source coords (mx,my) given for 1x output pixels.
    up2: the source is Lanczos-upsampled x2, sampled with Lanczos at 2x output resolution, then area-downsampled."""
    if mode == 'l1':
        return cv2.remap(src, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
    up = cv2.resize(src, None, fx=2, fy=2, interpolation=cv2.INTER_LANCZOS4)
    h, w = mx.shape
    # the maps are smooth (or piecewise linear in y): linear interpolation gives the source coords at the 2x
    # output pixel centres ((i + 0.5) / 2 - 0.5 in 1x units), exactly as cv2.resize aligns them
    sx = cv2.resize(mx.astype(np.float32), (2 * w, 2 * h), interpolation=cv2.INTER_LINEAR)
    sy = cv2.resize(my.astype(np.float32), (2 * w, 2 * h), interpolation=cv2.INTER_LINEAR)
    u = (sx + 0.5) * 2 - 0.5; v = (sy + 0.5) * 2 - 0.5
    w2 = cv2.remap(up, u.astype(np.float32), v.astype(np.float32), cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
    return cv2.resize(w2, (w, h), interpolation=cv2.INTER_AREA)

# ------------------------------------------------------------------ background plate
def bg_plate(I, roi):
    x0, y0, x1, y1 = roi; sub = I[y0:y1, x0:x1]; H, W = sub.shape[:2]
    med = np.median(I[0:200, 0:300].reshape(-1, 3), axis=0)
    cand = np.abs(sub - med).max(axis=2) < 14
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); u, v = xx / W, yy / H
    M = np.stack([t.ravel() for t in [np.ones_like(u), u, v, u * u, u * v, v * v, u ** 3, u * u * v, u * v * v, v ** 3]], 1)
    Bp = np.zeros_like(sub); m = cand.ravel()
    for _ in range(2):
        for ch in range(3):
            cf, *_ = np.linalg.lstsq(M[m], sub[..., ch].ravel()[m], rcond=None); Bp[..., ch] = (M @ cf).reshape(H, W)
        m = (np.abs(sub - Bp).max(axis=2) < 7).ravel()
    bgm = (np.abs(sub - Bp).max(axis=2) < 7).astype(np.float32)
    num = cv2.GaussianBlur((sub - Bp) * bgm[..., None], (0, 0), 18); den = cv2.GaussianBlur(bgm, (0, 0), 18)[..., None]
    Bl = Bp + num / np.maximum(den, 0.05) * np.clip(den / 0.05, 0, 1)
    # mottle: residual of a far background block against its own smooth version, mirrored tiles
    blk = I[20:600, 30:480]; res = blk - cv2.GaussianBlur(blk, (0, 0), 18)
    t = np.concatenate([res, res[::-1]], 0); t = np.concatenate([t, t[:, ::-1]], 1)
    t = np.tile(t, (int(np.ceil(H / t.shape[0])) + 1, int(np.ceil(W / t.shape[1])) + 1, 1))[:H, :W]
    B = I.copy(); B[y0:y1, x0:x1] = Bl
    BG = I.copy(); BG[y0:y1, x0:x1] = Bl + t
    return B, BG

# ------------------------------------------------------------------ choker / neck / strand measurements
def choker_profile(I, xr, ylo, yhi, raw=False):
    l = L(I); out = {}
    for x in range(xr[0], xr[1] + 1):
        d = np.nonzero(l[ylo:yhi, x] < 60)[0]
        if len(d) == 0: continue
        runs = np.split(d, np.where(np.diff(d) > 1)[0] + 1); r = max(runs, key=len)
        if len(r) >= 10: out[x] = (r[0] + ylo, r[-1] + ylo)
    xs = np.array(sorted(out)); top = np.array([out[x][0] for x in xs], float); bot = np.array([out[x][1] for x in xs], float)
    # the band's ends merge with the neck outlines in a few columns: median filter, then a light smooth
    ts = ndi.gaussian_filter1d(ndi.median_filter(top, 9, mode='nearest'), 1.5, mode='nearest')
    bs = ndi.gaussian_filter1d(ndi.median_filter(bot, 9, mode='nearest'), 1.5, mode='nearest')
    if not raw: return xs, ts, bs
    top = np.where(np.abs(top - ts) > 3, np.round(ts), top); bot = np.where(np.abs(bot - bs) > 3, np.round(bs), bot)
    return xs, ts, bs, top, bot

def strand_track(I, y0=396, y1=500, c0=724.0):
    l = L(I); s = sat(I); R, G = I[..., 0], I[..., 1]
    core = ((l > 196) & (s < 40)) | ((R > 90) & (G < 90) & (R - G > 50))
    c = c0; rows = {}
    for y in range(y0, y1):
        xs = np.arange(int(c) - 6, int(c) + 7); m = core[y, xs]
        if m.sum() == 0: continue
        idx = np.where(m)[0]; k = idx[np.argmin(np.abs(xs[idx] - c))]; a = b = k
        while a - 1 >= 0 and m[a - 1]: a -= 1
        while b + 1 < len(m) and m[b + 1]: b += 1
        xl, xr = xs[a], xs[b]
        ol = xl - 3 + int(np.argmin(l[y, xl - 3:xl])); orr = xr + 1 + int(np.argmin(l[y, xr + 1:xr + 4]))
        rows[y] = (ol, orr); c = 0.5 * (ol + orr)
    ys = np.array(sorted(rows)); ol = np.array([rows[y][0] for y in ys], float); orr = np.array([rows[y][1] for y in ys], float)
    cc = (ol + orr) / 2; w = orr - ol
    sel = np.ones(len(ys), bool)
    for _ in range(3):
        pc = np.polyfit(ys[sel], cc[sel], 2); r = cc - np.polyval(pc, ys); sd = np.std(r[sel]); sel &= np.abs(r) < 2.5 * sd + 0.5
    pw = np.polyfit(ys[sel], w[sel], 1)
    return pc, pw

# ------------------------------------------------------------------ build
def build(I, F_lv, P, mode='up2', dbg=None):
    H, W = I.shape[:2]; Y, X = np.mgrid[0:H, 0:W]
    A, Ai = head_mats(P)
    x0, y0, x1, y1 = P['roi']; inroi = (X >= x0) & (X < x1) & (Y >= y0) & (Y < y1)
    B, BG = bg_plate(I, P['roi'])
    l = L(I); s = sat(I); R, G, Bc = I[..., 0], I[..., 1], I[..., 2]
    nonbg = (np.abs(I - B).max(axis=2) > 9) & inroi
    skin = (l > 150) & (R - G > 24) & (R - Bc > 24)
    bglike = ~nonbg
    info = {}

    # ---- choker (back) and target rows (front)
    cxs, ctop, cbot, ctr, cbr = choker_profile(I, P['choker_x'], 440, 530, raw=True)
    fxs, ftop, fbot = choker_profile(F_lv, (790, 910), 480, 560)
    xb0, xb1 = cxs[0], cxs[-1]; xf0, xf1 = fxs[0], fxs[-1]
    u_b = (cxs - xb0) / (xb1 - xb0)
    fmid = np.interp(xf0 + u_b * (xf1 - xf0), fxs, (ftop + fbot) / 2)
    dch_raw = fmid - (ctop + cbot) / 2
    ccols = np.arange(xb0, xb1 + 1)
    dch = ndi.gaussian_filter1d(np.interp(ccols, cxs, dch_raw), 2.0, mode='nearest')
    if not P.get('rows_to_front', True): dch = np.zeros_like(dch)   # roll only: choker, neck, back stay put
    ct = np.interp(ccols, cxs, ctr); cb = np.interp(ccols, cxs, cbr)     # the drawn band per column (raw rows)
    d_end = float(0.5 * (dch[3] + dch[-4]))
    info['choker'] = dict(back_x=[int(xb0), int(xb1)], front_x=[int(xf0), int(xf1)], shift_ends=round(d_end, 2),
                          shift_centre=round(float(dch[len(dch) // 2]), 2))

    # ---- body warp field (forward dy), fixed layer
    def Dx(x):
        x = np.asarray(x, np.float64)
        lft = sst((x - P['body_taper_x'][0]) / (xb0 - P['body_taper_x'][0]))
        rgt = sst((P['body_taper_x'][1] - x) / (P['body_taper_x'][1] - xb1))
        return d_end * np.minimum(lft, rgt)
    a0, a1, b0, b1 = P['body_y']
    def vy(y):
        y = np.asarray(y, np.float64)
        return np.where(y < a1, sst((y - a0) / (a1 - a0)), np.where(y <= b0, 1.0, 1 - sst((y - b0) / (b1 - b0))))
    def body_src(xo, yo):
        yy = yo.astype(np.float64).copy(); dx = Dx(xo)
        for _ in range(12): yy = yo - dx * vy(yy)
        return yy

    # ---- strand (orig frame)
    pc, pw = strand_track(I)
    j, tl = P['strand_join'], P['strand_tail']
    corr = np.zeros((H, W), np.float32)
    for y in range(j - 12, tl + 1):
        c = np.polyval(pc, y); hw = np.polyval(pw, y) / 2 + 2.6     # outline + its anti-aliasing inside
        corr[y] = np.clip(hw + 0.5 - np.abs(X[y] - c), 0, 1)
    # tail (crimson end, bend, curl, thin dark tip): crimson pixels + dark tip pixels connected to them, minus the
    # trapezius line (which passes behind the strand); its soft shadow on the shoulder rides with it
    tb = (650, tl - 6, 745, 572)
    sub = I[tb[1]:tb[3], tb[0]:tb[2]]; ls = L(sub); rs = sub[..., 0] - sub[..., 1]
    yy_, xx_ = np.mgrid[tb[1]:tb[3], tb[0]:tb[2]]
    # trapezius line fitted on its dark pixels left and right of the curl
    dk = (ls < 120) & (((xx_ >= 728) & (xx_ <= 758)) | ((xx_ >= 646) & (xx_ <= 664)))
    gy0 = 523 - 0.353 * (xx_ - 720); dk &= np.abs(yy_ - gy0) < 7
    kk, cc_ = np.polyfit(xx_[dk], yy_[dk], 1)
    qline = np.polyfit(xx_[dk], yy_[dk], 2)
    ld = np.abs(yy_ - (kk * xx_ + cc_)) / np.sqrt(1 + kk * kk)
    crim = (rs > 50) & ((ls < 150) | (yy_ < 515))      # the shoulder blush is reddish too, but light and lower
    seed = corr[tb[1]:tb[3], tb[0]:tb[2]] > 0.5
    lab, n = ndi.label(crim | seed | ((ls < 120) & (ld > 1.8)))
    keep = np.isin(lab, np.unique(lab[(crim | seed) & (lab > 0)])) & (lab > 0)
    # close the tip across the line it crosses (vertical closing), then 1 px of anti-aliasing
    keep = ndi.binary_closing(keep, structure=np.ones((5, 1), bool)) | keep
    tail = np.zeros((H, W), bool); tail[tb[1]:tb[3], tb[0]:tb[2]] = keep
    tail &= Y >= tl - 4
    tail_aa = ndi.binary_dilation(tail, iterations=1)
    info['trap_line'] = dict(k=round(float(kk), 4), c=round(float(cc_), 2))
    ref = cv2.GaussianBlur(np.where(skin, l, 0).astype(np.float32), (0, 0), 6) / np.maximum(cv2.GaussianBlur(skin.astype(np.float32), (0, 0), 6), 1e-3)
    below = ndi.binary_dilation(tail, structure=np.array([[0, 0, 0], [0, 1, 0], [0, 1, 0]], bool), iterations=14) & ~tail_aa
    shw = below & (Y > 546) & (X >= 672) & (X <= 728)
    # the tail moves as one feathered patch (curl, its shadow, the bit of shoulder line, rim light and background
    # inside the loop): the shift is chosen so the shoulder line inside the patch lands on the warped line outside
    pts = np.column_stack(np.nonzero(tail_aa | shw))[:, ::-1].astype(np.int32)
    hullm = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(hullm, cv2.convexHull(pts), 1)
    hullm = ndi.binary_dilation(hullm > 0, iterations=4) & (Y >= tl - 4)
    tail_lay = cv2.GaussianBlur(hullm.astype(np.float32), (0, 0), 2.0) * ndi.binary_dilation(hullm, iterations=3)
    tail_lay = np.maximum(tail_lay, tail_aa.astype(np.float32))
    tail_lay[Y < tl - 4] = 0
    strand_all = (corr > 0.02) | tail_aa | shw

    # ---- head layer mask (orig frame)
    nt = {}
    for k, x in enumerate(ccols):
        y = int(ct[k]) - 1
        for _ in range(3):
            if l[y, x] < 120: y -= 1
        while y > 400 and (bglike[y, x] or (l[y, x] > 100 and R[y, x] - G[y, x] > 20 and Bc[y, x] - G[y, x] < 1.5)): y -= 1
        nt[x] = y + 1          # first neck (or background) row under the hair
    ntv = np.array([nt[x] for x in ccols], float)
    # the neck outline columns: the dark line stops the scan at the choker; take the neighbours' hair bottom
    bad = ntv > ct - 3
    ntv[bad] = ct[bad] - 2        # hair (or the neck outline under it) reaches the choker
    # a column whose scan stopped far below both neighbours stopped on a stray dark/cool skin pixel, not a hair tip
    for _ in range(2):
        nbm = np.maximum(np.r_[ntv[1:], ntv[-1]], np.r_[ntv[0], ntv[:-1]])
        odd = (ntv > nbm + 5) & ~bad
        ntv[odd] = nbm[odd]
    body = np.zeros((H, W), bool)
    for k, x in enumerate(ccols): body[int(ntv[k]):, x] = True
    # outside the choker columns the body starts at its top contour (first row from 470 that stays non-bg 25 rows)
    nb = nonbg & ~((corr > 0.02) & (Y < tl))
    for x in list(range(x0, xb0)) + list(range(xb1 + 1, x1)):
        col = nb[470:700, x]; top = None
        for yy in range(0, 200):
            if col[yy:yy + 25].all(): top = 470 + yy; break
        if top is not None: body[top:, x] = True
    body[600:] = True
    for x in range(xb0 - 8, xb0):
        body[int(ct[:6].min()) - 3:, x] = True
    for x in range(xb1 + 1, xb1 + 9):
        body[int(ct[-6:].min()) - 3:, x] = True
    head0 = nonbg & ~body & ~(strand_all & (Y >= j))
    # light neutral-grey halo pixels by the nape are background, not hair: they stay put
    Lh = I.mean(axis=2); chroma = I.max(axis=2) - I.min(axis=2)
    head0 &= ~((Y >= 440) & (chroma < 11) & (Lh > 150) & (Lh < 220))
    # neck skin that the neck-top scan let into the head layer (1-2 px wide columns) stays with the neck
    nape = (Y >= 440) & (X >= xb0 - 4) & (X <= xb1 + 4)
    head0 &= ~(nape & skin)
    opened = ndi.binary_opening(head0, structure=np.ones((1, 4), bool))
    head0 = np.where(nape, opened, head0)
    lab, n = ndi.label(head0)
    sz = ndi.sum(head0, lab, range(1, n + 1))
    tops = ndi.minimum(Y, lab, range(1, n + 1))
    # keep head pieces only (drops stray bits on the shoulder that are not attached to the head)
    head0 = np.isin(lab, [i + 1 for i, v in enumerate(sz) if v >= 40 and tops[i] < 500])
    head0 = ndi.binary_fill_holes(head0)
    a_head = ndi.binary_dilation(head0, iterations=1) & ~body & ~(strand_all & (Y >= j))
    a_head = cv2.GaussianBlur(a_head.astype(np.float32), (0, 0), 0.5)
    a_head[body] = 0; a_head[strand_all & (Y >= j)] = 0
    a_head = np.maximum(a_head, head0.astype(np.float32))
    # soft shading that fades into the background (e.g. the shadow under the crown tuft) fades into the NEW
    # background instead of ending at a hard, ragged mask edge: near the outer edge, alpha follows the colour
    # distance to the background plate (drawn outlines and hair are far from it and keep alpha 1)
    din = ndi.distance_transform_edt(head0)
    dbg_ = np.abs(I - B).max(axis=2)
    wsoft = np.clip((dbg_ - 6.0) / 16.0, 0, 1).astype(np.float32)
    edge = (din < 7) & (Y < 440)
    # pale hair tips (clearly lighter than the background) keep their drawn alpha; eased in so no speckle
    lift = np.clip((L(I) - L(B) - 6.0) / 8.0, 0, 1)
    wsoft = np.maximum(wsoft, lift.astype(np.float32))
    a_head = np.where(edge, a_head * np.maximum(wsoft, np.clip(din / 7.0, 0, 1) * (wsoft > 0.5)), a_head)
    a_head[~inroi] = 0

    # ---- head layer transform (one resample)
    xs_o = np.arange(x0, x1, dtype=np.float64); ys_o = np.arange(y0, y1, dtype=np.float64)
    XO, YO = np.meshgrid(xs_o, ys_o)
    sx, sy = ap(Ai, XO, YO)
    if not P.get('rows_to_front', True):
        dxn = np.abs(XO - P['pivot'][0])
        keep = 1 - sst((dxn - P['nape_dx'][0]) / P['nape_dx'][1])            # 1 in the nape columns
        wy = sst((YO - P['nape_y'][0]) / (P['nape_y'][1] - P['nape_y'][0]))  # 1 below the nape rows
        wr = 1 - keep * wy                                                   # share of the roll
        sx = XO + wr * (sx - XO); sy = YO + wr * (sy - YO)
    DM = np.zeros((H, W), np.float32); DM[y0:y1, x0:x1] = np.hypot(sx - XO, sy - YO)   # head move per pixel (px)
    pre = np.concatenate([I * a_head[..., None], a_head[..., None]], axis=2)
    w = remap(pre, sx, sy, mode)
    aw = np.clip(w[..., 3], 0, 1); aw[aw < 0.004] = 0
    Hw = np.zeros_like(I); Aw = np.zeros((H, W), np.float32)
    Hw[y0:y1, x0:x1] = np.clip(w[..., :3], 0, 255) * (aw > 0)[..., None]; Aw[y0:y1, x0:x1] = aw

    # ---- fixed layer F0 (orig frame): old head -> background plate; old strand path filled
    F0 = I.copy()
    oldh = ndi.binary_dilation(a_head > 0.01, iterations=P.get('oldhead_pad', 4)) & ~body
    if not P.get('rows_to_front', True):
        # roll only: where the head barely moves (the nape) the base pixels stay under the head layer; between
        # the neck outlines the uncovered area is neck skin (column colour just above the choker), not background
        oldh &= ~(DM < 1.0)
        nk = np.zeros((H, W), bool)
        for k, x in enumerate(ccols):
            if xb0 + 6 <= x <= xb1 - 6: nk[400:int(ct[k]) - 2, x] = True
        nk &= oldh
        F0[oldh & ~nk] = BG[oldh & ~nk]
        sk = np.array([np.median(I[int(ct[k]) - 7:int(ct[k]) - 3, x], axis=0) for k, x in enumerate(ccols)])
        sk = np.stack([ndi.median_filter(sk[:, c], 9, mode='nearest') for c in range(3)], 1)
        for k, x in enumerate(ccols):
            col = nk[:, x]
            if col.any(): F0[col, x] = sk[k]
    else:
        F0[oldh] = BG[oldh]
    sfix = ndi.binary_dilation(strand_all, iterations=3) | (ndi.binary_dilation(corr > 0.02, iterations=4) & (Y < 530))
    # background side of the shoulder line: in the strand box the fitted trapezius line, elsewhere the body contour
    above_line = np.zeros((H, W), bool)
    for x in range(x0, x1):
        col = body[:, x]; top = np.argmax(col) if col.any() else H
        above_line[:top, x] = True
    inbox = (X >= 640) & (X < 762)
    above_line = np.where(inbox, Y < np.polyval(qline, X) - 1.0, above_line)
    F0[sfix & above_line] = BG[sfix & above_line]
    # skin side: clone ALONG the trapezius line from the plain skin right of the curl (lines, rim light and grain
    # continue; the source skips the strand, its shadow and the moles)
    hole = sfix & ~above_line
    ref2 = cv2.GaussianBlur(np.where(skin, l, 0).astype(np.float32), (0, 0), 4) / np.maximum(cv2.GaussianBlur(skin.astype(np.float32), (0, 0), 4), 1e-3)
    moles = ndi.binary_dilation(skin & (l < ref2 - 18) & (Y > 520), iterations=2)
    avoid = ndi.binary_dilation(sfix, iterations=2) | moles | (X >= xb0 - 2) & (Y < 505)
    gy, gx = np.nonzero(hole)
    for y_, x_ in zip(gy, gx):
        dline = y_ - np.polyval(qline, x_)
        sgn = -1 if x_ < 676 else 1          # the shoulder ball (blush, freckles) is continued from its own side
        for D in range(10 if sgn > 0 else 14, 90):
            sxf = x_ + sgn * D; syf = np.polyval(qline, sxf) + dline
            y0i = int(np.floor(syf)); f = syf - y0i
            if sxf > 748 or sxf < 600: continue
            if not (avoid[y0i, sxf] or avoid[y0i + 1, sxf]): break
        F0[y_, x_] = I[y0i, sxf] * (1 - f) + I[y0i + 1, sxf] * f
    info['strand_fill_px'] = int(sfix.sum())

    # ---- warp the fixed layer: neck stretch + choker shift (choker columns), body warp elsewhere
    MX = XO.copy(); MY = body_src(XO, YO)
    # neck between the hair and the choker: the drawn hair-shadow band follows the OLD hair tips, so the neck is
    # repainted flat (each column takes the pale skin just above the choker, smoothed across columns; the dark
    # neck-outline columns keep their own colour, so the outline continues up under the hair) and the cast shadow
    # is redrawn from the moved hair (below, after compositing)
    ncol = np.array([np.median(F0[int(ct[k]) - 7:int(ct[k]) - 3, x], axis=0) for k, x in enumerate(ccols)])
    nsm = np.stack([ndi.median_filter(ncol[:, c], 7, mode='nearest') for c in range(3)], 1)
    own_dark = (L(ncol) < 150) & (ccols >= xb0 + 5) & (ccols <= xb1 - 5)
    ncol = np.where(own_dark[:, None], ncol, nsm)
    if P.get('rows_to_front', True):
        for k, x in enumerate(ccols):
            F0[int(ntv[k]) - 60:int(ct[k]) - 3, x] = ncol[k]
    # neck + choker band (+3 rows of its shadow): rigid per-column shift; the back below: body warp
    for k, x in enumerate(ccols):
        xi = x - x0; d = dch[k]; cbn = cb[k] + d
        m_ch = ys_o <= cbn + 3
        # the shift starts at the repainted neck (under the hair); above it the background stays put, eased over 20 rows
        ys_start = ntv[k] - 60 + d
        w = np.clip((ys_o - (ys_start - 20)) / 20.0, 0, 1)
        MY[m_ch, xi] = ys_o[m_ch] - d * w[m_ch]
    F1 = np.zeros_like(I)
    F1[y0:y1, x0:x1] = remap(F0, MX, MY, mode)
    ident = np.abs(MY - YO) < 1e-6
    F1[y0:y1, x0:x1][ident] = F0[y0:y1, x0:x1][ident]
    # seam under the choker centre: rows that moved with the choker meet rows that moved with the back; blend
    # the 5 rows below the band's shadow toward the back's mapping (both are plain skin)
    for k, x in enumerate(ccols):
        d = dch[k]
        if d - d_end < 1.5: continue
        cbn = cb[k] + d; yb = int(np.floor(cbn + 4))
        for i in range(5):
            yo_ = yb + i; wgt = (i + 1) / 6.0
            s_ch = yo_ - d; s_bd = float(body_src(np.array([float(x)]), np.array([float(yo_)]))[0])
            s_ = (1 - wgt) * s_ch + wgt * s_bd; y0s = int(np.floor(s_)); f = s_ - y0s
            F1[yo_, x] = F0[y0s, x] * (1 - f) + F0[y0s + 1, x] * f
    F1[~inroi] = I[~inroi]

    # ---- strand layers (new frame)
    # attach: the head layer keeps the strand down to orig row j; below, one ease from the rotated lean to plumb
    ts = np.arange(j - 20, j + 1, 0.25)
    xr_, yr_ = ap(A, np.polyval(pc, ts), ts)
    Ya = float(yr_[-1]); xa = float(xr_[-1])
    slope = float((xr_[-1] - xr_[-5]) / (yr_[-1] - yr_[-5]))
    xp = xa + slope * P['strand_ease'] / 2
    # the tail moves whole: dx to the plumb line, dy with the back under it
    ct_tail = float(np.polyval(pc, tl))
    dxt = xp - ct_tail
    # vertical move per patch column: the shoulder line inside the patch lands exactly on the warped line outside
    # (a slight vertical shear across the patch: the line is curved and the back's move fades toward the shoulder)
    def g_of(xsrc):
        xn = xsrc + dxt; yl = np.polyval(qline, xn)
        ysrc_line = yl - Dx(xn) * vy(yl)              # orig row that the warp brings to yl ... iterate
        for _ in range(6): ysrc_line = yl - Dx(xn) * vy(ysrc_line)
        return np.polyval(qline, xn) + 0 * xsrc - np.polyval(qline, xsrc) + (yl - ysrc_line) - (yl - np.polyval(qline, xn)) * 0 \
            if False else (np.polyval(qline, xn) + Dx(xn) * vy(np.polyval(qline, xn))) - np.polyval(qline, xsrc)
    dyt = float(g_of(ct_tail))
    Yt = tl + dyt
    info['strand'] = dict(attach=(round(xa, 1), round(Ya, 1)), lean_at_attach_deg=round(float(np.degrees(np.arctan(slope))), 2),
                          plumb_x=round(xp, 2), tail_shift=(round(dxt, 2), round(dyt, 2)), white_rows_old=tl - j,
                          white_rows_new=round(Yt - Ya, 1))
    # free part: new rows Ya-2 .. Yt, source rows j .. tl (even compression), x eased to plumb
    sy0, sy1 = int(np.floor(Ya)) - 3, int(np.ceil(Yt)) + 1
    yo = np.arange(sy0, sy1, dtype=np.float64)
    te = np.clip((yo - Ya) / P['strand_ease'], 0, 1)
    h00 = 2 * te ** 3 - 3 * te ** 2 + 1; h10 = te ** 3 - 2 * te ** 2 + te; h01 = -2 * te ** 3 + 3 * te ** 2; h11 = te ** 3 - te ** 2
    xt = h00 * xa + h10 * slope * P['strand_ease'] + h01 * xp
    xt = np.where(yo < Ya, xa + slope * (yo - Ya), xt)
    srow = j + (yo - Ya) * (tl - j) / (Yt - Ya)
    sx0, sx1 = 660, 760
    XS, YS = np.meshgrid(np.arange(sx0, sx1, dtype=np.float64), yo)
    mapx = XS - (xt - np.polyval(pc, np.clip(srow, j - 12, tl)))[:, None]
    mapy = np.repeat(srow[:, None], sx1 - sx0, 1)
    corr_free = corr.copy(); corr_free[tl + 1:] = 0
    # vertical pre-blur of the source (rows are compressed about 2x: avoid aliasing of the streaks)
    comp = (tl - j) / (Yt - Ya)
    sig = max(0.0, 0.5 * np.sqrt(max(comp ** 2 - 1, 0)))
    preS = np.concatenate([I * corr_free[..., None], corr_free[..., None]], axis=2)
    if sig > 0: preS = np.stack([ndi.gaussian_filter1d(preS[..., c], sig, axis=0) for c in range(4)], -1)
    ws = remap(preS, mapx, mapy, mode)
    As = np.clip(ws[..., 3], 0, 1); As[As < 0.01] = 0
    # fade in over the head layer's strand end (head layer is on top there anyway) and fade out into the tail
    Sc = np.clip(ws[..., :3], 0, 255) * (As > 0)[..., None]
    # tail: rigid translation (integer + subpixel via the same resampler)
    tx0, ty0, tx1, ty1 = 600, tl - 10, 760, 600
    XT, YT = np.meshgrid(np.arange(tx0, tx1, dtype=np.float64), np.arange(ty0, ty1, dtype=np.float64))
    preT = np.concatenate([I * tail_lay[..., None], tail_lay[..., None]], axis=2)
    wt = remap(preT, XT - dxt, YT - g_of(XT - dxt), mode)
    At = np.clip(wt[..., 3], 0, 1); At[At < 0.01] = 0
    Tc = np.clip(wt[..., :3], 0, 255) * (At > 0)[..., None]

    def compose(F1):
        O = F1.copy()
        reg = O[ty0:ty1, tx0:tx1]; O[ty0:ty1, tx0:tx1] = reg * (1 - At[..., None]) + Tc
        # the free part ends where the tail starts (cross-fade 3 rows so the joint has no step)
        fo = 1 - sst((yo - (Yt - 3)) / 3.0)
        As2 = As * fo[:, None]; Sc2 = Sc * fo[:, None, None]
        reg = O[sy0:sy1, sx0:sx1]; O[sy0:sy1, sx0:sx1] = reg * (1 - As2[..., None]) + Sc2
        # head layer on top
        O = O * (1 - Aw[..., None]) + Hw
        # the hair's cast shadow on the neck (cel band under the tips, as drawn in the base: band / pale skin ~ 0.84,0.80,0.79)
        sh = np.zeros_like(Aw); sh[6:] = Aw[:-6]
        sh = np.maximum(sh, np.roll(sh, -2, axis=0)); sh = cv2.GaussianBlur(sh, (0, 0), 0.8)
        zone = np.zeros((H, W), np.float32)
        for k, x in enumerate(ccols):
            zone[:int(np.floor(ct[k] + dch[k])) - 1, x] = 1.0
        a_sh = np.clip(sh - Aw, 0, 1) * zone * (1 - Aw)
        if not P.get('rows_to_front', True): a_sh[:] = 0     # the nape does not move: the base's drawn shadow stays
        O = O * (1 - a_sh[..., None] * (1 - np.array([0.84, 0.80, 0.79]))[None, None])
        return O, a_sh, As2

    O, a_sh, As2 = compose(F1)
    if P.get('replate') and not P.get('rows_to_front', True):
        # the base's background glow around the old head outline stays behind as a ghost when the head moves:
        # re-plate a band around the old and the new head outline (clean plate + the base's glow profile laid
        # around the NEW outlines + the image's own mottle), only where the head actually moved, then recompose
        import replate as RP
        med = np.median(I[0:200, 0:300].reshape(-1, 3), axis=0)
        fgo = ndi.binary_opening(np.abs(I - med).max(-1) > 25, iterations=1) & inroi
        fgn = ndi.binary_opening(np.abs(O - med).max(-1) > 25, iterations=1) & inroi
        hn = Aw > 0.5; ho = (a_head > 0.5)
        _, idx = ndi.distance_transform_edt(~hn, return_indices=True)
        DMn = DM[idx[0], idx[1]]
        wm = sst((DMn - 0.6) / 1.4).astype(np.float32)
        kept = (wm < 0.05) & inroi
        # smooth: no step where the kept nape zone begins, and no thin kept strips between nearest-pixel regions
        wm = np.clip(ndi.grey_closing(wm, size=(9, 9)), 0, 1)
        wm = cv2.GaussianBlur(wm, (0, 0), 4.0)
        kept &= wm < 0.05
        F1, Wrp, info['replate'] = RP.replate(F1, I, P['roi'], fgo, fgn, ho, hn, wmask=wm, extra_samples=kept,
                                              protect_drawn=False)   # the fixed layer holds no hair here: only old remnants
        O, a_sh, As2 = compose(F1)
    else:
        Wrp = np.zeros((H, W), np.float32)

    # ---- helix ball (#5): black stud at the moved centre
    import balls as Bm
    hc_old = (700.17, 309.66)
    hx, hy = ap(A, *hc_old)
    O = O.astype(np.float64)
    Bm.stud(O, (hx, hy), P['helix_d'], old_c=(hx, hy), old_r=0.6, pal=Bm.BLACK_EAR, protect_fn=lambda sub, xx, yy: np.zeros(sub.shape[:2], bool),
            shadow=(0.80, 0.69, 0.69), contact=dict(dx=0.85, dy=1.05, grow=0.4, blur=0.3, k=1.0),
            seat=dict(k=0.75, ang=10, half=60), fill='inpaint')
    info['helix_ball'] = dict(centre=(round(hx, 2), round(hy, 2)), d=P['helix_d'], metrics=Bm.ball_metrics(O, (hx, hy), P['helix_d']))

    # ---- guard: only the touched area may differ
    touched = np.zeros((H, W), bool)
    touched |= (Aw > 0) | oldh | sfix | (a_sh > 0) | (Wrp > 0)
    touched |= (np.abs(F1 - I).max(-1) > 0) & inroi
    tch = np.zeros((H, W), bool); tch[ty0:ty1, tx0:tx1] = At > 0; touched |= tch
    tch = np.zeros((H, W), bool); tch[sy0:sy1, sx0:sx1] = As2 > 0; touched |= tch
    hb = (int(hx) - 10, int(hy) - 10, int(hx) + 11, int(hy) + 11); touched[hb[1]:hb[3], hb[0]:hb[2]] = True
    O = np.where(touched[..., None], O, I)
    info['transform'] = dict(angle_deg_ccw=P['angle_deg'], scale=P['scale'], pivot=P['pivot'], shift=P['shift'],
                             affine_old_to_new=np.round(A, 6).tolist())
    if dbg:
        os.makedirs(dbg, exist_ok=True)
        save(dbg + '/F0.png', F0[y0:y1, x0:x1]); save(dbg + '/F1.png', F1[y0:y1, x0:x1])
        save(dbg + '/a_head.png', a_head[y0:y1, x0:x1] * 255); save(dbg + '/Aw.png', Aw[y0:y1, x0:x1] * 255)
        save(dbg + '/strand_all.png', strand_all[y0:y1, x0:x1] * 255.0); save(dbg + '/body.png', body[y0:y1, x0:x1] * 255.0)
    return O, info

def main():
    apx = argparse.ArgumentParser()
    apx.add_argument('--in', dest='inp', default=SCR + '/fly_closed/final/clothed_back.png')
    apx.add_argument('--front', default=V3 + '/level/B/front.png')
    apx.add_argument('--out', default=V3 + '/back/back_v3a.png')
    apx.add_argument('--work', default=V3 + '/back/work')
    apx.add_argument('--resample', default='up2', choices=['up2', 'l1'])
    apx.add_argument('--skip-pierce', action='store_true', help='reuse WORK/1_pierce.png')
    apx.add_argument('--debug')
    a = apx.parse_args()
    out = safe(a.out); work = a.work
    pierced = safe(work + '/1_pierce.png')
    if not a.skip_pierce:
        import make_view
        cfg = json.load(open(HERE + '/pd/views/clothed_back_test.json'))
        rep = make_view.run(cfg, a.inp, pierced)
        print('pierce', json.dumps({k: v for k, v in rep.items() if k != 'pieces'}))
    I = load(pierced); F = load(a.front)
    O, info = build(I, F, P, a.resample, a.debug)
    save(out, O)
    json.dump(info, open(safe(os.path.splitext(out)[0] + '_info.json'), 'w'), indent=1, default=float)
    print(json.dumps(info, default=float)[:3000])

if __name__ == '__main__':
    main()
