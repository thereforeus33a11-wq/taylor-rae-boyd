"""Round 3: build the toothy resting mouths R1-R4 by hand painting (supersampled vector + warp of his own lip fills).
Writes only under scratchpad/mouth3/ and /dev/shm/m3b/. Usage: python3 build3.py R1 [R2 ...]
Coordinates: image px on the 1664x2496 closed-fly front. Pixel (x, y) covers x-0.5..x+0.5.
"""
import os, sys, json
import numpy as np, cv2
from PIL import Image
from scipy.interpolate import PchipInterpolator
from scipy import ndimage as ndi
from scipy.spatial import cKDTree

SCR = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
BASE = SCR + '/fly_closed/final/clothed_front.png'
OUT = SCR + '/mouth3'
sys.path.insert(0, OUT + '/tools/from_mouth2')
import mouthlib as ML   # measure(), cut_bite()

PLAN = json.load(open(OUT + '/measure/plan_geometry.json'))['options']
ROI = (790, 434, 898, 490)
SS = 8
CR0, CL0 = (820.0, 461.5), (862.0, 458.5)
BITES0 = {'R': (823.2, 471.8), 'L': (856.8, 469.0)}
TUNE = json.load(open(OUT + '/tools/tune.json')) if os.path.exists(OUT + '/tools/tune.json') else {}


def hx(h):
    h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32)


def safe(p):
    rp = os.path.realpath(p)
    if not (rp.startswith(os.path.realpath(OUT) + '/') or rp.startswith('/dev/shm/m3b')):
        raise PermissionError(rp)
    os.makedirs(os.path.dirname(rp), exist_ok=True)
    return rp


def pch(pts):
    p = np.array(pts, float)
    f = PchipInterpolator(p[:, 0], p[:, 1])
    a, b = p[0, 0], p[-1, 0]
    return lambda x: f(np.clip(np.asarray(x, float), a, b))


def lerp(a, b, t):
    t = np.asarray(t, np.float32)[..., None] if np.ndim(t) else t
    return a + (b - a) * t


def smooth01(t):
    t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)


# --------------------------------------------------------------------------------------------- grids
x0, y0, x1, y1 = ROI
W, H = x1 - x0, y1 - y0
_o = (np.arange(SS) + 0.5) / SS - 0.5
GX = (x0 + np.repeat(np.arange(W), SS) + np.tile(_o, W))[None, :].repeat(H * SS, 0)
GY = (y0 + np.repeat(np.arange(H), SS) + np.tile(_o, H))[:, None].repeat(W * SS, 1)


def down(img_ss):
    """area-average SS -> 1x"""
    if img_ss.ndim == 2:
        return img_ss.reshape(H, SS, W, SS).mean(axis=(1, 3))
    return img_ss.reshape(H, SS, W, SS, -1).mean(axis=(1, 3))


def over(dst, A, col):
    A = np.clip(A, 0, 1)[..., None].astype(np.float32)
    col = np.asarray(col, np.float32)
    dst[:] = dst * (1 - A) + col * A


def stroke(samples, widths, alphas=None, cols=None):
    """Coverage (SS grid) of a variable-width stroke, plus per-pixel nearest-sample index."""
    samples = np.asarray(samples, float)
    tree = cKDTree(samples)
    bx0, by0 = samples.min(0) - 3; bx1, by1 = samples.max(0) + 3
    sel = (GX >= bx0) & (GX <= bx1) & (GY >= by0) & (GY <= by1)
    P = np.stack([GX[sel], GY[sel]], 1)
    d, k = tree.query(P)
    widths = np.asarray(widths, float)
    cov = np.zeros(GX.shape, np.float32); idx = np.zeros(GX.shape, int)
    c = (d - widths[k] / 2 <= 0).astype(np.float32)
    if alphas is not None:
        c *= np.asarray(alphas, float)[k]
    cov[sel] = c; idx[sel] = k
    return cov, idx


def in_tri(tri, X, Y):
    (ax, ay), (bx, by), (cx, cy) = tri
    def s(px, py, qx, qy, rx, ry):
        return (px - rx) * (qy - ry) - (qx - rx) * (py - ry)
    d1 = s(X, Y, ax, ay, bx, by); d2 = s(X, Y, bx, by, cx, cy); d3 = s(X, Y, cx, cy, ax, ay)
    neg = (d1 < 0) | (d2 < 0) | (d3 < 0); pos = (d1 > 0) | (d2 > 0) | (d3 > 0)
    return ~(neg & pos)


def polyline(pts, n=None, step=0.04):
    p = np.array(pts, float)
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
    n = n or max(int(s[-1] / step), 20)
    if len(p) == 2:
        t = np.linspace(0, 1, n); return p[0] + (p[1] - p[0]) * t[:, None]
    fx = PchipInterpolator(s, p[:, 0]); fy = PchipInterpolator(s, p[:, 1])
    ss = np.linspace(0, s[-1], n)
    return np.stack([fx(ss), fy(ss)], 1)


# --------------------------------------------------------------------------------------------- base prep
def load_base():
    return np.asarray(Image.open(BASE).convert('RGB')).copy()


def jaw_mask(a):
    lum = a.astype(np.float32) @ np.array([0.299, 0.587, 0.114], np.float32)
    j = np.zeros(lum.shape, bool)
    j[470:520, 760:930] = lum[470:520, 760:930] < 150
    for (bx, by) in BITES0.values():
        j[int(by) - 8:int(by) + 9, int(bx) - 8:int(bx) + 9] = False
    return j


def old_lip_mask(a):
    f = a.astype(np.float32)
    rg = f[..., 0] - f[..., 1]
    m = np.zeros(rg.shape, bool)
    m[447:472, 815:868] = rg[447:472, 815:868] >= 44
    lab = ndi.label(m)[0]
    keep = lab == lab[462, 841]
    keep = ndi.binary_closing(keep, iterations=2)
    keep = ndi.binary_fill_holes(keep)
    return ndi.binary_dilation(keep, iterations=3)   # takes the pale rim and the soft shadow with it


def clean_skin(a, rng):
    """Remove old lips and bites; refill with smooth skin + matching grain."""
    hole = old_lip_mask(a)
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    for (bx, by) in BITES0.values():
        hole |= np.hypot(xx - bx, yy - by) <= 6.3
    h8 = hole.astype(np.uint8) * 255
    sub = (slice(400, 520), slice(760, 930))
    inp = cv2.inpaint(np.ascontiguousarray(a[sub]), np.ascontiguousarray(h8[sub]), 7, cv2.INPAINT_TELEA).astype(np.float32)
    # smooth field: blur only the filled values, normalised by a mask that excludes the jaw / dark pixels
    f = a[sub].astype(np.float32)
    lum = f @ np.array([0.299, 0.587, 0.114], np.float32)
    ok = (lum > 175).astype(np.float32)
    fill = inp.copy()
    hm = hole[sub]
    for _ in range(3):
        num = cv2.GaussianBlur(fill * ok[..., None], (0, 0), 3.0)
        den = cv2.GaussianBlur(ok, (0, 0), 3.0)[..., None]
        sm = num / np.maximum(den, 1e-3)
        fill[hm] = sm[hm]
    # grain: measured from skin around the mouth
    patch = f[40:50, 40:60]  # y 440-450, x 800-820
    hp = patch - cv2.GaussianBlur(patch, (0, 0), 2.0)
    sd = float(hp.std(axis=(0, 1)).mean())
    g = rng.normal(0, 1, hm.shape).astype(np.float32)
    g = cv2.GaussianBlur(g, (0, 0), 0.6); g *= sd / max(g.std(), 1e-6)
    tint = np.array([1.0, 0.92, 0.95], np.float32)
    fill[hm] += g[hm][:, None] * tint
    out = a.astype(np.float32).copy()
    out[sub] = np.where(hm[..., None], fill, out[sub])
    return out, hole, sd


# --------------------------------------------------------------------------------------------- option geometry
class Geo:
    def __init__(self, key):
        g = dict(PLAN[key]); g.update(TUNE.get(key, {}).get('geo', {})); self.key = key; self.g = g
        self.CR = tuple(map(float, g['CR'])); self.CL = tuple(map(float, g['CL']))
        self.top = pch(g['upper_top']); self.ulb = pch(g['ul_bot']); self.bot = pch(g['lower_bot'])
        if 'll_top' in g:
            lt = pch(g['ll_top']); xa = g['ll_top'][0][0]
            self.llt = lambda x: np.where(np.asarray(x) >= xa, np.maximum(lt(x), self.ulb(x)), self.ulb(x))
        else:
            self.llt = self.ulb
        self.tb = pch(g['teeth_bot']) if 'teeth_bot' in g else None

    def u(self, x):
        return (np.asarray(x, float) - self.CR[0]) / (self.CL[0] - self.CR[0])


# --------------------------------------------------------------------------------------------- build
LIP_UP = hx('#C47372'); LIP_UP_EDGE = hx('#B16564'); RIM_UP = hx('#F6D0CA')
LIP_LO = hx('#D88989'); HL = hx('#E7A2A2'); HL_PEAK = hx('#EFA9A9')
SHADOW = hx('#DFB0A8'); RIM_LO = hx('#EAB7B0')
CORE = hx('#3D0000'); MID = hx('#A85A5A'); TIP = hx('#A86462'); AA = hx('#975455')
T_BODY = hx('#E8DCE0'); T_LIGHT = hx('#EDE4E7'); T_TOP = hx('#D6C8CC'); T_HAIR = hx('#CDBFC3'); T_HAIR2 = hx('#C9B9BD')
T_SHADE = hx('#D3C5CA')
INT_D = hx('#5E2226'); INT_M = hx('#7A3436')
CREASE = hx('#C98A86')


def line_profile(u, key):
    """his lip line: pale tips, two dark strokes, mid-tone centre. returns colour (N,3), width (N), alpha (N)."""
    t = TUNE.get(key, {})
    d1 = t.get('dark_R', (0.07, 0.30)); d2 = t.get('dark_L', (0.66, 0.92))
    col = np.empty((len(u), 3), np.float32); wid = np.empty(len(u)); al = np.ones(len(u))
    for i, uu in enumerate(u):
        # darkness 0 (mid) .. 1 (core)
        def bump(a, b, r=0.06):
            return smooth01((uu - a) / r) * smooth01((b - uu) / r)
        dk = max(bump(*d1), bump(*d2))
        c = MID + (CORE - MID) * dk
        # tips
        tipw = min(uu, 1 - uu)
        if tipw < 0.06:
            s = tipw / 0.06
            c = TIP + (c - TIP) * s
        col[i] = c
        wid[i] = 0.35 + 0.85 * smooth01(tipw / 0.05)
        wid[i] *= (1.0 + 0.15 * dk)
    return col, wid, al


def teeth_col(X, Y, tx0, tx1, ulb, t):
    """one soft band: shade toward the ends and under the upper lip, lightest in the middle; no outlines"""
    uu = (X - tx0) / (tx1 - tx0)
    cen = smooth01(1 - np.abs(uu - 0.5) / 0.5)
    END = hx(t.get('t_end', '#CBBCC1'))
    if 'tpeak' in t:
        pa, pb, fade = t['tpeak']
        d = np.maximum(np.maximum(pa - X, X - pb), 0)
        wb = smooth01(1 - d / fade)
        wl = smooth01(1 - d / max(fade * 0.45, 1e-3))
    else:
        wb = smooth01(cen * 1.8); wl = smooth01((cen - 0.6) / 0.4)
    col = END[None, None] + (T_BODY - END)[None, None] * wb[..., None]
    col = col + (T_LIGHT - T_BODY)[None, None] * (wl * t.get('t_light', 0.8))[..., None]
    ty = Y - ulb
    topr = (np.clip(1 - (ty - 0.2) / t.get('t_top_rows', 1.5), 0, 1) * t.get('t_top_a', 0.9))[..., None]
    col = col * (1 - topr) + T_TOP[None, None] * topr
    return col


def build(key, base, clean, rng, variant=None):
    G = Geo(key); g = G.g
    t = dict(TUNE.get(key, {}))
    if variant: t.update(variant)
    xR, xL = G.CR[0], G.CL[0]
    X, Y = GX, GY
    inx = (X >= xR) & (X <= xL)
    top, ulb, llt, bot = G.top(X), G.ulb(X), G.llt(X), G.bot(X)
    upper = inx & (Y >= top) & (Y < ulb)
    opening = inx & (Y >= ulb) & (Y < llt)
    lower = inx & (Y >= llt) & (Y <= bot)
    mouth = upper | opening | lower

    # ---- canvas = clean skin, supersampled (nearest)
    cs = clean[y0:y1, x0:x1].astype(np.float32)
    canvas = np.repeat(np.repeat(cs, SS, 0), SS, 1)

    # ---- lip shadow under the lower lip and pale rim above the upper lip
    u = G.u(X)
    ends = smooth01(np.minimum(u, 1 - u) / 0.18)
    dy = Y - bot
    sh = np.where(inx & (dy > 0), np.clip(1 - (dy - 1.2) / 5.5, 0, 1) * 0.75, 0) * ends
    over(canvas, sh, SHADOW)
    rim = np.where(inx & (dy > 0.4) & (dy < 1.6), 0.7, 0) * ends
    over(canvas, rim, RIM_LO)
    dt = top - Y
    rimu = np.where(inx & (dt > 0) & (dt < 1.3), 0.85, 0) * smooth01(np.minimum(u, 1 - u) / 0.12)
    over(canvas, rimu, RIM_UP)

    # ---- lip fills: warp of his own lips
    m = ML.measure(base)
    bU, bL, bD = pch(list(zip(m['xs'], m['U']))), pch(list(zip(m['xs'], m['L']))), pch(list(zip(m['xs'], m['D'])))
    ub = 0.10 + 0.80 * np.clip(u, 0, 1)
    xb = CR0[0] + ub * (CL0[0] - CR0[0])
    U0, L0, D0 = bU(xb), bL(xb), bD(xb)
    tu = np.clip((Y - top) / np.maximum(ulb - top, 1e-3), 0, 1)
    tl = np.clip((Y - llt) / np.maximum(bot - llt, 1e-3), 0, 1)
    yb = np.where(Y < ulb, (U0 + 0.9) + tu * ((L0 - 1.9) - (U0 + 0.9)), (L0 + 2.0) + tl * ((D0 - 0.9) - (L0 + 2.0)))
    warped = cv2.remap(base.astype(np.float32), xb.astype(np.float32), yb.astype(np.float32), cv2.INTER_LINEAR)
    # gentle flatten toward his cel colours (keeps his soft gradient, removes stretch streaks)
    wb = cv2.GaussianBlur(warped, (0, 0), SS * 0.45)
    warped = warped * 0.5 + wb * 0.5
    # lower-lip thickness may differ: re-centre the highlight under the line (his style)
    canvas[upper] = warped[upper]
    canvas[lower] = warped[lower]
    # upper lip: slight darkening toward the top edge (his #B16564 edge row)
    ed = np.where(upper & (Y - top < 0.9), 0.35, 0)
    over(canvas, ed, LIP_UP_EDGE)
    # stretched lower lip: keep a highlight band just under the line / opening, centre only
    hlA = np.where(lower & (Y - llt < t.get('hl_rows', 2.0)) & (Y - llt > 0.3), 1, 0) * smooth01(1 - np.abs(u - t.get('hl_u', 0.47)) / 0.22) * t.get('hl_a', 0.45)
    over(canvas, hlA, HL)

    # ---- opening: teeth / interior
    kind = g.get('teeth', {}).get('kind')
    tx0, tx1 = g['teeth']['x'] if 'teeth' in g else (0, 0)
    if opening.any():
        # interior first (whole opening)
        over(canvas, opening.astype(np.float32), hx(t.get('int_d', '#5E2226')))
        if kind in ('clenched', 'upper'):
            txs = smooth01((X - tx0) / 2.0) * smooth01((tx1 - X) / 2.0)
            tmask = opening * txs
            # teeth colour: lighter centre, shade toward the ends and under the upper lip
            col = teeth_col(X, Y, tx0, tx1, ulb, t)
            A = np.clip(tmask, 0, 1)[..., None]
            canvas[:] = canvas * (1 - A) + col * A
            # bite line (clenched): broken hairline at frac of the band
            if kind == 'clenched':
                bf = g['teeth']['biteline_frac']; bx0_, bx1_ = t.get('biteline_x', g['teeth']['biteline_x'])
                xs = np.arange(bx0_, bx1_ + 0.01, 0.04)
                ys = G.ulb(xs) + bf * (G.llt(xs) - G.ulb(xs))
                # break it: dashes
                dash = t.get('dashes', [(0.0, 0.36), (0.44, 0.74), (0.82, 1.0)])
                ss_ = (xs - bx0_) / (bx1_ - bx0_)
                keep = np.zeros(len(xs), bool)
                for a_, b_ in dash:
                    keep |= (ss_ >= a_) & (ss_ <= b_)
                band_h = G.llt(xs) - G.ulb(xs)
                keep &= band_h >= t.get('bite_min_h', 3.0)
                al = np.where(keep, t.get('bite_a', 0.42), 0) * smooth01(np.minimum(ss_, 1 - ss_) / 0.08)
                cov, k = stroke(np.stack([xs, ys], 1), np.full(len(xs), 0.75), al)
                over(canvas, cov, T_HAIR)
        if kind == 'upper' and 'u_hair' in t:
            hx0_, hx1_, hf, ha = t['u_hair']
            xs = np.arange(hx0_, hx1_ + 0.01, 0.04)
            ys = G.ulb(xs) + hf * (G.llt(xs) - G.ulb(xs))
            ss_ = (xs - hx0_) / (hx1_ - hx0_)
            keep = ((ss_ <= 0.42) | (ss_ >= 0.55)) & ((G.llt(xs) - G.ulb(xs)) >= 2.6)
            al = np.where(keep, ha, 0) * smooth01(np.minimum(ss_, 1 - ss_) / 0.12)
            cov, k = stroke(np.stack([xs, ys], 1), np.full(len(xs), 0.7), al)
            over(canvas, cov, T_HAIR)
        if kind == 'upper+interior':
            # interior gradient teeth_bot -> ll_top
            tb = G.tb(X)
            dpt = np.clip((Y - tb) / np.maximum(llt - tb, 1e-3), 0, 1)
            IDc = hx(t.get('int_d', '#5E2226'))
            col = IDc[None, None] + (INT_M - IDc)[None, None] * smooth01(dpt)[..., None]
            A = opening.astype(np.float32)[..., None]
            canvas[:] = canvas * (1 - A) + col * A
            txs = smooth01((X - tx0) / 2.5) * smooth01((tx1 - X) / 2.5)
            tm = opening & (Y < tb)
            colt = teeth_col(X, Y, tx0, tx1, ulb, t)
            A = (tm * txs).astype(np.float32)[..., None]
            canvas[:] = canvas * (1 - A) + colt * A
            # soft 1 px transition into the lower lip
            e = np.where(lower & (Y - llt < 1.0), 0.5, 0)
            over(canvas, e, AA)

    # canines: small pointed teeth
    for cn in g.get('canines', []):
        (ba, _), (bb, _), (tipx, ext) = cn
        ext = float(ext)
        xm = (ba + bb) / 2
        if kind == 'clenched':
            bf = g['teeth']['biteline_frac']
            yl = lambda xx: G.ulb(xx) + bf * (G.llt(xx) - G.ulb(xx))
        elif kind == 'upper':
            yl = lambda xx: G.llt(xx)
        else:
            yl = lambda xx: G.tb(xx)
        ytip = float(yl(tipx)) + ext
        # tooth body: triangle from base corners (on the line yl - 1) to tip
        ya, yb_ = float(yl(ba)) - 1.2, float(yl(bb)) - 1.2
        tri = np.array([[ba, ya], [bb, yb_], [tipx, ytip]], float)
        # coverage at SS
        inside = in_tri(tri, X, Y)
        colc = T_BODY if kind != 'upper+interior' else T_LIGHT
        if t.get('canine_style') == 'soft':
            colc = hx(t.get('canine_body', '#E8DCE0'))
            over(canvas, inside.astype(np.float32), colc)
            # soft definition along the two lower edges (no dark strokes)
            for p, q in ((tri[0], tri[2]), (tri[1], tri[2])):
                pts = polyline([p, q], n=60)
                cov, _ = stroke(pts, np.full(60, 0.6), np.linspace(0.1, t.get('canine_edge_a', 0.55), 60))
                over(canvas, cov * inside, hx(t.get('canine_top', '#D9C6C9')))
            continue
        over(canvas, inside.astype(np.float32), colc)
        # soft sides
        sa = t.get('canine_side_a', 0.5)
        for p, q in ((tri[0], tri[2]), (tri[1], tri[2])):
            pts = polyline([p, q], n=60)
            al = np.linspace(0.0, 1.0, 60) ** 0.7 * sa
            cov, _ = stroke(pts, np.full(60, 0.7), al)
            over(canvas, cov, AA if kind != 'clenched' else hx('#B9A3A8'))
        if kind == 'upper':
            for sgn in (-1, 1):
                pts = polyline([[tipx + sgn * 0.9, ytip - 0.8], [tipx + sgn * 1.6, ytip - 0.1]], n=30)
                cov, _ = stroke(pts, np.full(30, 0.8), np.full(30, t.get('canine_shadow_a', 0.5)))
                over(canvas, cov, hx(t.get('canine_shadow', '#5E2226')))

    # R2 canine hint hairlines
    for hl in g.get('canine_hairlines', []):
        (xa_, _), (xb_, dd) = hl
        ya_ = float(G.ulb(xa_)) + 0.4; yb2 = ya_ + float(dd)
        pts = polyline([[xa_, ya_], [xb_, yb2]], n=40)
        cov, _ = stroke(pts, np.full(40, 0.7), np.linspace(0.45, 0.1, 40) * t.get('hint_a', 1.0))
        over(canvas, cov, T_HAIR2)

    # ---- corner wedges (dark interior running into the line tips)
    for wd in g.get('wedges', []) + t.get('extra_wedges', []):
        wa, wb_ = wd[0], wd[1]; wal = wd[2] if len(wd) > 2 else 0.9
        wm = opening & (X >= wa - 0.5) & (X <= wb_ + 0.5)
        over(canvas, wm.astype(np.float32) * wal, hx(t.get('int_d', '#5E2226')))

    # ---- the lip line along ul_bot
    xs = np.arange(xR, xL + 0.001, 0.04)
    ys = G.ulb(xs)
    uu = G.u(xs)
    col, wid, al = line_profile(uu, key)
    # over open stretches the line thins (his core thinned across the teeth)
    for (wa, wb_, sc) in t.get('wscale', []):
        r_ = smooth01((xs - wa) / 1.5) * smooth01((wb_ - xs) / 1.5)
        wid = wid * (1 + (sc - 1) * r_)
    gap = G.llt(xs) - G.ulb(xs)
    thin = smooth01(gap / 2.0)
    wid = wid * (1 - t.get('thin_k', 0.12) * thin)
    # over teeth the centre mid-tone darkens so the teeth sit under a real line (refs 01, 05, 06)
    od = t.get('open_dark', 0.5) * thin * smooth01(np.minimum(uu, 1 - uu) / 0.08)
    darkc = MID + (CORE - MID) * 0.6
    col = col + (np.minimum(col, darkc[None]) - col) * od[:, None]
    pts = np.stack([xs, ys + t.get('line_dy', 0.15)], 1)
    cov, k = stroke(pts, wid, al)
    cimg = col[k]
    A = cov[..., None]
    canvas[:] = canvas * (1 - A) + cimg * A
    # 1 px soft AA halo of the line on the lip side (his #975455/#984E4C)
    cov2, k2 = stroke(pts, wid + 1.1, al * 0.35)
    A2 = (np.clip(cov2 - cov, 0, 1) * (~opening))[..., None]
    canvas[:] = canvas * (1 - A2) + AA * A2
    # top of the lower lip where it parts: soft transition (no core)
    if 'll_top' in g and kind != 'upper+interior':
        xs2 = np.arange(g['ll_top'][0][0] + 1.5, xL - 0.5, 0.04)
        ys2 = G.llt(xs2) + 0.35
        gp = G.llt(xs2) - G.ulb(xs2)
        al2 = np.clip(gp / 1.5, 0, 1) * t.get('lltop_a', 0.32)
        cov3, _ = stroke(np.stack([xs2, ys2], 1), np.full(len(xs2), 0.9), al2)
        over(canvas, cov3, AA)

    # ---- corner hooks: the line tip curls up and out a touch (refs 02, 03, 08)
    for side in ('L', 'R'):
        hk = t.get('hook_' + side)
        if not hk:
            continue
        cx, cy = G.CL if side == 'L' else G.CR
        sg = 1 if side == 'L' else -1
        dx_, dy_, a_ = hk
        pts = polyline([[cx - sg * 1.2, float(G.ulb(cx - sg * 1.2))], [cx, cy], [cx + sg * dx_ * 0.6, cy - dy_ * 0.45], [cx + sg * dx_, cy - dy_]], n=120)
        tt = np.linspace(0, 1, 120)
        cov, _ = stroke(pts, 0.85 - 0.6 * tt, a_ * (1 - 0.5 * tt))
        over(canvas, cov, TIP + (CORE - TIP) * t.get('hook_dark', 0.3))

    # ---- R3 pinch, darker pressed half
    if 'pinch' in g:
        pa, pb = g['pinch']
        xs4 = np.arange(pa, pb + 3, 0.04)
        w4 = 1.5 * smooth01((pb + 3 - xs4) / 3.0) * smooth01((xs4 - pa) / 0.8) + 0.01
        w4 = w4 * t.get('pinch_w', 1.0)
        cov4, _ = stroke(np.stack([xs4, G.ulb(xs4) + 0.15], 1), w4, np.full(len(xs4), t.get('pinch_a', 0.85)))
        over(canvas, cov4, CORE)

    # ---- creases
    for ck, ca in (('crease', t.get('crease_a', 0.55)), ('crease_R', t.get('creaseR_a', 0.35)), ('sneer_mark', t.get('sneer_a', 0.0))):
        if ck in g and ca > 0:
            pts = polyline(g[ck], n=80)
            tt = np.linspace(0, 1, 80)
            cov, _ = stroke(pts, 0.45 + 0.55 * np.sin(np.pi * tt), np.full(80, ca))
            over(canvas, cov, CREASE)

    small = down(canvas)
    cap = t.get('t_cap')
    if cap:
        om = down((opening).astype(np.float32)) > 0.01
        for cn in g.get('canines', []):
            pass
        om = ndi.binary_dilation(om, iterations=2)
        neutral = (np.abs(small[..., 0] - small[..., 2]) < 22) & (small.mean(-1) > 185)
        sel = om & neutral
        small[sel] = np.minimum(small[sel], cap)
    newimg = clean.copy()
    newimg[y0:y1, x0:x1] = small
    mouth1 = down(mouth.astype(np.float32)) > 0.01
    return G, newimg, mouth1


def place_bites(img, base, G, t):
    out = img.copy()
    bites = G.g['bites']
    moves = {}
    for s in ('R', 'L'):
        c0 = BITES0[s]; c1 = bites[s]
        d = (int(round(c1[0] - c0[0])), int(round(c1[1] - c0[1])))
        d = tuple(np.add(d, t.get('bite_nudge_' + s, (0, 0))))
        patch, al, xy0 = ML.cut_bite(base, c0, R=6, r=4.6)
        ML.paste_bite(out, patch, al, xy0, d)
        d = tuple(int(v) for v in d)
        moves[s] = dict(move=d, at=(round(float(c0[0] + d[0]), 1), round(float(c0[1] + d[1]), 1)))
    return out, moves


def composite(base, new, G, mouth1, jaw, oldhole, rng):
    Hh, Ww = base.shape[:2]
    m = np.zeros((Hh, Ww), bool)
    m[y0:y1, x0:x1] = ndi.binary_dilation(mouth1, iterations=6)
    m |= ndi.binary_dilation(oldhole, iterations=1)
    yy, xx = np.mgrid[0:Hh, 0:Ww]
    for b in list(BITES0.values()) + [tuple(v) for v in PLAN[G.key]['bites'].values()]:
        pass
    for s in ('R', 'L'):
        bx, by = G.g['bites'][s]
        m |= np.hypot(xx - bx, yy - by) <= 7.5
    for ck in ('crease', 'crease_R', 'sneer_mark'):
        for (cx, cy) in G.g.get(ck, []):
            m |= np.hypot(xx - cx, yy - cy) <= 3
    ok = np.ones_like(m)
    ok[:446, 822:854] = False; ok[:441, :] = False; ok[:, :796] = False; ok[:, 897:] = False
    ok[ndi.binary_dilation(jaw, iterations=4)] = False
    m &= ok
    mf = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.0)
    mf = np.where(ndi.binary_dilation(m, iterations=3) & ok, mf, 0)
    mf[~ok] = 0
    # inside the hard mask keep full weight so painted detail isn't faded
    mf = np.maximum(mf, ndi.binary_erosion(m, iterations=2).astype(np.float32))
    out = base.astype(np.float32) * (1 - mf[..., None]) + new * mf[..., None]
    out = np.clip(np.rint(out), 0, 255).astype(np.uint8)
    changed = np.any(out != base, axis=2)
    return out, mf, changed


def run(key, tag=None, variant=None, outdir=None):
    rng = np.random.default_rng(7)
    base = load_base()
    clean, oldhole, sd = clean_skin(base, rng)
    G, newimg, mouth1 = build(key, base, clean, rng, variant)
    t = dict(TUNE.get(key, {})); t.update(variant or {})
    newimg, moves = place_bites(newimg, base, G, t)
    jaw = jaw_mask(base)
    out, mf, changed = composite(base, newimg, G, mouth1, jaw, oldhole, rng)
    od = outdir or (OUT + '/options/' + key)
    Image.fromarray(out).save(safe(od + '/front.png'))
    info = dict(key=key, bite_moves=moves, changed_px=int(changed.sum()),
                changed_bbox=[int(v) for v in (np.where(changed)[1].min(), np.where(changed)[0].min(), np.where(changed)[1].max(), np.where(changed)[0].max())],
                jaw_changed=int((changed & jaw).sum()), skin_grain_sd=round(sd, 2))
    json.dump(info, open(safe(od + '/build_info.json'), 'w'), indent=1)
    return out, info


if __name__ == '__main__':
    for k in sys.argv[1:]:
        o, info = run(k)
        print(k, info)
