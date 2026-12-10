"""Bring the body detail (anatomy strokes, cel shading) back into the pale tan-line bands.

python detail_band.py cur.png src.png dst.png cfg.json [debug.png]
cur = current image (its band geometry, freckles and everything outside the bands are kept)
src = aligned source that still has the detail running through the band area (raw generation / earlier version)
cfg = {"regions": [{"poly": [[x,y],...],      pixels that may change
                    "src_median": 0,          median size applied to src skin (kills raw freckles), 0 = off
                    "freckles": false,        keep cur's freckles (ratio to its local base) on top
                    "seam": 2,                px around src's own tan/pale edges that are re-filled from neighbours
                    "tan_reach": 0,           also rebuild cur tan pixels this close to the band where cur != src
                    "lit_max": [246,208,177]}]}
In the band (cur pale), every pixel becomes pale(src): src's own pale pixels as they are, src's tan pixels mapped
tan->pale per channel (shade (188,116,90)->(210,168,136), lit (228,162,138)->(243,204,172)); ink strokes in src are
unmixed from the skin under them and laid back on top. Band edges keep cur's antialiasing (blend by pale coverage).
"""
import json, sys
import cv2, numpy as np
from PIL import Image, ImageDraw

cur_p, src_p, dst_p, cfg_p = sys.argv[1:5]
dbg_p = sys.argv[5] if len(sys.argv) > 5 else None
cfg = json.load(open(cfg_p))
cur = np.asarray(Image.open(cur_p).convert('RGB')).astype(np.float32)
src0 = np.asarray(Image.open(src_p).convert('RGB')).astype(np.float32)
H, W = cur.shape[:2]
INK = np.array([16, 8, 6], np.float32)
K = np.array([33 / 40, 36 / 46, 36 / 48], np.float32)
C = np.array([210, 168, 136], np.float32) - K * np.array([188, 116, 90], np.float32)


def lum(x):
    return 0.3 * x[..., 0] + 0.59 * x[..., 1] + 0.11 * x[..., 2]


TS = np.array([188, 116, 90], np.float32); PS = np.array([210, 168, 136], np.float32)
YTS, YPS = float(lum(TS)), float(lum(PS))


def to_pale(u):
    # affine tan->pale in the tan range; darker than tan shade: pale shade scaled by luminance (no green cast)
    a = u * K + C
    y = lum(u)
    d = PS * np.clip(y / YTS, 0.05, 2)[..., None] ** np.array([0.85, 1.2, 1.3], np.float32)
    w = np.clip((YTS - 6 - y) / 20, 0, 1)[..., None]
    return a * (1 - w) + d * w


PL = np.array([243, 204, 172], np.float32); YPL = float(lum(PL))


def pale_family(u, ys=None, yl=None):
    # src's own pale pixels vary in hue (greyish, pinkish): keep their brightness, use the standard pale colours
    y = lum(u)
    if ys is not None:                       # src's own pale shade/lit luminances -> the standard ones
        y = YPS + (y - ys) / (yl - ys) * (YPL - YPS)
    t = ((y - YPS) / (YPL - YPS))[..., None]
    mid = PS + np.clip(t, 0, 1.0) * (PL - PS)
    dark = PS * np.clip(y / YPS, 0.05, 2)[..., None] ** np.array([0.85, 1.2, 1.3], np.float32)
    return np.where(t < 0, dark, mid)


def to_tan(u):
    a = (u - C) / K
    y = lum(u)
    d = TS * (y / YPS)[..., None]
    w = np.clip((YPS - 6 - y) / 20, 0, 1)[..., None]
    return a * (1 - w) + d * w


def poly_mask(pts):
    m = Image.new('L', (W, H), 0)
    ImageDraw.Draw(m).polygon([tuple(p) for p in pts], fill=1)
    return np.asarray(m).astype(bool)


def skin_of(a):
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    gr = G / np.maximum(R, 1)
    red = (R > 110) & (gr < 0.5)
    hair = (gr > 0.86) & (R > 200) & (B < R - 25)
    return (R - B > 18) & (R > 60) & ~red & ~hair


def ncfill(img, ok, sigmas=(1.5, 3, 6, 12)):
    img = img if img.ndim == 3 else img[..., None]
    out = img.copy(); done = ok.copy(); okf = ok.astype(np.float32)
    for s in sigmas:
        w = cv2.GaussianBlur(okf, (0, 0), s)
        num = np.stack([cv2.GaussianBlur(np.ascontiguousarray(img[..., c] * okf), (0, 0), s) for c in range(img.shape[2])], -1)
        f = ~done & (w > 0.05)
        out[f] = (num / np.maximum(w[..., None], 1e-4))[f]; done |= f
    return out


out = cur.copy()
dbg = cur.copy()
for r in cfg['regions']:
    reg = poly_mask(r['poly'])
    Rc, Gc = cur[..., 0], cur[..., 1]
    grc = Gc / np.maximum(Rc, 1)
    cskin = skin_of(cur) & (lum(cur) > 60) & (cur[..., 0] - cur[..., 2] > 45) & (cur[..., 2] / np.maximum(cur[..., 0], 1) < 0.76)
    grm = cv2.medianBlur(np.clip(grc * 200, 0, 255).astype(np.uint8), 7).astype(np.float32) / 200
    # pale coverage of each pixel: its G/R between the local clear tan and the local clear pale (keeps cur's AA)
    cpal = cskin & reg & (grc > 0.785) & (grm > 0.785)
    ctan = cskin & reg & (grc < 0.72) & ~cv2.dilate(cpal.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
    gt = ncfill(grc.astype(np.float32), ctan, (2, 4, 8, 16))[..., 0]
    gp = ncfill(grc.astype(np.float32), cpal, (2, 4, 8, 16))[..., 0]
    cb = np.clip((grc - gt) / np.maximum(gp - gt, 0.03), 0, 1)
    cb[ctan] = 0
    inner = cv2.erode(((grm > 0.785) & cskin).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
    cb[inner] = 1
    nb = cv2.dilate(cpal.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
    cb[~nb & ~inner] = 0                                      # only near the band
    cb[~(reg & cskin)] = 0

    S = src0.copy()
    sY = lum(S)
    sink = sY < 60
    nearink = cv2.dilate(sink.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
    med = r.get('src_median', 0)
    if med:
        sm = cv2.medianBlur(np.clip(S, 0, 255).astype(np.uint8), med).astype(np.float32)
        S = np.where((skin_of(S) & ~nearink)[..., None], sm, S)
        sY = lum(S)
    sskin = skin_of(S)
    grS_ = S[..., 1] / np.maximum(S[..., 0], 1); brS = S[..., 2] / np.maximum(S[..., 0], 1)
    contam = np.where(grS_ < 0.76, brS > 0.62, brS > 0.75)     # blue cast from rim light / denim AA
    valid = ~contam & sskin & ~nearink & (sY > 100) & (S[..., 0] - S[..., 2] > 45) & (S[..., 1] / np.maximum(S[..., 0], 1) < 0.87)
    grS = S[..., 1] / np.maximum(S[..., 0], 1)
    thr, soft = r.get('thr', 0.775), r.get('soft', 0.025)
    ys_, yl_ = r.get('src_pale', [YPS, YPL])
    upale = grS > thr
    cf = ncfill(upale.astype(np.float32), valid, (1, 2, 4, 8))[..., 0]
    cls = np.where(valid, upale, cf > 0.5)                    # pale class, filled under strokes
    loc_p = ncfill(S, valid & upale, (1.5, 3, 6, 12))
    loc_t = ncfill(S, valid & ~upale, (1.5, 3, 6, 12))
    loc = np.where(cls[..., None], loc_p, loc_t)
    al = np.clip((lum(loc) - sY) / np.maximum(lum(loc) - 12, 1), 0, 1)
    al[(sY > lum(loc) - 8) | ~nearink] = 0
    U = (S - INK * al[..., None]) / np.maximum(1 - al[..., None], 0.05)
    U = np.where(al[..., None] > 0.6, loc, U)
    # soft class: pixels part-way between tan and pale (src's own band edge AA) are mapped part-way
    grU = U[..., 1] / np.maximum(U[..., 0], 1)
    t = np.clip((grU - thr + soft) / (2 * soft), 0, 1)
    t = np.where(valid, t, cls.astype(np.float32))[..., None]
    tp = to_pale(U)
    tp = 0.4 * tp + 0.6 * pale_family(tp)                     # keep the pale hue family (no green/grey casts)
    P = t * pale_family(U, ys_, yl_) + (1 - t) * tp
    T = t * to_tan(U) + (1 - t) * U
    lm = np.array(r.get('lit_max', [246, 208, 177]), np.float32)
    P = np.minimum(P, lm)
    good = valid | (nearink & ((sskin & ~contam) | (sY < 60)))  # skin or stroke pixels of src
    sden = (S[..., 2] > S[..., 0] + 12) & (sY > 40)
    sgar = cv2.dilate(sden.astype(np.uint8), np.ones((11, 11), np.uint8)).astype(bool)
    good &= ~(sgar & ~valid)                                  # garment outlines of src are not body strokes
    al[sgar & ~valid] = 0
    sw = r.get('seam', 2)
    bad = ~good
    if sw:
        c8 = cls.astype(np.uint8); k = np.ones((2 * sw + 1, 2 * sw + 1), np.uint8)
        bad |= (cv2.dilate(c8, k) > 0) & (cv2.erode(c8, k) == 0) & (al < 0.05)
    P = ncfill(P, ~bad, (1.0, 2, 4, 8)); T = ncfill(T, ~bad, (1.0, 2, 4, 8))
    newP = INK * al[..., None] + P * (1 - al[..., None])
    newT = INK * al[..., None] + T * (1 - al[..., None])
    if r.get('freckles'):
        base = cv2.medianBlur(np.clip(cur, 0, 255).astype(np.uint8), 9).astype(np.float32)
        ratio = np.clip(cur / np.maximum(base, 1), 0.3, 1.0)
        fr = (lum(cur) < lum(base) - 6) & (cb > 0.9)
        if r.get('freckle_poly'):
            fr &= poly_mask(r['freckle_poly'])
        newP = np.where(fr[..., None], newP * ratio, newP)
    w = cb[..., None]
    blend = newP * w + newT * (1 - w)
    m = cb > 0
    tr = r.get('tan_reach', 0)
    if tr:
        near = cv2.dilate((cb > 0.5).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * tr + 1, 2 * tr + 1))).astype(bool)
        diff = np.abs(cur - src0).max(-1) > 6
        diff = cv2.dilate(diff.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
        mt = near & diff & reg & cskin & (cb == 0) & good
        m = m | mt
    # isolated single-pixel specks inside the band (old ghost-edge leftovers), not freckles or strokes
    bY = lum(blend)
    med3 = cv2.medianBlur(np.clip(blend, 0, 255).astype(np.uint8), 3).astype(np.float32)
    dev = np.abs(bY - lum(med3)) > 5
    nbr = cv2.filter2D(dev.astype(np.float32), -1, np.ones((3, 3), np.float32)) - dev
    spk = dev & (nbr == 0) & (cb >= 1) & (al < 0.05)
    if r.get('freckles'):
        fz = poly_mask(r['freckle_poly']) if r.get('freckle_poly') else np.ones((H, W), bool)
        spk &= ~fz
    blend[spk] = med3[spk]
    out[m] = blend[m]
    dbg[m] = dbg[m] * 0.6 + np.array([0, 255, 0]) * 0.4
    print('changed px', int(m.sum()))
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(dst_p)
if dbg_p:
    Image.fromarray(np.clip(dbg, 0, 255).astype(np.uint8)).save(dbg_p)
