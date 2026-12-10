# Build of MOUTH_SPEC.md variants MA and MB on T7_E2 (== T5 == T8 inside the mouth box).
# Paint/warp at 8x, area-average to 1x; tint is a ratio over his own pixels (keeps his cel shading + grain).
# usage: python3 build_mouth.py OUTDIR
import sys, os, json, numpy as np
from PIL import Image
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__))
MD = os.path.dirname(HERE)                       # .../detail/mouth
DET = os.path.dirname(MD)                        # .../detail
sys.path.insert(0, os.path.join(MD, 'tools'))
import geom
OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
SS = 8
X0, Y0, X1, Y1 = 898, 408, 1004, 472             # work crop (box x902-999, y412-466)
base = np.array(Image.open(os.path.join(DET, 'v3', 'T7_E2.png')).convert('RGB')).astype(float)
H, W = Y1 - Y0, X1 - X0
crop = base[Y0:Y1, X0:X1].copy()
BOX = (np.array(Image.open(os.path.join(MD, 'measure', 'box.png'))) > 0)[Y0:Y1, X0:X1]
F1 = (np.array(Image.open(os.path.join(MD, 'measure', 'fangs_T5.png'))) > 0)[Y0:Y1, X0:X1]
NOSE = np.zeros((H, W), bool); NOSE[412 - Y0:429 - Y0, 930 - X0:943 - X0] = True
# box-edge fade: 0 on the box's outermost ring, 1 from 4 px in
dist = ndi.distance_transform_edt(BOX)
EDGE = np.clip((dist - 1.0) / 3.0, 0, 1)
bottom = {x: int(np.where(BOX[:, x - X0])[0].max()) + Y0 for x in range(902, 1000)}

def C(h): return np.array([int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)], float)
SKIN_LIT, SKIN_SH = C('#FAE0D3'), C('#D9A497')

def up8(a):
    return a.repeat(SS, 0).repeat(SS, 1)
def down8(a):
    if a.ndim == 2: return a.reshape(H, SS, W, SS).mean((1, 3))
    return a.reshape(H, SS, W, SS, a.shape[2]).mean((1, 3))
yy8, xx8 = np.mgrid[0:H * SS, 0:W * SS].astype(float)
X8 = X0 + (xx8 + 0.5) / SS - 0.5; Y8 = Y0 + (yy8 + 0.5) / SS - 0.5
xs8 = X8[0]

def smooth_step(t):
    t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)

# ---------------------------------------------------------------- MB warp (one vertical field)
def field(x):
    if x < geom.XL:      # hold the corner's shift to x 907, then fade out by 904 (skin only there)
        return geom.delta(geom.XL) * np.clip((x - 904.0) / 3.0, 0, 1)
    if x > geom.XR:
        return geom.delta(geom.XR) * np.clip((997.0 - x) / 3.0, 0, 1)
    return geom.delta(x)

def warp_src_rows(x, Y, d):
    """dest rows Y (array) in column x -> source rows. d<=0 moves content up by |d|.
    rigid band [T1,S1] shifts; above it [T2,T1] is compressed into [T2,T1-|d|];
    below it [S1,S2] is stretched from [S1-|d|,S2]. Monotonic, ends exactly at T2/S2 (identity outside)."""
    a = -d
    if a <= 1e-6: return Y.copy()
    xc = min(max(x, geom.XL), geom.XR)
    yc = geom.yA(xc)
    S2 = bottom.get(int(round(min(max(x, 902), 999))), 466) - 3.0
    S1 = min(yc + 20.0, S2 - 2.5)
    T2 = max(yc - 16.0, 415.0)
    if 926 <= x <= 946: T2 = max(T2, 429.0)      # nose cel-shadow edge lock rows 412-428
    T1 = max(yc - 7.0, T2 + a + 1.5)
    src = Y.copy()
    m = (Y >= T2) & (Y < T1 - a)                 # compressed zone (dest)
    src[m] = T2 + (Y[m] - T2) * (T1 - T2) / (T1 - a - T2)
    m = (Y >= T1 - a) & (Y < S1 - a)             # rigid
    src[m] = Y[m] + a
    m = (Y >= S1 - a) & (Y < S2)                 # stretched
    src[m] = S1 + (Y[m] - (S1 - a)) * (S2 - S1) / (S2 - (S1 - a))
    return src

def warp_crop(img_crop, mode='cubic'):
    """per-column vertical remap at 1x. cubic B-spline (sharp, keeps fang walls/fill crisp) clamped to the
    two source neighbours (no ringing); 'box' = 8x nearest + area average (used for masks)."""
    if mode == 'box':
        up = up8(img_crop); sy = np.empty_like(Y8)
        for j, x in enumerate(xs8): sy[:, j] = warp_src_rows(x, Y8[:, j], field(x))
        syi = (sy - Y0) * SS + (SS - 1) / 2.0
        return down8(ndi.map_coordinates(up, [syi, xx8], order=0, mode='nearest'))
    yy1, xx1 = np.mgrid[Y0:Y1, X0:X1].astype(float)
    sy = np.empty_like(yy1)
    for j in range(W):
        x = X0 + j; sy[:, j] = warp_src_rows(float(x), yy1[:, j], field(float(x)))
    r = sy - Y0; c = xx1 - X0
    r0 = np.clip(np.floor(r).astype(int), 0, H - 1); r1 = np.clip(r0 + 1, 0, H - 1); ci = c.astype(int)
    out = np.empty_like(img_crop)
    for k in range(3):
        ch = img_crop[..., k]
        v = ndi.map_coordinates(ch, [r, c], order=3, mode='nearest')
        a = ch[r0, ci]; b = ch[r1, ci]
        out[..., k] = np.clip(v, np.minimum(a, b), np.maximum(a, b))
    return out

# ---------------------------------------------------------------- strokes (distance to a centre curve, at 8x)
def stroke(pts, widths, cols, alphas):
    """pts Nx2 dense (x,y) samples; widths FWHM px; returns alpha (H,W) and colour (H,W,3) at 1x."""
    tree = cKDTree(pts)
    P = np.stack([X8.ravel(), Y8.ravel()], 1)
    dd, ii = tree.query(P, distance_upper_bound=4.0)
    ok = np.isfinite(dd)
    a = np.zeros(P.shape[0]); col = np.zeros((P.shape[0], 3))
    sg = widths[ii[ok]] / 2.355
    a[ok] = alphas[ii[ok]] * np.exp(-0.5 * (dd[ok] / sg) ** 2)
    col[ok] = cols[ii[ok]]
    a8 = a.reshape(H * SS, W * SS); c8 = col.reshape(H * SS, W * SS, 3)
    A = down8(a8)
    Cc = down8(c8 * a8[..., None]) / np.maximum(A[..., None], 1e-6)
    return A, Cc

def hermite(p0, p1, m0, m1, n=400):
    t = np.linspace(0, 1, n)[:, None]
    h00 = 2 * t**3 - 3 * t**2 + 1; h10 = t**3 - 2 * t**2 + t; h01 = -2 * t**3 + 3 * t**2; h11 = t**3 - t**2
    dx = p1[0] - p0[0]
    P0 = np.array(p0); P1 = np.array(p1); M0 = np.array([dx, m0 * dx]); M1 = np.array([dx, m1 * dx])
    return h00 * P0 + h10 * M0 + h01 * P1 + h11 * M1, t[:, 0]

# ---------------------------------------------------------------- tone layers (ratio tint over his own pixels)
def tone(img_crop, ypath, XLt, XRt, fanglock, mb):
    Lc = img_crop.mean(2)
    litf = np.clip((ndi.gaussian_filter(Lc, 0.8) - 185) / (222 - 185), 0, 1)
    ref0 = litf[..., None] * SKIN_LIT + (1 - litf[..., None]) * SKIN_SH
    R = up8(ref0).copy(); lit8 = up8(litf)[..., None]
    # fang proximity fade (never paint the fang units or their AA ring; ease to 0 over 2 px next to them)
    fdist = ndi.distance_transform_edt(~fanglock)
    ffade8 = up8(np.clip((fdist - 1.0) / 2.0, 0, 1))
    xx, yy = X8, Y8
    xcl = np.clip(xx, XLt, XRt)
    yc = np.interp(xcl[0], *ypath)[None, :] * np.ones_like(xx)
    t = np.where(xx <= 950, (950 - xx) / (950 - XLt), (xx - 950) / (XRt - 950)); t = np.clip(t, 0, 1)
    tc = t[0]
    bow = 0.55 * np.exp(-((xs8 - 944.5) / 2.2) ** 2) + 0.55 * np.exp(-((xs8 - 955.5) / 2.4) ** 2) - 0.45 * np.exp(-((xs8 - 950) / 1.6) ** 2)
    hu = 0.8 + 3.6 * np.cos(tc * np.pi / 2) ** 0.9 + bow
    hd = 11.2 * np.maximum(0, 1 - tc * tc) ** 0.8
    if mb:
        k = np.clip((xs8 - 965) / (XRt - 965), 0, 1); hu = hu * (1 - 0.25 * k); hd = hd * (1 - 0.20 * k)
    hu = hu[None, :]; hd = hd[None, :]
    corner = np.clip(np.minimum(xx - XLt, XRt - xx) / 4.0, 0, 1)
    corner = smooth_step(corner)
    def lay(alpha, cl, cs, nofang=True):
        nonlocal R
        a = np.clip(alpha, 0, 1)
        if nofang: a = a * ffade8
        a = a[..., None]
        col = lit8 * C(cl) + (1 - lit8) * C(cs)
        R = R * (1 - a) + col * a
    d_up = yc - yy; d_dn = yy - yc
    # 3.1 upper lip: from line top (centre-0.6) up to hu; top edge soft (sigma ~0.6), not an outline
    from scipy.special import erf
    top_edge = 0.5 * (1 + erf((hu - d_up) / (0.6 * np.sqrt(2))))
    low_edge = 0.5 * (1 + erf((d_up - 0.6) / (0.5 * np.sqrt(2))))
    uop = 0.40 + 0.38 * np.clip((1 - t) / 0.85, 0, 1)
    lay(uop * top_edge * low_edge * corner, '#EBB8AF', '#CA8B83')
    # 3.2 lower lip body: line bottom (centre+0.8) to 0.78hd, fading over 1.6 px
    lb = 0.5 * (1 + erf((d_dn - 0.8) / (0.5 * np.sqrt(2)))) * np.clip((0.78 * hd + 1.6 - d_dn) / 1.6, 0, 1)
    lay(0.72 * lb * corner, '#F5C7BD', '#D6988E')
    rl = np.exp(-0.5 * ((d_dn - 0.62 * hd) / (0.16 * hd + 0.6)) ** 2) * corner * np.clip(hd / 4, 0, 1)
    lay(0.40 * rl, '#EDBFB4', '#CF9188')
    # matte highlight (lit side), tilted -5 deg along the lip
    hxc = 957.0; hyc = np.interp(957.0, *ypath) + 3.6
    th = np.deg2rad(-5); u = (xx - hxc) * np.cos(th) + (yy - hyc) * np.sin(th); v = -(xx - hxc) * np.sin(th) + (yy - hyc) * np.cos(th)
    lay(0.60 * np.exp(-0.5 * ((u / 5.5) ** 2 + (v / 1.5) ** 2) * 1.6) * lit8[..., 0], '#FBDBD0', '#FBDBD0')
    # under-lip shadow, lit side x 951-985 (meets T5's cel under-lip shadow at 951-957)
    ub = np.exp(-0.5 * ((d_dn - (hd + 0.8)) / 1.2) ** 2) * smooth_step((xx - 951) / 4) * smooth_step((985 - xx) / 5)
    lay(0.42 * ub * lit8[..., 0], '#EDCABC', '#EDCABC')
    # bow rim light (lit only) x 941-962
    rim = np.exp(-0.5 * ((d_up - (hu + 0.9)) / 0.55) ** 2) * smooth_step((xx - 941) / 3.5) * smooth_step((962 - xx) / 3.5)
    lay(0.35 * rim * lit8[..., 0], '#FBE5D9', '#FBE5D9')
    # 3.4 philtrum groove: x 950 at U(950)-1 drifting to 949 at y 413
    U950 = np.interp(950.0, *ypath) - np.interp(950.0, xs8, hu[0])
    gx = 949.0 + (yy - 413) / max(U950 - 1 - 413, 1) * 1.0
    pg = np.exp(-0.5 * ((xx - gx) / 1.3) ** 2) * smooth_step((yy - 413) / 5) * np.clip((U950 - 1 - yy) / 2 + 0.5, 0, 1)
    lay(0.45 * pg, '#F6D8CC', '#F6D8CC')
    ridge = np.exp(-0.5 * ((xx - 954.5) / 0.7) ** 2) * smooth_step((yy - 418) / 2) * smooth_step((428 - yy) / 2)
    lay(0.30 * ridge * lit8[..., 0], '#FBE5D9', '#FBE5D9')
    # 3.3 corner pits (under the line ends; never on fang units)
    pits = [((XLt + 0.5, np.interp(XLt, *ypath)), '#B87C72')]
    if not mb: pits.append(((XRt - 0.5, np.interp(XRt, *ypath)), '#CC9A8F'))
    for (cx, cy), cc in pits:
        r = ((xx - cx) / 2.4) ** 2 + ((yy - cy) / 1.4) ** 2
        lay(0.5 * np.exp(-1.5 * r), cc, cc)
    Rd = down8(R)
    ratio = Rd / ref0
    # protect line cores: dark strokes keep (most of) their value
    skinL = ref0.mean(2)
    lineness = np.clip((skinL - Lc - 25) / 40, 0, 1)
    ratio = 1 + (ratio - 1) * (1 - 0.75 * lineness[..., None])
    out = img_crop * ratio
    out = limits(img_crop, out)
    out[fanglock] = img_crop[fanglock]
    return out, litf

def limits(before, after):
    """matte limits on tone changes: chroma <= 26 where raised, brightening never above L* 92.5
    (or above the pixel's own L*), no channel above 252 where raised."""
    from skimage.color import rgb2lab, lab2rgb
    lb = rgb2lab(np.clip(before, 0, 255) / 255.0); la = rgb2lab(np.clip(after, 0, 255) / 255.0)
    Cb = np.hypot(lb[..., 1], lb[..., 2]); Ca = np.hypot(la[..., 1], la[..., 2])
    capC = np.maximum(25.6, Cb); sc = np.where(Ca > capC, capC / np.maximum(Ca, 1e-6), 1.0)
    la[..., 1] *= sc; la[..., 2] *= sc
    capL = np.maximum(92.5, lb[..., 0]); la[..., 0] = np.where((la[..., 0] > lb[..., 0]) & (la[..., 0] > capL), capL, la[..., 0])
    out = lab2rgb(la) * 255.0
    changed = (sc < 1) | (la[..., 0] == capL)
    out = np.where(changed[..., None], out, after)
    out = np.where(out > before, np.maximum(before, np.minimum(out, 252.0)), out)
    return out

# ---------------------------------------------------------------- MA line touch (x 954-969, deepen in place)
def line_touch(img_crop, ypath, shift=None):
    out = img_crop.copy(); L = img_crop.mean(2)
    lc_dark = C('#6E5D55')
    info = {}
    for x in range(953, 971):
        j = x - X0
        yc = float(np.interp(x, *ypath))
        r0, r1 = int(np.floor(yc)) - 3, int(np.ceil(yc)) + 4
        col = L[r0 - Y0:r1 - Y0, j]
        sk = np.median(L[r0 - 6 - Y0:r0 - Y0, j])
        dk = np.clip(sk - col, 0, None)
        if dk.max() < 8: continue
        p = dk / dk.max()
        p = np.where(p > 0.12, p, 0)
        mn = col.min()
        tgt = 140 + 0.25 * (mn - 164)
        f = smooth_step((x - 953.5) / 3.5) * smooth_step((969.6 - x) / 1.5)
        if mn <= tgt: continue
        # beta at the darkest row so that min L hits tgt; others scale by the T5 profile
        Lk = lc_dark.mean()
        b = (mn - tgt) / (mn - Lk) * f
        for i, yr in enumerate(range(r0, r1)):
            beta = b * p[i]
            out[yr - Y0, j] = img_crop[yr - Y0, j] * (1 - beta) + lc_dark * beta
        info[x] = (int(mn), round(float(out[r0 - Y0:r1 - Y0, j].mean(1).min()), 1))
    return out, info

# ---------------------------------------------------------------- compose + write
def finish(new_crop, lock):
    w = EDGE.copy(); w[lock] = 0; w[~BOX] = 0
    res = crop + (new_crop - crop) * w[..., None]
    res = np.clip(np.round(res), 0, 255)
    full = base.copy(); full[Y0:Y1, X0:X1] = res
    return full.astype(np.uint8)

ypA = (np.arange(900, 1004, 0.25), np.array([geom.yA(min(max(x, geom.XL), geom.XR)) for x in np.arange(900, 1004, 0.25)]))

# ===== MA
ma1, touch = line_touch(crop, ypA)
ma2, litA = tone(ma1, ypA, geom.XL, geom.XR, F1, mb=False)
MA = finish(ma2, F1 | NOSE)

# ===== MB
mbw = warp_crop(crop)
FLw = np.zeros((H, W)); FLw[F1] = 1
FW = warp_crop(FLw, 'box') > 0.02            # moved fang units (incl. AA ring)
# moved line path: T5 path + field; flat tail to XT; flick to XE
def yB_line(x):
    if x <= geom.XL: return geom.yA(geom.XL) + field(geom.XL)
    if x >= geom.XR: return geom.yA(geom.XR) + field(geom.XR)
    return geom.yA(x) + field(x)
# flick: Hermite from root (989.0) tangent to the warped line, to the tip at (XE, yB(XE)) - no kink
root_x = 989.0; root_y = yB_line(root_x)
slope0 = (yB_line(989.0) - yB_line(985.0)) / 4.0
tip = (geom.XE, geom.yB(geom.XE))
pts, tt = hermite((root_x, root_y), tip, slope0, -1.3, 600)
s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]); s /= s[-1]
xr = pts[:, 0]
wid = np.interp(xr, [root_x, 991.5, tip[0]], [2.6, 2.4, 0.8])
cols = np.array([C('#5F4F47') * (1 - u) + C('#8A6E64') * u for u in np.clip((xr - 990.5) / (tip[0] - 990.5), 0, 1)])
alp = np.interp(xr, [root_x, 990.0, tip[0] - 0.5, tip[0]], [0.0, 0.95, 0.80, 0.35])
alp = np.where(xr < 990.0, np.interp(xr, [root_x, 989.8, 990.0], [0.55, 0.9, 0.95]), alp)
A_f, C_f = stroke(pts, wid, cols, alp)
# tail his right: level at y 438.0 from 913 to XT=910
tx = np.linspace(geom.XT, 913.0, 200); ty = np.full_like(tx, yB_line(geom.XL))
ty = ty + (438.0 - ty) * np.clip((913.0 - tx) / 3.0, 0, 1)
A_t, C_t = stroke(np.stack([tx, ty], 1), np.interp(tx, [geom.XT, 913.0], [0.7, 2.4]), np.tile(C('#754942'), (len(tx), 1)), np.interp(tx, [geom.XT, 913.0], [0.35, 0.9]))
mb1 = mbw.copy()
mb1 = mb1 * (1 - A_f[..., None]) + C_f * A_f[..., None]
mb1 = mb1 * (1 - A_t[..., None]) + C_t * A_t[..., None]
# smirk dimple: soft crescent past the curl, x >= 994.5
yy1, xx1 = np.mgrid[Y0:Y1, X0:X1].astype(float)
r = ((xx1 - 996.7) / 2.2) ** 2 + ((yy1 - 425.7) / 3.8) ** 2
da = 0.28 * np.exp(-1.6 * r) * smooth_step((xx1 - 994.0) / 1.5)
# crescent: hollow out the side toward the curl so it reads as cheek bunching, not a blob
r2 = ((xx1 - 995.3) / 1.6) ** 2 + ((yy1 - 424.6) / 2.6) ** 2
da = da * (1 - 0.55 * np.exp(-1.2 * r2))
dimple = C('#D8A89C')
Ld = mb1.mean(2)
ref = np.where(Ld[..., None] > 200, SKIN_LIT, SKIN_SH)
mb1 = mb1 * (1 + da[..., None] * (dimple / ref - 1))
# path for tone layers: yB with tail/flick
xp = np.arange(900, 1004, 0.25)
ypB_y = []
for x in xp:
    if x < geom.XL: ypB_y.append(438.0 if x <= geom.XL - 0.0 else yB_line(x))
    elif x <= geom.XR: ypB_y.append(yB_line(x))
    else: ypB_y.append(float(np.interp(x, pts[:, 0], pts[:, 1])) if x <= tip[0] else tip[1])
ypB = (xp, np.array(ypB_y))
mb2, _ = line_touch(mb1, ypB)
mb3, litB = tone(mb2, ypB, geom.XT, geom.XE, FW, mb=True)
MB = finish(mb3, NOSE)

for name, img in [('MA', MA), ('MB', MB)]:
    Image.fromarray(img).save(os.path.join(OUT, 'mouth_%s.png' % name))
np.save(os.path.join(OUT, '_fangs_moved.npy'), FW)
json.dump({'touch_MA': touch, 'flick_root': [root_x, root_y], 'flick_tip': tip, 'flick_slope0': slope0}, open(os.path.join(OUT, '_build_info.json'), 'w'), indent=1)
print('ok', touch)
