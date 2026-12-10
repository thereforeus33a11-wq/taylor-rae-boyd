#!/usr/bin/env python3
"""level_A.py - Method A, rigid head roll for the front display view.

Usage:
  python3 level_A.py --in IN.png --out OUT.png [--angle 5.58] [--pivot 846 500]
                     [--rot auto|lanczos|x4] [--debug DIR]

Input is the 1664x2496 front view (fly_closed front or a later edit of it with
the same head geometry, e.g. after the piercing or mouth jobs). Pixel work only.

Steps:
  1. Background: quadratic plane per channel + a local correction (normalised
     Gaussian average of the backdrop residual), background mask = residual < 9,
     components >= 150 px.
  2. Long strand: traced row by row (outline to outline) from y 430 to its
     curl; tight alpha (outline + 1 px halo at 0.6).
  3. Strand-free copy: the strand footprint from orig row 444 down to the curl
     is refilled (mirror of the left side above y 540, left/right
     interpolation + borrowed skin texture below).
  4. Neck: jaw cut y_j(x) and choker top y_c(x) per column; neck polygon
     x 802..895 between them stays fixed. Choker/body cut per column.
  5. Head layer = the non-background component holding the face (hair, face,
     ears, ear pieces, nape tips, the strand down to orig row 444), soft
     alpha ramp 3 px into the background only.
  6. Rotation about the pivot, clockwise on screen by --angle; one-step
     Lanczos-4 at 1x and a 4x route (Lanczos up, cubic rotate, area down) are
     both run, and the one whose eye/brow/liner edge strength is closer to the
     input is kept.
  7. Base = strand-free copy with the old head (and its faint 3 px edge ring)
     replaced by backdrop (smooth estimate + texture borrowed 350 px further out).
  8. Neck strip remapped per column from [y_j, y_c] to [y_j', y_c] (y_j' = the
     rotated jaw), so the cast shadow keeps its profile.
  9. Composite base <- rotated head (masked off neck, choker, body) <- strand.
     The strand is drawn through one smooth warp: identical to the head
     rotation down to final row 460, blending over 22 rows into a per-row
     shift that hangs it plumb, plumb down to the shoulder line (y 548), then
     the shift tapers to 0 by y 580 so the curled tip on the shoulder stays.
 10. Pupil catchlight and nose glint re-stamped at their moved spots.
 11. Every pixel outside the touched masks is copied from the input.
"""
import argparse, json, os, math
import numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi

ap = argparse.ArgumentParser()
ap.add_argument('--in', dest='inp', required=True)
ap.add_argument('--out', required=True)
ap.add_argument('--angle', type=float, default=5.58, help='deg, clockwise on screen')
ap.add_argument('--pivot', type=float, nargs=2, default=[846.0, 500.0])
ap.add_argument('--rot', default='auto', choices=['auto', 'lanczos', 'x4'])
ap.add_argument('--debug', default=None)
ap.add_argument('--plumb-x', type=float, default=None, help='force the plumb x of the free strand')
args = ap.parse_args()

src8 = np.asarray(Image.open(args.inp).convert('RGB'))
img = src8.astype(np.float32)
H, W, _ = img.shape
LUM = np.array([0.299, 0.587, 0.114], np.float32)
L = img @ LUM
dbg = args.debug
if dbg: os.makedirs(dbg, exist_ok=True)
info = {'input': os.path.abspath(args.inp)}
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
def smoothstep(t):
    t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)

# ------------------------------------------------------------ 1. background
ZY1 = 700
def design(x, y):
    u = (x - 850) / 500.0; v = (y - 350) / 350.0
    return np.stack([np.ones_like(u), u, v, u * u, u * v, v * v], -1)
zx, zy = xx[:ZY1], yy[:ZY1]; Z = img[:ZY1]
cand = np.linalg.norm(Z - np.array([178, 175, 175], np.float32), axis=2) < 14
cand[:, :250] = False; cand[:, 1450:] = False
for _ in range(3):
    A = design(zx[cand], zy[cand])
    coef = [np.linalg.lstsq(A, Z[..., c][cand], rcond=None)[0] for c in range(3)]
    plane = np.stack([design(zx, zy) @ coef[c] for c in range(3)], -1)
    cand = np.linalg.norm(Z - plane, axis=2) < 7
for _ in range(2):
    r = (Z - plane) * cand[..., None]
    cf = cand.astype(np.float32)
    w20 = cv2.GaussianBlur(cf, (0, 0), 20); w60 = cv2.GaussianBlur(cf, (0, 0), 60)
    c20 = cv2.GaussianBlur(r, (0, 0), 20) / np.maximum(w20, 1e-6)[..., None]
    c60 = cv2.GaussianBlur(r, (0, 0), 60) / np.maximum(w60, 1e-6)[..., None]
    k20 = np.clip(w20 / 0.1, 0, 1)[..., None]; k60 = np.clip(w60 / 0.05, 0, 1)[..., None]
    smooth = plane + k20 * c20 + (1 - k20) * k60 * c60
    cand = np.linalg.norm(Z - smooth, axis=2) < 6
SM = np.zeros_like(img); SM[:ZY1] = smooth
res = np.full((H, W), 99.0, np.float32); res[:ZY1] = np.linalg.norm(Z - smooth, axis=2)
bgc = res < 9
lab, n = ndi.label(bgc)
sizes = ndi.sum(bgc, lab, range(1, n + 1))
keep = np.zeros(n + 1, bool); keep[1:] = sizes >= 150
bgmask = keep[lab]
info['backdrop_noise_sd_rgb'] = [round(float(v), 2) for v in np.std((Z - smooth)[cand], axis=0)]

def bg_fill(mask):
    """smooth backdrop + residual texture borrowed from backdrop 350 px further out"""
    out = SM.copy()
    ys, xs = np.nonzero(mask)
    off = np.where(xs < 846, -350, 350)
    sx = np.clip(xs + off, 0, W - 1)
    ok = bgmask[ys, sx]
    tex = img[ys, sx] - SM[ys, sx]
    tex[~ok] = 0
    out[ys, xs] = SM[ys, xs] + tex
    return out

# ------------------------------------------------------------ 2. strand trace
R_, G_, B_ = img[..., 0], img[..., 1], img[..., 2]
core = ((L > 200) & (R_ - B_ < 30)) | ((R_ > 100) & (R_ > 1.6 * G_) & (G_ < 90))
c = 948.0
T_rows, T_l, T_r = [], [], []
for y in range(428, 590):
    lo = int(round(c)) - 12; hi = int(round(c)) + 13
    idx = np.nonzero(core[y, lo:hi])[0] + lo
    if len(idx) == 0: continue
    runs = []; s = p = idx[0]
    for i in idx[1:]:
        if i - p > 3: runs.append((s, p)); s = i
        p = i
    runs.append((s, p))
    a, b = min(runs, key=lambda q: abs((q[0] + q[1]) / 2 - c) - 0.3 * (q[1] - q[0]))
    lpos = a - 4 + int(np.argmin(L[y, a - 4:a]))          # darkest outline pixel, left
    rpos = b + 1 + int(np.argmin(L[y, b + 1:b + 5]))      # and right
    cc = (lpos + rpos) / 2.0
    if abs(cc - c) < 6 and rpos - lpos >= 6:
        T_rows.append(y); T_l.append(lpos); T_r.append(rpos); c = 0.6 * c + 0.4 * cc
T_rows = np.array(T_rows); T_l = np.array(T_l, float); T_r = np.array(T_r, float)
def robust_fit(vals, y, w=6):
    m = np.abs(T_rows - y) <= w
    yr, vr = T_rows[m] - y, vals[m]
    med = np.median(vr)
    k = np.abs(vr - med) <= 2.5
    if k.sum() < 3: return float(med)
    return float(np.polyfit(yr[k], vr[k], 1)[1])
SLf = {y: robust_fit(T_l, y) for y in range(428, 590)}
SRf = {y: robust_fit(T_r, y) for y in range(428, 590)}
CF = {y: (SLf[y] + SRf[y]) / 2.0 for y in range(428, 590)}
info['strand_centre_orig'] = {str(y): round(CF[y], 1) for y in range(440, 590, 10)}
info['strand_width_px_outline_to_outline'] = [round(min(SRf[y] - SLf[y] + 1 for y in range(440, 580)), 1), round(max(SRf[y] - SLf[y] + 1 for y in range(440, 580)), 1)]

YH = 444                  # orig row where the strand leaves the head layer
YT0, YT1 = 548, 580       # plumb ends at the shoulder line; shift tapers to 0 by the curl
SA = np.zeros((H, W), np.float32)     # strand alpha (orig): outline + 1 px halo, 1 px soft ramp
xr_ = np.arange(W, dtype=np.float32)
for y in range(YH - 14, YT1 + 4):
    SA[y] = np.clip(np.minimum(xr_ - (SLf[y] - 2.0), (SRf[y] + 2.0) - xr_), 0, 1)
foot = np.zeros((H, W), bool)          # fill footprint (orig)
for y in range(YH, YT1 + 1):
    foot[y, int(math.floor(SLf[y] - 4)):int(math.ceil(SRf[y] + (3 if y >= 452 else 2))) + 1] = True

# ------------------------------------------------------------ 3. strand-free copy
NS = img.copy()
hp = img - cv2.GaussianBlur(img, (0, 0), 2.0)
def bilin_col(col_x, yf):
    y0_ = np.floor(yf).astype(int); f = (yf - y0_)[:, None]
    return img[y0_, col_x] * (1 - f) + img[y0_ + 1, col_x] * f
# shoulder outline either side of the strand: centre row (darkness-weighted) and slope
def line_fit(xs_):
    pts = []
    for x in xs_:
        col = L[526:558, x]; d = np.clip(140 - col, 0, None)
        k = int(np.argmin(col)); lo_, hi_ = max(k - 5, 0), min(k + 6, len(col))
        pts.append((x, 526 + float((d[lo_:hi_] * np.arange(lo_, hi_)).sum() / max(d[lo_:hi_].sum(), 1e-6))))
    pts = np.array(pts, float)
    return np.polyfit(pts[:, 0], pts[:, 1], 1)
yl = 546
aL0 = int(math.floor(SLf[yl] - 4)) - 1; bR0 = int(math.ceil(SRf[yl] + 3)) + 1
pL = line_fit(range(aL0 - 12, aL0 + 1)); pR = line_fit(range(bR0, bR0 + 13))
info['strand_fill_outline_fit'] = {'left_slope': round(float(pL[0]), 2), 'right_slope': round(float(pR[0]), 2),
                                   'left_y_at_edge': round(float(np.polyval(pL, aL0)), 1), 'right_y_at_edge': round(float(np.polyval(pR, bR0)), 1)}
def hermite(x, a, b):
    ya, yb = np.polyval(pL, a), np.polyval(pR, b); ma, mb = pL[0], pR[0]
    t = (x - a) / float(b - a); h = b - a
    return (2*t**3 - 3*t**2 + 1) * ya + (t**3 - 2*t**2 + t) * h * ma + (-2*t**3 + 3*t**2) * yb + (t**3 - t**2) * h * mb
for y in range(YH, YT1 + 1):
    xsr = np.nonzero(foot[y])[0]
    a, b = xsr[0] - 1, xsr[-1] + 1          # last good left, first good right
    xs_ = np.arange(a + 1, b)
    t = (xs_ - a) / float(b - a)
    if y < 530:
        # left half mirrors the left side, right half mirrors the right side
        lm = img[y, np.clip(2 * a + 1 - xs_, 0, W - 1)]
        rm = img[y, np.clip(2 * b - 1 - xs_, 0, W - 1)]
        wr = smoothstep((t - 0.35) / 0.3)[:, None]
        NS[y, a + 1:b] = lm * (1 - wr) + rm * wr
    else:
        # carry the edge columns, shifted so the outline follows a smooth curve, and cross-fade
        yc_ = hermite(xs_.astype(float), a, b)
        g = np.exp(-((y - yc_) / 9.0) ** 2)          # the shift fades out away from the outline
        le = bilin_col(a, np.clip(y - (yc_ - np.polyval(pL, a)) * g, 0, H - 2))
        re = bilin_col(b, np.clip(y - (yc_ - np.polyval(pR, b)) * g, 0, H - 2))
        wr = smoothstep((t - 0.45) / 0.55)[:, None]
        v = le * (1 - wr) + re * wr
        # skin grain borrowed 22 px to the left, only well below the outline and from clean skin
        sx = xs_ - 22
        tex = hp[y, sx]
        okt = (L[y, sx] > 170) & (np.abs(tex).max(1) < 18) & (y > yc_ + 7)
        v += 0.8 * tex * okt[:, None]
        NS[y, a + 1:b] = v

# ------------------------------------------------------------ 4. neck, choker, body cut
yj, yc = {}, {}
for x in range(808, 890):
    col = L[470:560, x]; ys = np.arange(470, 560)
    d = np.nonzero((col < 85) & (ys >= 478))[0]
    k = d[0]
    while k + 1 < len(col) and col[k + 1] < 95: k += 1
    yj[x] = 470 + k + 1
    e = np.nonzero((col < 60) & (ys > yj[x]))[0]
    yc[x] = 470 + e[0]
for x in range(802, 808): yj[x] = yj[808]; yc[x] = yc[808]
for x in range(890, 896): yj[x] = yj[889]; yc[x] = yc[889]
NX0, NX1 = 802, 895
NP = np.zeros((H, W), bool)
for x in range(NX0, NX1 + 1): NP[yj[x]:yc[x], x] = True
below = np.zeros((H, W), bool); below[525:, :] = True
# the choker: dark component through its centre (rows 503-560), plus its 2 px edge and halo
dk = np.zeros((H, W), bool); dk[503:560, 770:930] = L[503:560, 770:930] < 60
lab_c, _ = ndi.label(dk)
chok = lab_c == lab_c[528, 846]
chok = cv2.dilate(chok.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
below |= chok
for x in range(NX0, NX1 + 1): below[yc[x]:, x] = True
info['neck_cut'] = {'x': [NX0, NX1], 'yj_ends': [int(yj[NX0]), int(yj[NX1])], 'yj_x846': int(yj[846])}

# ------------------------------------------------------------ 5. head layer
fig = ~bgmask
zone = np.zeros((H, W), bool); zone[:600, 300:1400] = True
strand_low = (SA > 0) & (yy >= YH)
cut = fig & zone & ~NP & ~strand_low & ~below
lab, n = ndi.label(cut)
face_lab = lab[400, 846]
HM = lab == face_lab
sizes = ndi.sum(cut, lab, range(1, n + 1))
objs = ndi.find_objects(lab)
for i in range(1, n + 1):
    if i == face_lab or objs[i - 1] is None: continue
    sy, sx = objs[i - 1]
    if sy.stop < 522 and sx.start > 560 and sx.stop < 1130 and sizes[i - 1] < 4000:
        HM |= lab == i
HM |= foot & (yy < 512)        # the refilled footprint in the nape zone rides with the head
Fixed = fig & zone & ~HM & ~strand_low
dist_out = ndi.distance_transform_edt(~HM)
alpha = np.where(HM, 1.0, np.clip((3.5 - dist_out) / 3.0, 0, 1) * bgmask).astype(np.float32)
ring = (~HM) & bgmask & (dist_out <= 3.0)
# side columns of the neck polygon next to nape hair: let the rotated hair overlap them by 2 px
alpha_c = alpha.copy()
side = np.zeros((H, W), bool); side[:, NX0:NX0 + 2] = True; side[:, NX1 - 1:NX1 + 1] = True
alpha_c[NP & side & (dist_out <= 2.0)] = 1.0

# ------------------------------------------------------------ 6. rotate
th = math.radians(args.angle); cx0, cy0 = args.pivot
c_, s_ = math.cos(th), math.sin(th)
M = np.array([[c_, -s_, cx0 - c_ * cx0 + s_ * cy0],
              [s_, c_, cy0 - s_ * cx0 - c_ * cy0]], np.float64)   # old -> new
info['angle_deg_clockwise'] = args.angle; info['pivot'] = [cx0, cy0]
info['affine_old_to_new'] = M.round(6).tolist()
def fwd(p): return (M[0, 0] * p[0] + M[0, 1] * p[1] + M[0, 2], M[1, 0] * p[0] + M[1, 1] * p[1] + M[1, 2])
CX0, CY0, CX1, CY1 = 480, 0, 1220, 620
def rot_crop(arr, method):
    sub = np.ascontiguousarray(arr[CY0:CY1, CX0:CX1])
    Mc = M.copy()
    Mc[0, 2] += M[0, 0] * CX0 + M[0, 1] * CY0 - CX0; Mc[1, 2] += M[1, 0] * CX0 + M[1, 1] * CY0 - CY0
    h, w = sub.shape[:2]
    if method == 'lanczos':
        o = cv2.warpAffine(sub, Mc, (w, h), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
    else:
        k = 4
        up = cv2.resize(sub, (w * k, h * k), interpolation=cv2.INTER_LANCZOS4)
        Mk = Mc.copy(); Mk[:, 2] = k * Mc[:, 2] + (k - 1) / 2.0 - Mc[:, :2] @ np.array([(k - 1) / 2.0] * 2)
        rr_ = cv2.warpAffine(up, Mk, (w * k, h * k), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        o = cv2.resize(rr_, (w, h), interpolation=cv2.INTER_AREA)
    full = np.zeros_like(arr); full[CY0:CY1, CX0:CX1] = o
    return full
def edge_strength(a, m):
    g = np.clip(a, 0, 255).astype(np.float32) @ LUM
    v = np.hypot(cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1))[m]
    return float(np.mean(np.sort(v)[-int(len(v) * 0.02):]))
m_o = np.zeros((H, W), np.uint8); m_o[305:395, 735:965] = 1
m_n = cv2.erode(cv2.warpAffine(m_o, M, (W, H), flags=cv2.INTER_NEAREST), np.ones((5, 5), np.uint8)).astype(bool)
m_o = cv2.erode(m_o, np.ones((5, 5), np.uint8)).astype(bool)
s_orig = edge_strength(img, m_o)
info['edge_strength_eyes_top2pct'] = {'input': round(s_orig, 1)}
best = None
for mth in (['lanczos', 'x4'] if args.rot == 'auto' else [args.rot]):
    rr_ = rot_crop(NS, mth); sv = edge_strength(rr_, m_n)
    info['edge_strength_eyes_top2pct'][mth] = round(sv, 1)
    if best is None or abs(sv - s_orig) < abs(best[1] - s_orig): best = (mth, sv, rr_)
info['rot_method'] = best[0]
rotRGB = best[2]
rotA = np.clip(rot_crop(alpha, best[0]), 0, 1)
rotAc = np.clip(rot_crop(alpha_c, best[0]), 0, 1)

# ------------------------------------------------------------ 7. base
base = NS.copy()
fillmask = HM | ring
bgf = bg_fill(fillmask)
base[fillmask] = bgf[fillmask]

# ------------------------------------------------------------ 8. neck remap
yjn = {}
for x in range(NX0, NX1 + 1):
    hit = np.nonzero(rotA[465:530, x] >= 0.5)[0]
    yjn[x] = 465 + hit[-1] + 1 if len(hit) else yj[x]
NPn = np.zeros((H, W), bool)
for x in range(NX0, NX1 + 1):
    y_a, y_b, y_new = yj[x], yc[x], yjn[x]
    so, sn = y_b - y_a, y_b - y_new
    for y in range(y_new - 2, y_b):
        sy = min(max(y_a + (y - y_new) * so / float(max(sn, 1)), y_a), y_b - 1)
        y0_ = int(math.floor(sy)); f = sy - y0_; y1_ = min(y0_ + 1, y_b - 1)
        base[y, x] = img[y0_, x] * (1 - f) + img[y1_, x] * f
    NPn[y_new + 1:y_b, x] = True
info['jaw_on_neck'] = {'before_yj': {'x810': int(yj[810]), 'x846': int(yj[846]), 'x885': int(yj[885])},
                       'after_yj': {'x810': int(yjn[810]), 'x846': int(yjn[846]), 'x885': int(yjn[885])}}
FixedF = (Fixed & ~NP) | NPn
aF = rotAc * (1 - FixedF.astype(np.float32))
out = base * (1 - aF[..., None]) + rotRGB * aF[..., None]

# ------------------------------------------------------------ 9. strand warp
Ya, Yb = 460, 482
pts = np.array([fwd((CF[y], y)) for y in range(436, 452)])
slope = np.polyfit(pts[:, 1], pts[:, 0], 1)          # rotated centre x(y')
r_a = float(np.polyval(slope, Ya)); sl = float(slope[0])
xp = r_a + sl * (Yb - Ya) / 2.0 if args.plumb_x is None else args.plumb_x
def dx_of(y):
    if y <= YT0: return xp - CF[y]
    return (xp - CF[YT0]) * (1 - smoothstep((y - YT0) / float(YT1 - YT0)))
SX0, SX1 = 905, 1000
y_start = int(math.floor(fwd((CF[YH], YH))[1])) - 3
ys_f = np.arange(y_start, YT1 + 1)
gx, gy = np.meshgrid(np.arange(SX0, SX1, dtype=np.float64), ys_f.astype(np.float64))
# inverse rotation
dxp, dyp = gx - cx0, gy - cy0
rx = cx0 + c_ * dxp + s_ * dyp; ry = cy0 - s_ * dxp + c_ * dyp
dxv = np.array([dx_of(int(y)) if y >= 432 else 0.0 for y in ys_f])[:, None]
shx, shy = gx - dxv, gy
w = smoothstep((gy - Ya) / float(Yb - Ya))
mx = ((1 - w) * rx + w * shx).astype(np.float32); my = ((1 - w) * ry + w * shy).astype(np.float32)
sRGB = cv2.remap(img, mx, my, cv2.INTER_LANCZOS4 if best[0] == 'lanczos' else cv2.INTER_CUBIC)
sA = np.clip(cv2.remap(SA, mx, my, cv2.INTER_LINEAR), 0, 1)
# only the strand that left the head layer (orig rows >= YH - 2) is drawn here
sA *= (my >= YH - 2)
reg = out[y_start:YT1 + 1, SX0:SX1]
out[y_start:YT1 + 1, SX0:SX1] = reg * (1 - sA[..., None]) + sRGB * sA[..., None]
strand_drawn = np.zeros((H, W), bool); strand_drawn[y_start:YT1 + 1, SX0:SX1] = sA > 0
# measured centre of the drawn strand per final row (alpha-weighted)
cen_new = {}
for i, y in enumerate(ys_f):
    a_ = sA[i]
    if a_.sum() > 3: cen_new[int(y)] = float((a_ * np.arange(SX0, SX1)).sum() / a_.sum())
info['strand'] = {'warp_rotation_until_y': Ya, 'blend_rows': [Ya, Yb], 'rotated_lean_deg_at_junction': round(math.degrees(math.atan(-sl)), 1),
                  'plumb_x': round(xp, 1), 'plumb_rows': [Yb, YT0], 'taper_rows': [YT0, YT1],
                  'shift_px': {str(y): round(dx_of(y), 1) for y in range(YH, YT1 + 1, 8)},
                  'drawn_centre_x': {str(y): round(cen_new[y], 1) for y in range(y_start + 3, YT1 + 1, 6) if y in cen_new}}

# ------------------------------------------------------------ 10. re-stamp specks
def restamp(pt, r=3):
    x, y = pt; nx, ny = fwd(pt)
    ix, iy = int(round(nx - x)), int(round(ny - y))
    patch = img[y - r:y + r + 1, x - r:x + r + 1]
    tgt = out[y - r + iy:y + r + 1 + iy, x - r + ix:x + r + 1 + ix]
    pl = patch @ LUM
    wgt = np.clip((pl - np.median(pl)) / 40.0, 0, 1)[..., None]
    out[y - r + iy:y + r + 1 + iy, x - r + ix:x + r + 1 + ix] = np.maximum(tgt, tgt * (1 - wgt) + patch * wgt)
    return (x + ix, y + iy)
specks = {}
for name, guess in [('catchlight', (773, 374)), ('nose_glint', (834, 414))]:
    gx_, gy_ = guess
    win = L[gy_ - 4:gy_ + 5, gx_ - 4:gx_ + 5]
    k = np.unravel_index(np.argmax(win), win.shape)
    pt = (gx_ - 4 + int(k[1]), gy_ - 4 + int(k[0]))
    specks[name] = {'orig': list(pt), 'peak_luma_orig': round(float(L[pt[1], pt[0]]), 1)}
    specks[name]['new'] = list(restamp(pt))

# ------------------------------------------------------------ 11. protect the rest
touched = HM | ring | (rotAc > 0.002) | NP | NPn | strand_drawn | foot
for x in range(NX0, NX1 + 1): touched[yjn[x] - 2:yc[x], x] = True
for name in specks:
    nx, ny = specks[name]['new']; touched[ny - 4:ny + 5, nx - 4:nx + 5] = True
touched = cv2.dilate(touched.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
outq = np.clip(np.round(out), 0, 255).astype(np.uint8)
final = src8.copy(); final[touched] = outq[touched]
Image.fromarray(final).save(args.out)
for name in specks:
    nx, ny = specks[name]['new']
    specks[name]['peak_luma_new'] = round(float((final[ny - 1:ny + 2, nx - 1:nx + 2].astype(np.float32) @ LUM).max()), 1)
info['specks'] = specks
chg = (final != src8).any(2)
info['changed_px'] = int(chg.sum())
ys_c, xs_c = np.nonzero(chg)
info['changed_bbox_x0y0x1y1'] = [int(xs_c.min()), int(ys_c.min()), int(xs_c.max()), int(ys_c.max())]
info['outside_touched_identical'] = bool((final[~touched] == src8[~touched]).all())
txt = json.dumps(info, indent=1)
print(txt)
if dbg:
    open(os.path.join(dbg, 'level_A_info.json'), 'w').write(txt)
    vis = src8.astype(np.float32).copy()
    for m_, col in [(HM, (0, 255, 0)), (Fixed, (255, 0, 0)), (SA > 0.5, (0, 0, 255)), (NP, (255, 255, 0)), (ring, (255, 0, 255))]:
        vis[m_] = vis[m_] * 0.5 + np.array(col) * 0.5
    Image.fromarray(vis.astype(np.uint8)[0:640, 520:1180]).save(os.path.join(dbg, 'masks.png'))
    Image.fromarray(np.clip(NS, 0, 255).astype(np.uint8)[420:600, 890:1000]).resize((440, 720), Image.NEAREST).save(os.path.join(dbg, 'nostrand4.png'))
