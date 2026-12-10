"""Chest swell, front view. Deterministic, no image model.

Starts from the approved flat canon front. Three steps, all confined to the tee chest panel
(the same panel polygon the flat build used) and to the two tee side edges at y ~766-802:

1. Print/panel micro-warp (geometry interpolation): the flat build moved the canon print by a
   smooth field fs (flat -> old print positions, chest_flat/front/pt/v2_flow.npy). Here the
   panel is resampled at x - p*T*fs, i.e. a fraction p of the way back toward the old,
   surface-following positions. T tapers to 0 well inside the panel edge.
2. Side easing (geometry): per-row horizontal push of each tee side edge outward by a smooth
   sin^2 bump; the edge, its outline and halo move rigidly; the tee interior is stretched over
   Sx px (slope 1 at both ends); the background wedge beyond is the canon pixels, never touched
   past its far side. Only background is covered, nothing is exposed.
3. Low-frequency shading: per-channel D = G_sigma(old fabric) - G_sigma(flat fabric) (print
   masked out, normalised convolution), added at gain g on the fabric only (print strokes keep
   their pixels), faded to 0 toward the panel edge. No line art, outline or print pixel is
   ever blended between versions.
"""
import numpy as np, cv2, sys
from PIL import Image

S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
FLAT = S + '/venice_help/turnaround/final/clothed_front.png'
OLD = S + '/venice_help/turnaround/final_bust_pre8dec/clothed_front.png'
FLOW = S + '/chest_flat/front/pt/v2_flow.npy'
FX0, FY0, FX1, FY1 = 680, 640, 1010, 830            # flow box
POLY = [(666,668),(690,656),(705,648),(720,636),(735,626),(750,620),(770,620),(790,622),(800,630),(820,642),(840,652),
        (860,658),(880,663),(895,672),(920,676),(950,680),(975,683),(1000,686),(1010,692),
        (1009,740),(1002,778),(994,790),(986,794),(978,796),(968,802),(958,814),(948,826),(930,830),(890,822),(840,816),
        (780,810),(735,814),(716,806),(706,800),(698,799),(688,798),(683,793),(677,786),(668,776),(662,760),(662,720)]
H_, W_ = 2496, 1664
BX0, BY0, BX1, BY1 = 640, 600, 1040, 860             # work box for shading
WIN_L = (766, 802)     # left (image-left, his right) edge easing rows
WIN_R = (776, 799)     # right (image-right, his left) edge easing rows

_c = {}
def load():
    if not _c:
        f8 = np.asarray(Image.open(FLAT).convert('RGB')); o8 = np.asarray(Image.open(OLD).convert('RGB'))
        _c.update(f8=f8, f=f8.astype(np.float32), o=o8.astype(np.float32), fs=np.load(FLOW))
        m = np.zeros((H_, W_), np.uint8); cv2.fillPoly(m, [np.array(POLY, np.int32)], 1)
        _c['poly'] = m.astype(bool)
    return _c

def lum(a): return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114

def inner_taper(erode, sig):
    m = load()['poly'].astype(np.uint8)
    m = cv2.erode(m, np.ones((2 * erode + 1, 2 * erode + 1), np.uint8)).astype(np.float32)
    return cv2.GaussianBlur(m, (0, 0), sig) * load()['poly']

# ---------- 1. print/panel micro-warp
def panel_warp(img, p):
    c = load()
    if p <= 0: return img.copy(), 0.0
    T = inner_taper(14, 6.0)
    dx = np.zeros((H_, W_), np.float32); dy = np.zeros((H_, W_), np.float32)
    dx[FY0:FY1, FX0:FX1] = c['fs'][..., 0]; dy[FY0:FY1, FX0:FX1] = c['fs'][..., 1]
    gx, gy = np.meshgrid(np.arange(W_, dtype=np.float32), np.arange(H_, dtype=np.float32))
    mx = gx - p * T * dx; my = gy - p * T * dy
    y0, y1, x0, x1 = 610, 840, 650, 1020
    out = img.copy()
    out[y0:y1, x0:x1] = cv2.remap(img, mx[y0:y1, x0:x1], my[y0:y1, x0:x1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    return out, float(np.abs(p * T * np.hypot(dx, dy)).max())

# ---------- 2. side easing
def isbg_row(row):
    l = lum(row); return (l > 120) & (np.abs(row[:, 0] - row[:, 2]) < 16)

def subpix(row, xi, side):
    """50% crossing between bg and tee near integer tee-edge pixel xi."""
    l = lum(row[xi - 4:xi + 5]); xs = np.arange(xi - 4, xi + 5)
    if side == 'R': l = l[::-1]; xs = xs[::-1]
    mid = (l.max() + l.min()) / 2
    for k in range(len(l) - 1):
        if l[k] >= mid > l[k + 1]:
            t = (l[k] - mid) / (l[k] - l[k + 1]); return xs[k] + t * (xs[k + 1] - xs[k])
    return float(xi)

def bump(y, win):
    a, b = win; t = np.clip((y - a) / (b - a), 0, 1); return np.sin(np.pi * t) ** 2

def side_ease(img, AL, AR, Sx=30, H=3, CF=3):
    out = img.copy(); info = []
    x = np.arange(W_, dtype=np.float64)
    for side, win, A in (('L', WIN_L, AL), ('R', WIN_R, AR)):
        for y in range(win[0], win[1] + 1):
            d = A * bump(y, win)
            if d < 0.02: continue
            row = img[y]; bg = isbg_row(row)
            if side == 'L':
                xx = 760
                while not bg[xx]: xx -= 1
                ei = xx + 1; xf = xx
                while bg[xf]: xf -= 1          # far side of the wedge (last non-bg pixel)
                wedge = ei - 1 - xf
            else:
                xx = 930
                while not bg[xx]: xx += 1
                ei = xx - 1; xf = xx
                while bg[xf]: xf += 1
                wedge = xf - ei - 1
            if (side == 'L' and not 685 <= ei <= 705) or (side == 'R' and not 970 <= ei <= 990): continue
            e = subpix(row, ei, side)
            avail = wedge - d
            Hh = min(H, max(0.0, avail - 1.5)); Cf = min(CF, max(0.0, avail - 1.5 - Hh))
            src = x.copy(); s = 1 if side == 'L' else -1      # s: inward direction (+x for L)
            # inward band: new [e - s*d, e + s*Sx] <- old [e, e + s*Sx]
            k = (Sx + d) / Sx
            if side == 'L':
                band = (x >= e - d) & (x <= e + Sx); r = (x[band] - (e - d)) / (Sx + d)
                src[band] = e + Sx * (k * r + (1 - k) * (3 * r * r - 2 * r ** 3))
                halo = (x >= e - d - Hh - Cf) & (x < e - d); src[halo] = x[halo] + d
            else:
                band = (x <= e + d) & (x >= e - Sx); r = ((e + d) - x[band]) / (Sx + d)
                src[band] = e - Sx * (k * r + (1 - k) * (3 * r * r - 2 * r ** 3))
                halo = (x <= e + d + Hh + Cf) & (x > e + d); src[halo] = x[halo] - d
            lo = int(np.floor(e - d - Hh - Cf - 2 if side == 'L' else e - Sx - 2))
            hi = int(np.ceil(e + Sx + 2 if side == 'L' else e + d + Hh + Cf + 2))
            seg = cv2.remap(img[y:y + 1].astype(np.float32), src[None, :].astype(np.float32),
                            np.zeros((1, W_), np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)[0]
            new = out[y].copy()           # keeps the other side's change on shared rows
            new[lo:hi + 1] = seg[lo:hi + 1]
            # cross-fade halo -> canon background
            if Cf > 0:
                if side == 'L':
                    x0 = e - d - Hh - Cf; xs = np.arange(int(np.floor(x0)) - 1, int(np.ceil(e - d - Hh)) + 1)
                    al = np.clip((xs - x0) / Cf, 0, 1)[:, None]
                else:
                    x0 = e + d + Hh + Cf; xs = np.arange(int(np.floor(e + d + Hh)) - 1, int(np.ceil(x0)) + 2)
                    al = np.clip((x0 - xs) / Cf, 0, 1)[:, None]
                new[xs] = al * new[xs] + (1 - al) * img[y, xs]
            # never touch the far side of the wedge or anything beyond it
            if side == 'L':
                far = int(np.floor(e - d - Hh - Cf)) - 1; new[:max(far, xf + 1)] = img[y, :max(far, xf + 1)]
            else:
                far = int(np.ceil(e + d + Hh + Cf)) + 1; new[min(far, xf):] = img[y, min(far, xf):]
            out[y] = new
            info.append((side, y, round(float(e), 2), round(float(d), 2), int(wedge)))
    return out, info

# ---------- 3. low-frequency shading
def fabric_mask(a):
    l = lum(a)
    pr = (l > 70)
    pr[:655] = False; pr[815:] = False; pr[:, :715] = False; pr[:, 995:] = False
    pr = cv2.dilate(pr.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)
    return ((l < 90) & ~pr & load()['poly']).astype(np.float32)

def lowf(a, m, sig):
    den = cv2.GaussianBlur(m, (0, 0), sig)
    return np.stack([cv2.GaussianBlur(a[..., k] * m, (0, 0), sig) for k in range(3)], -1) / np.maximum(den, 1e-3)[..., None], den

def ink(a):
    """dark drawn-line pixels (outlines, folds): much darker than their 7 px neighbourhood."""
    l = lum(a); return l < cv2.GaussianBlur(l, (0, 0), 3.0) - 6

def shading_delta(sig=10.0, clip=4.5):
    """Low-frequency shading difference old - flat, measured only on fabric pixels that are
    fabric in BOTH images (print of either version and ink lines of either version excluded),
    differenced per pixel first, then low-passed by normalised convolution, then soft-clipped
    (tanh) so the old's strong rim-light crescent cannot dominate."""
    c = load(); key = ('D', sig, clip)
    if key in c: return c[key]
    sl = (slice(BY0, BY1), slice(BX0, BX1))
    f = c['f'][sl]; o = c['o'][sl]
    m = (fabric_mask(c['f'])[sl] > 0) & (fabric_mask(c['o'])[sl] > 0) & ~ink(f) & ~ink(o)
    m = m.astype(np.float32)
    den = cv2.GaussianBlur(m, (0, 0), sig)
    Dl = np.stack([cv2.GaussianBlur((o[..., k] - f[..., k]) * m, (0, 0), sig) for k in range(3)], -1) / np.maximum(den, 1e-3)[..., None]
    Dl *= (den > 0.05)[..., None]
    L = lum(Dl)
    if clip > 0:
        sc = np.where(np.abs(L) > 1e-3, clip * np.tanh(L / clip) / np.where(np.abs(L) > 1e-3, L, 1), 1.0)
        Dl = Dl * sc[..., None]
    D = np.zeros((H_, W_, 3), np.float32); D[sl] = Dl
    c[key] = D
    return D

def apply_shading(img, g, sig=10.0, clip=4.5):
    if g <= 0: return img.copy()
    D = shading_delta(sig, clip)
    Mp = inner_taper(6, 4.0)[..., None]
    l = lum(img)
    alpha = np.clip((l - 45) / 50, 0, 1)[..., None]       # print strokes keep their pixels
    return img + g * D * Mp * (1 - alpha)

def shade_all(img, g, lam, shade, lift, sig=12.0, clip=4.5):
    """old-vs-flat low-frequency difference (gain g) + soft two-lobe pec field (pec_lobes.py),
    applied as a multiplicative tone change on fabric only; print strokes are protected."""
    import pec_lobes as PL
    Mp = inner_taper(6, 4.0)
    l = lum(img)
    base = np.maximum(cv2.GaussianBlur(l, (0, 0), 8), 6)
    alpha = np.clip((l - base - 6) / 25, 0, 1)          # print strokes (well above local fabric) keep their pixels
    Fl = PL.field(H_, W_, lam, shade, lift) + g * lum(shading_delta(sig, clip))
    fac = 1 + Fl * Mp * (1 - alpha) / base
    return img * fac[..., None], fac

def build(lv):
    """lv: dict(p, AL, AR, g, lam, shade, lift)"""
    c = load(); f = c['f']
    a, pmax = panel_warp(f, lv['p'])
    a, sinfo = side_ease(a, lv['AL'], lv['AR'])
    a, fac = shade_all(a, lv['g'], lv['lam'], lv['shade'], lv['lift'])
    o8 = np.clip(np.round(a), 0, 255).astype(np.uint8)
    # only the tee chest panel and the two eased edge strips may differ from the canon
    allow = c['poly'].copy()
    for side, y, e, d, wd in sinfo:
        if side == 'L': allow[y, 640:760] = True
        else: allow[y, 930:1040] = True
    o8[~allow] = c['f8'][~allow]
    return o8, dict(print_shift_max=pmax, side=sinfo, fac_min=float(fac.min()), fac_max=float(fac.max()))
