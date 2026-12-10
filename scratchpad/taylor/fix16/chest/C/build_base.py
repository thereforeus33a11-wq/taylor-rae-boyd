"""Artist C, stage 1: the paint-over base (guide for the generative pass, and the frame the
cleanup is built on). Front px, v14 frame. Writes work/base_{bare,clothed}.png and layers.

Bare:
 1. old ink inside the mask (lateral lower-contour line, medial hatch) is inpainted away;
 2. the pale (tee) zone is warped vertically: mound top 545 -> 535 (upper slope), the
    nipple band 566-592 is fixed (D = 0), the lower pale part is stretched per column so the
    old tan line lands on the new one (target strip lower edge, blended to v14 at the sides);
 3. below the new tan line: lower pole in core shadow inside the new mound, a 2 px reflected
    band above the ink, v14 rib skin outside, a cel cast shadow under the new fold;
 4. the new lower contour ink (target path and widths, v14 ink colour, 1 px AA).
Clothed: v14 shirt stretched down to the new hem top, the hem band re-rendered on the target
arch from each column's own v14 band profile, the 9-row strip, then the bare's skin below.
"""
import json, os, sys
import numpy as np
import cv2
from scipy import ndimage as ndi
from geomC import *

OUT = os.path.join(HERE, 'work')
os.makedirs(OUT, exist_ok=True)
b14 = v14('bare'); c14 = v14('clothed')
M = allowed()
old = json.load(open(os.path.join(OUT, 'old_lines.json')))
OX = np.array(old['xs'])
X0, Y0, X1, Y1 = 632, 498, 970, 686
INK = hexc('#120B09')
INKSCALE = float(os.environ.get('INKSCALE', '0.92'))
FINAL = os.environ.get('FINAL', '0') == '1'
TAG = 'final' if FINAL else 'base'
GENB = os.environ.get('GENB', 'bare__qwen-image-3-pro-edit__0')
GENC = os.environ.get('GENC', 'clothed__seedream-v5-5-edit__1')
FORMK = float(os.environ.get('FORMK', '0.7'))
GBOX = (520, 424, 1080, 797)


def oldf(key):
    a = np.array(old[key])
    return lambda x: np.interp(x, OX, a)


tan_old = oldf('tan'); top_old = oldf('hemtop'); bot_old = oldf('hembot')


def xl(x):
    x = np.asarray(x, float)
    return np.where(x <= AX, x, 2 * AX - x)


def sstep(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def wblend(x, a=666, b=700):
    return sstep((xl(x) - a) / (b - a))


def T_my(x):
    """new tan line: v14 for xl <= 666 (the clothed v14 strip is kept there), the target for
    xl >= 700, a cubic Hermite in between (the v14 detection jumps at x 686-688)."""
    x = np.asarray(x, float); u = xl(x)
    a, b = 666.0, 700.0
    ya, yb = float(tan_old(a)), float(tan_line(b))
    ma = float(tan_old(a + 2) - tan_old(a - 2)) / 4.0; mb = float(tan_line(b + 2) - tan_line(b - 2)) / 4.0
    t = np.clip((u - a) / (b - a), 0, 1)
    h00 = 2 * t ** 3 - 3 * t ** 2 + 1; h10 = t ** 3 - 2 * t ** 2 + t; h01 = -2 * t ** 3 + 3 * t ** 2; h11 = t ** 3 - t ** 2
    herm = h00 * ya + h10 * (b - a) * ma + h01 * yb + h11 * (b - a) * mb
    return np.where(u <= a, tan_old(u), np.where(u >= b, tan_line(u), herm))


yy, xx = np.mgrid[0:H, 0:W]

# ---------------------------------------------------------------- geometry layers
mound = {s: poly_mask(mound_poly(s)) for s in ('left', 'right')}
MOUND = mound['left'] | mound['right']
ink_cov = np.zeros((H, W))
for s in ('left', 'right'):
    pts, w = side_paths(s)
    w = [v * INKSCALE for v in w]
    cov = stroke_cov(pts, w, (X0, Y0, X1, Y1), ss=8)
    ink_cov[Y0:Y1, X0:X1] = np.maximum(ink_cov[Y0:Y1, X0:X1], cov)

Tcol = T_my(np.arange(W).astype(float))
Tgrid = Tcol[None, :].repeat(H, 0)
below_T = yy >= Tgrid  # pixel row index >= T -> tan side

# ---------------------------------------------------------------- 1. old ink removal (bare)
lb = b14 @ [.299, .587, .114]
nip = np.zeros((H, W), bool)
for cx in (709, 891):
    nip |= (xx - cx) ** 2 + (yy - 579) ** 2 <= 13 ** 2
oldink = (lb < 115) & M & ~nip
# their anti-aliased rims (1 px), but never the v14 tan shade itself (#BD7D64, luma ~140)
oldink = (ndi.binary_dilation(oldink, iterations=2) & (lb < 186) & M) | oldink
# never touch the torso contour ink: protect pixels within 3 px of dark ink outside the mask
outink = (lb < 115) & ~M
outink[:Y0] = False; outink[Y1:] = False
protect = ndi.binary_dilation(outink, iterations=3)
oldink &= ~protect
if os.environ.get('OLDHATCH', '1') == '1':
    # the old medial hatch and lens lines inside the old tan reveal (all inside the new mound)
    oldink |= (lb < 165) & M & ~nip & (yy > 600) & MOUND
# inpaint with EVERY dark pixel of the box masked (so the torso contour ink outside the
# mask cannot bleed into the fill), then take the fill only for the old-ink pixels in M
alldark = np.zeros((H, W), bool)
alldark[Y0:Y1, X0:X1] = lb[Y0:Y1, X0:X1] < 165
alldark = (ndi.binary_dilation(alldark, iterations=1) | oldink) & ~nip
oldink &= ~protect
fill = cv2.inpaint(b14.astype(np.uint8), alldark.astype(np.uint8), 5, cv2.INPAINT_TELEA).astype(np.float64)
src = b14.copy()
src[oldink] = fill[oldink]

# ---------------------------------------------------------------- 2. pale-zone warp
edt = ndi.distance_transform_edt(M)
fade = sstep(edt / 8.0)


def amp(x):
    # 1 over each mound's core columns, cosine taper to 0 at x 645 / 800 (and mirror)
    d = np.abs(xl(x) - 720.0)
    return np.where(d <= 46, 1.0, np.where(d >= 80, 0.0, 0.5 + 0.5 * np.cos(np.pi * (d - 46) / 34)))


A = amp(xx.astype(float))
mtop = np.where(M.any(0), M.argmax(0), 9999).astype(float)[None, :].repeat(H, 0)
y = yy.astype(float)
# upper: D rises from 0 at the mask top (+4) to 10 at 537, falls to 0 at 566
y0 = np.minimum(mtop + 4, 530.0)
up_rise = sstep((y - y0) / np.maximum(537.0 - y0, 1.0))
up_fall = 1.0 - sstep((y - 537.0) / (566.0 - 537.0))
Dup = 10.0 * np.where(y < 537, up_rise, up_fall)
Dup[y >= 566] = 0.0
# lower: per column, map new [592, T] onto old [592, tan_old] (only where T > 592)
Tn = Tgrid
To = tan_old(xx.astype(float))
ratio = (To - 592.0) / np.maximum(Tn - 592.0, 1.0)
ratio = np.minimum(ratio, 1.0)                     # only stretch; a higher new line just cuts
srcy_lo = np.minimum(592.0 + (y - 592.0) * ratio, To - 1.5)   # never sample the old line's AA row
Dlo = np.where((y > 592) & (y < Tn + 2), srcy_lo - y, 0.0)
Dlo = ndi.gaussian_filter1d(Dlo, 2.5, axis=1)
D = (Dup * A + Dlo) * fade
D[(y >= 566) & (y <= 592)] = 0.0
srcy = y + D
warped = np.stack([ndi.map_coordinates(src[..., k], [srcy, xx.astype(float)], order=1, mode='nearest')
                   for k in range(3)], -1)
# where D == 0 keep exact pixels
z = np.abs(D) < 1e-6
warped[z] = src[z]

# ---------------------------------------------------------------- 3. tan zone
bare = warped.copy()
# pale side of the new tan line: AA row of the tan line (1 px) handled with coverage
fracT = np.clip(Tgrid - y, 0, 1)  # 1 = fully pale row, 0 = fully tan
SH = hexc('#C47A5F')      # lower-pole core shadow (side #C2775C-#C6785E; target #C67A60)
RF = hexc('#CF886C')      # reflected band above the ink
CAST = hexc('#BD7960')    # cast shadow band under the fold (v14 #BD7961 / #C07B63)
# distance from the ink centre line (signed: inside mound positive) for the reflected band
inside = MOUND
dist_in = ndi.distance_transform_edt(inside)
tanzone = src.copy()  # v14 rib skin with old ink removed
ylow_map = np.full(W, -1.0)
for s_ in ('left', 'right'):
    pp = np.array(side_paths(s_)[0]); q = pp[pp[:, 1] > 600]; q = q[np.argsort(q[:, 0])]
    xs_ = np.arange(int(np.ceil(q[:, 0].min())), int(np.floor(q[:, 0].max())) + 1)
    ylow_map[xs_] = np.interp(xs_, q[:, 0], q[:, 1])
above_ink = (yy.astype(float) <= ylow_map[None, :] + 1.5) & (ylow_map[None, :] > 0)
pole = inside & above_ink & (y >= Tgrid - 1)
tanzone[pole] = SH
if not FINAL:
    refl = pole & (dist_in <= 4.2) & (y > 600)
    tanzone[refl] = RF
else:
    # two-tone cel lower pole, structure from the generated clothed crop: a half-lit lens
    # under the tan line and a core-shadow crescent hugging the ink. Lens = lower half of an
    # ellipse whose depth is LENSF of the zone depth at the centre column. 4x4 AA coverage.
    LENS = hexc(os.environ.get('LENSC', '#D48C72'))
    LENSF = float(os.environ.get('LENSF', '0.50'))
    lens = np.zeros((H, W))
    for cxm in (722.0, 2 * AX - 722.0):
        Tc = float(T_my(cxm)); Ic = float(np.interp(cxm, np.arange(W), np.where(ylow_map > 0, ylow_map, np.nan)))
        a_ = 47.0; b_ = (Ic - Tc) * LENSF
        sub = np.zeros((Y1 - Y0, X1 - X0))
        for oy in range(4):
            for ox in range(4):
                Xs = xx[Y0:Y1, X0:X1] + (ox + 0.5) / 4; Ys = yy[Y0:Y1, X0:X1] + (oy + 0.5) / 4
                sub += (((Xs - cxm) / a_) ** 2 + ((Ys - Tc + 1.0) / b_) ** 2 <= 1.0)
        lens[Y0:Y1, X0:X1] = np.maximum(lens[Y0:Y1, X0:X1], sub / 16.0)
    lens *= pole
    tanzone = tanzone * (1 - lens[..., None]) + LENS * lens[..., None]
    # thin reflected-light band just above the lower ink (target: 2-3 px)
    RF2 = hexc(os.environ.get('RFC', '#D08A70'))
    refl = pole & (dist_in <= float(os.environ.get('RFW', '3.6'))) & (y > 600)
    tanzone[refl] = RF2
# cast shadow under the fold: thickness profile along x, only below the tan line, outside mound
cast = np.zeros((H, W))
for s in ('left', 'right'):
    pts, w = side_paths(s)
    p = np.array(pts)
    xs_ = np.arange(X0, X1)
    sel = p[:, 1] > 600
    q = p[sel]
    order = np.argsort(q[:, 0]); q = q[order]
    ylow = np.interp(xs_, q[:, 0], q[:, 1], left=np.nan, right=np.nan)
    xa, xb = q[:, 0].min(), q[:, 0].max()
    t = (xs_ - xa) / (xb - xa)
    thick = 7.5 * np.sin(np.clip(t, 0, 1) * np.pi) ** 0.5
    thick = thick * sstep((ylow + 1.0 - Tcol[xs_]) / 8.0)
    for i, xv in enumerate(xs_):
        if np.isnan(ylow[i]) or thick[i] < 0.3:
            continue
        a, bnd = ylow[i] + 1.0, ylow[i] + 1.0 + thick[i]
        rows = np.arange(int(a) - 1, int(bnd) + 2)
        covr = np.clip(np.minimum(rows + 1, bnd) - np.maximum(rows, a), 0, 1)
        cast[rows, xv] = np.maximum(cast[rows, xv], covr)
cast *= (~inside)
if FINAL:
    # cast band: a lighter first row against the ink, then the band (v14 darkens slightly away
    # from the line too: #C27E66 -> #BC755C)
    CAST1 = hexc('#C4806A'); CAST2 = hexc('#BB765D')
    dlow = yy.astype(float) - ylow_map[None, :]
    c1 = cast * (dlow < 3.2)
    c2 = cast * (dlow >= 3.2)
    tanzone = tanzone * (1 - cast[..., None]) + CAST1 * c1[..., None] + CAST2 * c2[..., None]
else:
    tanzone = tanzone * (1 - cast[..., None]) + CAST * cast[..., None]
# rim shade in the pale zone along the lower contour (form of the round lower pole)
inkline = ink_cov > 0.5
d_ink = ndi.distance_transform_edt(~inkline)
RIMK = float(os.environ.get('RIMK', '0.97'))
rim = inside & (d_ink <= 8.0) & (y < Tgrid)
xl_ = xl(xx.astype(float))
rimw = sstep((8.0 - d_ink) / 2.0) * rim * sstep((y - 580.0) / 18.0) * sstep((772.0 - xl_) / 14.0)
bare = bare * (1 - rimw[..., None] * (1 - RIMK))
if FINAL and FORMK > 0:
    gb = load(os.path.join(HERE, 'gen', 'reg', GENB + '.png'))
    gd = load(os.path.join(HERE, 'work', 'base_bare.png'))[GBOX[1]:GBOX[3], GBOX[0]:GBOX[2]]
    Lg = gb @ [.299, .587, .114]; Ld = gd @ [.299, .587, .114]
    R = np.ones((H, W)); R[GBOX[1]:GBOX[3], GBOX[0]:GBOX[2]] = Lg / np.maximum(Ld, 1)
    # trust only the pale mound interior away from the ink, the areola and the tan line
    inkband = ndi.binary_dilation(ink_cov > 0.05, iterations=6)
    trust = inside & ~inkband & ~ndi.binary_dilation(nip, iterations=4) & (y < Tgrid - 5)
    wgt = ndi.gaussian_filter(trust.astype(float), 4.0)
    Rs = ndi.gaussian_filter(np.where(trust, R, 0.0), 4.0) / np.maximum(wgt, 1e-3)
    Rs = np.where(wgt > 0.02, Rs, 1.0)
    Rs = np.clip(Rs, 0.95, 1.035)
    # apply only inside the mound (feathered 5 px), never on the areola, fading near the mask edge
    zone = ndi.gaussian_filter((inside & (y < Tgrid)).astype(float), 2.0) * fade
    nipw = np.zeros((H, W), bool)
    for cx in (709, 891):
        nipw |= (xx - cx) ** 2 + (yy - 579) ** 2 <= 22 ** 2
    zone = zone * (1 - ndi.gaussian_filter(nipw.astype(float), 3.0))
    zone = zone * sstep((y - 586.0) / 12.0)        # the lower pole only (roundness)
    Rf = 1.0 + (Rs - 1.0) * zone * FORMK
    bare = bare * Rf[..., None]
bare = bare * fracT[..., None] + tanzone * (1 - fracT[..., None])
# above-T pale region outside the mound keeps the warped pale; inside the mound below the ink
# line (tiny slivers) is handled by the ink.
bare_noink = bare.copy()
bare = bare * (1 - ink_cov[..., None]) + INK * ink_cov[..., None]
if FINAL:
    # areolae and nipples stay pixel-identical to v14 (DECISIONS E, RULES_V15 5.1)
    are = np.zeros((H, W), bool)
    for cx in (709, 891):
        are |= (xx - cx) ** 2 + (yy - 579) ** 2 <= 14 ** 2
    bare[are] = b14[are]
out_b = b14.copy(); out_b[M] = bare[M]
save(out_b, os.path.join(OUT, TAG + '_bare.png'))
np.save(os.path.join(OUT, 'tanzone.npy'), tanzone[Y0:Y1, X0:X1])

# ---------------------------------------------------------------- clothed
lc = c14 @ [.299, .587, .114]
clo = c14.copy()
# shirt stretch: rows [ys0, top_new-3) <- [ys0, top_old-3)
ys0 = 590.0
JA, JB = float(os.environ.get('JA', '676')), float(os.environ.get('JB', '706'))
_ax = np.arange(W).astype(float)
def herm_join(fold_, fnew, a, b):
    """v14 curve for xl <= a, target for xl >= b, cubic Hermite (values and slopes) between."""
    u = xl(_ax)
    ya, yb = float(fold_(a)), float(fnew(b))
    ma = float(fold_(a + 2) - fold_(a - 2)) / 4.0; mb = float(fnew(b + 2) - fnew(b - 2)) / 4.0
    t = np.clip((u - a) / (b - a), 0, 1)
    h = (2 * t ** 3 - 3 * t ** 2 + 1) * ya + (t ** 3 - 2 * t ** 2 + t) * (b - a) * ma + (-2 * t ** 3 + 3 * t ** 2) * yb + (t ** 3 - t ** 2) * (b - a) * mb
    return np.where(u <= a, fold_(u), np.where(u >= b, fnew(u), h))


TOPN = herm_join(top_old, hem_top, JA, JB)
BOTN = herm_join(bot_old, lambda x: hem_bot(x) + 1.0, JA, JB)
shirt = c14.copy()
for xv in range(X0, X1):
    tn, to = TOPN[xv] - 3.0, top_old(xv) - 4.0
    rows = np.arange(int(ys0), int(np.ceil(TOPN[xv])) + 3)
    sy = ys0 + (rows - ys0) * (to - ys0) / max(tn - ys0, 1.0)
    sy = np.minimum(sy, to)
    for k in range(3):
        shirt[rows, xv, k] = np.interp(sy, np.arange(H), c14[:, xv, k])
# band, rendered per column from the column's own v14 interior profile, 8x supersampled in y and x
SS = 8
band = np.zeros((H, W, 3)); band_a = np.zeros((H, W))
TOPINK = hexc('#3A0705'); BOTINK = hexc('#1E0402'); HI = hexc('#FCF9F9')
STRIPC = None
for xv in range(X0, X1):
    if xl(xv) < JA - 1:
        continue
    to = int(round(top_old(xv))); bo = int(round(bot_old(xv)))
    # v14 interior rows (AA rows excluded), median over +-3 columns, ink samples dropped
    prof = []
    for dx in range(-3, 4):
        xx_ = xv + dx
        t_ = int(round(top_old(xx_))); b_ = int(round(bot_old(xx_)))
        seg = c14[t_ + 2: b_ - 2, xx_]
        if len(seg) >= 6:
            u_ = np.linspace(0, 1, len(seg)); uu = np.linspace(0, 1, 9)
            prof.append(np.stack([np.interp(uu, u_, seg[:, k]) for k in range(3)], -1))
    if not prof:
        continue
    inner = np.median(np.array(prof), 0)
    il = inner @ [.299, .587, .114]
    inner = inner[il > 75] if (il > 75).sum() >= 5 else inner
    strip_rows = c14[bo + 2: bo + 8, xv]
    stripc = np.median(strip_rows, 0)
    strip_first = c14[bo + 1, xv]
    acc = np.zeros((H, 3)); cnt = 0
    e0a = min(TOPN[xv], TOPN[xv + 1]) - 0.3
    tla = max(T_my(xv), T_my(xv + 1.0))
    ys = np.arange(int(e0a) - 4, int(tla) + 3)
    for sx in range(SS):
        xf = xv + (sx + 0.5) / SS
        e0 = float(np.interp(xf, np.arange(W), TOPN)) - 0.3
        e1 = float(np.interp(xf, np.arange(W), BOTN)) - 0.3
        tl = float(T_my(xf))
        col = np.zeros((len(ys), 3))
        for j, yv in enumerate(ys):
            cs = np.zeros(3)
            for sy in range(SS):
                yf = yv + (sy + 0.5) / SS
                if yf < e0 - 1.4:
                    cc = shirt[yv, xv]
                elif yf < e0:
                    cc = HI
                elif yf < e0 + 1.7:
                    cc = TOPINK
                elif yf < e1 - 2.6:
                    u = (yf - (e0 + 1.7)) / max(e1 - 2.6 - e0 - 1.7, 1e-3)
                    k = u * (len(inner) - 1)
                    i0 = int(np.clip(np.floor(k), 0, len(inner) - 2)); f = k - i0
                    cc = inner[i0] * (1 - f) + inner[i0 + 1] * f
                elif yf < e1:
                    cc = BOTINK
                elif yf < e1 + 1.0:
                    cc = strip_first
                elif yf < tl:
                    cc = stripc
                else:
                    cc = bare_noink[yv, xv]
                cs += cc
            col[j] = cs / SS
        acc[ys] += col
        cnt += 1
    rows = np.nonzero(acc.any(1))[0]
    band[rows, xv] = acc[rows] / cnt
    band_a[rows, xv] = 1.0
# assemble clothed: shirt above, band layer, then bare skin below T (+ ink where visible)
clo = shirt.copy()
sel = band_a > 0
clo[sel] = band[sel]
below = (yy >= Tgrid + 1) & (xl(xx.astype(float)) >= JA - 1)
clo[below] = bare_noink[below]
# lateral joint 666 <= xl < JA: v14 band kept; under it a clean strip (the column's own v14
# strip colour, AA against the v14 band bottom and against the new tan line), then the bare skin
# the v14 strip there, with the old thin contour line inpainted out (all dark pixels of the box
# masked for the inpaint so neither the band ink nor the contour can bleed in)
jz = np.zeros((H, W), bool)
for xv in range(X0, X1):
    if 660 <= xl(xv) < JA + 2:
        jz[int(bot_old(xv)) + 2:int(T_my(xv)) + 4, xv] = True
cold = (lc < 120) & jz
cold = (ndi.binary_dilation(cold, iterations=2) & (lc < 192) & jz) | cold
cdark = np.zeros((H, W), bool); cdark[Y0:Y1, X0:X1] = lc[Y0:Y1, X0:X1] < 150
cfill = cv2.inpaint(c14.astype(np.uint8), (ndi.binary_dilation(cdark, iterations=1) | cold).astype(np.uint8), 4, cv2.INPAINT_TELEA).astype(np.float64)
c14s = c14.copy(); c14s[cold] = cfill[cold]
for xv in list(range(X0, X1)):
    if not (666 <= xl(xv) < JA - 1):
        continue
    bo = bot_old(xv)
    srows = c14[int(bo) + 2:int(bo) + 7, xv]
    srows = srows[(srows @ [.299, .587, .114]) > 150]
    if len(srows) == 0:
        continue
    sc = np.median(srows, 0)
    tl = float(T_my(xv))
    for yv in range(int(bo) + 1, int(tl) + 3):
        f_strip = np.clip(min(yv + 1, tl) - max(yv, bo + 1.0), 0, 1)   # strip coverage
        f_below = np.clip(yv + 1 - max(yv, tl), 0, 1)                   # tan coverage
        f_band = 1.0 - f_strip - f_below
        sp = c14s[yv, xv] if yv >= int(bo) + 2 else sc                  # v14's own strip pixel
        clo[yv, xv] = c14[yv, xv] * f_band + sp * f_strip + bare_noink[yv, xv] * f_below
if FINAL and os.environ.get('FOLDS', '1') == '1':
    g4 = np.load(os.path.join(HERE, 'gen', 'reg', GENC + '_4x.npy')).astype(np.float64)
    fx0, fy0, fx1, fy1 = 740, 566, 800, 614     # left half; mirrored for symmetry
    sub = g4[(fy0 - GBOX[1]) * 4:(fy1 - GBOX[1]) * 4, (fx0 - GBOX[0]) * 4:(fx1 - GBOX[0]) * 4]
    Ls = sub @ [.299, .587, .114]; bl = sub[..., 2] - sub[..., 0]
    fm = ((Ls < 228) & (bl > 4)).astype(np.float64)
    fm = ndi.binary_opening(fm > 0, iterations=2)
    fm = ndi.binary_closing(fm, iterations=2).astype(np.float64)
    fm = (ndi.gaussian_filter(fm, 1.2) > 0.5).astype(np.float64)       # clean, tapered blades
    cov = fm.reshape(fy1 - fy0, 4, fx1 - fx0, 4).mean((1, 3))          # area AA to 1x
    fold = np.zeros((H, W))
    fold[fy0:fy1, fx0:fx1] = cov
    fold[fy0:fy1, int(2 * AX) - fx1 + 1:int(2 * AX) - fx0 + 1] = np.maximum(fold[fy0:fy1, int(2 * AX) - fx1 + 1:int(2 * AX) - fx0 + 1], cov[:, ::-1])
    # only on the shirt (above the band highlight), with a 3 px clearance from the logo
    logo = (c14[..., 0] - c14[..., 1] > 60) & (yy < 590) & (xx > 830)
    fold *= (yy.astype(float) < TOPN[None, :] - 1.5) & ~ndi.binary_dilation(logo, iterations=4)
    FOLDC = hexc(os.environ.get('FOLDC', '#D0CEDA'))
    clo = clo * (1 - fold[..., None]) + FOLDC * fold[..., None]
    np.save(os.path.join(OUT, 'fold.npy'), fold[fy0:fy1, 700:900])
# ink: visible below the hem bottom
vis = np.clip(yy.astype(float) - (BOTN[None, :] + 0.2), 0, 1)
ci = ink_cov * vis
clo = clo * (1 - ci[..., None]) + INK * ci[..., None]
# crossfade into v14 over the lateral joint (x 672-684 and mirror)
wj = sstep((xl(xx.astype(float)) - JA) / 4.0)
skin = (yy.astype(float) > BOTN[None, :] + 0.5) & (xl(xx.astype(float)) >= 666)
wj = np.where(skin, 1.0, wj)[..., None]
clo = c14 * (1 - wj) + clo * wj
out_c = c14.copy(); out_c[M] = clo[M]
save(out_c, os.path.join(OUT, TAG + '_clothed.png'))
np.save(os.path.join(OUT, 'T_my.npy'), Tcol)
np.save(os.path.join(OUT, 'TOPN.npy'), TOPN); np.save(os.path.join(OUT, 'BOTN.npy'), BOTN)
print('done')
