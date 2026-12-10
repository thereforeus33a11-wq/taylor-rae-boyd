"""Stage 6: groin (bare) + tuft (both). Redraws the inguinal folds as tapered brown folds (mirror pair, one
continuous stroke each, shading continuous across the tan line), the pubic tuft as soft downward/inward wisps
with no density edge, the crotch as a short soft cleft with labial pads, and adds form shading to the covered skin."""
import numpy as np, cv2, sys
from scipy.sparse import lil_matrix, csr_matrix
from scipy.sparse.linalg import spsolve
from scipy.interpolate import PchipInterpolator
RP = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/repose2/'
sys.path.insert(0, RP)
from geom import *
from seg2 import ld
from build_util import *

SC = ld(RP + 'stage5_C.png'); SB = ld(RP + 'stage5_B.png')
yy, xx = np.mgrid[0:H, 0:W]
mirp = lambda pts: [(2 * C - x, y) for x, y in pts]

# top tan line (bare) across the tuft zone, from the clean columns either side
tl = PchipInterpolator([680, 700, 720, 740, 760, 800, 840, 860, 880, 900], [1000, 1004, 1008, 1012, 1014, 1015, 1007, 1004, 998, 993])
def is_tan(x, y): return y < tl(np.clip(x, 680, 900))

def class_fill(img, M, cls):
    """harmonic fill of M, each class (bool map cls) from its own known pixels only (Neumann across classes)"""
    out = img.copy()
    for c in (True, False):
        U = M & (cls == c)
        ys, xs = np.nonzero(U)
        if not len(ys): continue
        idx = -np.ones((H, W), int); idx[ys, xs] = np.arange(len(ys))
        A = lil_matrix((len(ys), len(ys))); b = np.zeros((len(ys), 3))
        for k, (y, x) in enumerate(zip(ys, xs)):
            cnt = 0
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                y2, x2 = y + dy, x + dx
                if cls[y2, x2] != c: continue
                cnt += 1
                if U[y2, x2]: A[k, idx[y2, x2]] = -1
                else: b[k] += img[y2, x2]
            A[k, k] = max(cnt, 1)
        A = csr_matrix(A)
        for ch in range(3):
            out[ys, xs, ch] = spsolve(A, b[:, ch])
    return out

# waist tan line: one smooth curve across the bikini top (measured on stage 5 where clean; tl in the middle).
# The old class map used tl clamped at x 680/900, which put a 9 px step at x 680 and aliased the edge.
yc = PchipInterpolator([600, 620, 640, 660, 680, 700, 720, 740, 760, 800, 840, 860, 880, 900, 920, 940, 960, 980, 1000],
                       [984, 985, 990.2, 991.5, 995, 1002, 1007.5, 1011.5, 1014, 1015, 1007, 1003.5, 998, 992, 987, 984, 981.2, 979.3, 978.5])
cls = (yy < yc(np.clip(xx, 600, 1000)))
SC5, SB5 = SC.copy(), SB.copy()
hairlike = lambda im: ((im[..., 1] / np.maximum(im[..., 0], 1)) > 0.84) & (im[..., 0] > 165) & (im[..., 2] < im[..., 1] - 22)
zone_t = (xx >= 715) & (xx <= 885) & (yy >= 955) & (yy <= 1140)

# ---------------- bare: erase old folds, slit and tuft ----------------
oldL = [(657, 935), (668, 962), (700, 1030), (740, 1110), (770, 1160), (785, 1174)]
oldR = [(925, 935), (898, 975), (887, 995), (882, 1040), (870, 1080), (845, 1130), (812, 1172)]
er = (poly_mask(oldL, 5) | poly_mask(oldR, 5) | poly_mask([(673, 932), (693, 960)], 4)) & (SB.mean(2) < 150) & (yy > 915) & (yy < 1176)
er |= (np.abs(xx - 800) <= 6) & (yy >= 1122) & (yy <= 1172) & (SB.mean(2) < 160)
# abdomen ends of the old V-lines (both sides) and specks beside the crotch: every dark-ish pixel in the zones
zab = (((xx >= 648) & (xx <= 722)) | ((xx >= 878) & (xx <= 952))) & (yy >= 912) & (yy <= 1002)
zcr = (xx >= 768) & (xx <= 832) & (yy >= 1128) & (yy <= 1169)
er |= (zab | zcr) & (SB.mean(2) < 150)
SB = class_fill(SB, dil(er, 1), cls)          # tan from tan, pale from pale (Telea pulled pale into the tan: hump)
tB = dil(hairlike(SB) & zone_t, 2)
SB = class_fill(SB, tB, cls)

# ---------------- clothed: erase the twiggy tuft above the waistband ----------------
skinC = (SC[..., 0] - SC[..., 2] > 30)
erC = zab & (SC.mean(2) < 150) & skinC
SC = class_fill(SC, dil(erC, 1), cls)
tC = dil(hairlike(SC) & zone_t & (yy < 1015), 2) & dil(skinC, 1)
SC = class_fill(SC, tC, cls)

# ---------------- old tuft above the waist line left soft light puffs and blocks: refill that area from its rim ----------------
puff = (xx >= 736) & (xx <= 866) & (yy >= 962) & cls
for k in ('B', 'C'):
    img = SB if k == 'B' else SC
    m = puff & (np.ones((H, W), bool) if k == 'B' else ero((img[..., 0] - img[..., 2] > 30) & (img.mean(2) > 110), 1))
    img = class_fill(img, m, cls)
    if k == 'B': SB = img
    else: SC = img

# ---------------- leftover specks of the old lines (mid-tone dots beside the old folds), both classes ----------------
from scipy.ndimage import median_filter
zone_s = (xx >= 640) & (xx <= 960) & (yy >= 960) & (yy <= 1150)
for k in ('B', 'C'):
    img = SB if k == 'B' else SC
    L_ = img.mean(2); Lm = median_filter(L_, 9)
    ok = np.ones((H, W), bool) if k == 'B' else ero((img[..., 0] - img[..., 2] > 30) & (L_ > 110), 2)
    sp = zone_s & ok & (L_ > 60) & (L_ < Lm - 14)
    if sp.any():
        img = class_fill(img, dil(sp, 1) & (ok if k == 'C' else True), cls)
    if k == 'B': SB = img
    else: SC = img

# ---------------- waist tan line re-rendered anti-aliased on the smooth curve (bare; clothed skin copies it) ----------------
srcB = SB.copy()
for x in range(615, 986):
    wx = np.clip(min(x - 615, 985 - x) / 10.0, 0, 1)
    y0 = float(yc(x))
    f0, c0 = int(np.floor(y0)), int(np.ceil(y0))
    tanE = srcB[f0 - 7:f0 - 4, x].mean(0); paleE = srcB[c0 + 7:c0 + 10, x].mean(0)
    for y in range(f0 - 8, c0 + 9):
        tv = srcB[y, x] if y <= y0 - 4 else tanE
        pv = srcB[y, x] if y >= y0 + 7 else paleE
        t_ = np.clip((y - y0) / 1.6 + 0.5, 0, 1); t_ = t_ * t_ * (3 - 2 * t_)
        SB[y, x] = srcB[y, x] * (1 - wx) + (tv * (1 - t_) + pv * t_) * wx
skC = ero((SC[..., 0] - SC[..., 2] > 30) & (SC.mean(2) > 110), 1)
bandW = np.zeros((H, W), bool)
for x in range(615, 986):
    y0 = float(yc(x)); bandW[int(y0) - 8:int(y0) + 10, x] = True
cp = bandW & skC
SC[cp] = SB[cp]

# ---------------- form shading on the covered skin (continuous across the tan lines) ----------------
S = np.ones((H, W), np.float32)
dx = np.abs(xx - C).astype(np.float32)
side = np.clip((dx - 110) / 110.0, 0, 1); side = side * side * (3 - 2 * side)
vert = np.clip((yy - 930) / 40.0, 0, 1) * np.clip((1200 - yy) / 40.0, 0, 1)
S -= 0.075 * side * vert
mound = np.exp(-(((xx - C) / 46.0) ** 2 + ((yy - 1055) / 38.0) ** 2))
S += 0.03 * mound
foldL = [(662, 922), (671, 952), (686, 990), (706, 1035), (730, 1082), (755, 1124), (775, 1152), (788, 1166)]
foldR = mirp(foldL)
# soft shadow on the thigh side of each fold (offset outward/down by ~4 px)
offL = [(x - 3, y + 3) for x, y in foldL]; offR = mirp(offL)
sh = np.maximum(stroke_alpha((H, W), offL, [1, 4, 5, 5, 5, 4, 3, 2]), stroke_alpha((H, W), offR, [1, 4, 5, 5, 5, 4, 3, 2]))
sh = cv2.GaussianBlur(sh, (0, 0), 3.5)
S -= 0.07 * sh
# labial pads: soft rounded shading either side of the cleft
pads = np.zeros((H, W), np.float32)
for cx in (C - 10, C + 10):
    pads += np.exp(-(((xx - cx) / 9.0) ** 2 + ((yy - 1160) / 15.0) ** 2))
S -= 0.05 * cv2.GaussianBlur(pads, (0, 0), 1.5)
skinB = (SB[..., 0] - SB[..., 2] > 25) & (SB.mean(2) > 90)
S = np.where(skinB & (yy > 900) & (yy < 1210), S, 1.0)
SB = SB * S[..., None]

# ---------------- folds: one continuous tapered brown stroke per side (darkening, not black ink) ----------------
wf = [0.15, 0.7, 1.05, 1.2, 1.15, 1.0, 0.7, 0.25]
fa = np.maximum(stroke_alpha((H, W), foldL, wf), stroke_alpha((H, W), foldR, wf)) * 0.85
SB = SB * (1 - fa[..., None] * np.array([0.5, 0.58, 0.6], np.float32))
skC2 = ((SC[..., 0] - SC[..., 2] > 30) & (SC.mean(2) > 110)).astype(np.float32)
skC2 = cv2.erode(skC2, np.ones((3, 3), np.uint8))
SC = SC * (1 - (fa * skC2)[..., None] * np.array([0.5, 0.58, 0.6], np.float32))

# ---------------- cleft: short, soft, tapering up from the thigh-gap arch ----------------
# thigh-gap apex: thinner, softer meeting of the inner-thigh lines (was a heavy ink ring = keyhole)
strip_ = ld(RP + '../clothed_v14a.png')[:, 20:320]
PLATE = np.concatenate([strip_] * (W // 300 + 2), 1)[:, :W]
arch = [(780.5, 1190), (782.5, 1183), (787, 1177.5), (793, 1174.5), (798, 1173.6), (803, 1175), (807.5, 1179.5), (810, 1185), (811, 1190)]
pa = catmull(arch, 30)
cy = np.interp(np.arange(W), pa[:, 0], pa[:, 1], left=-1, right=-1)
zar = (xx >= 776) & (xx <= 815) & (yy >= 1166) & (yy <= 1189)
SB = inpaint(SB, zar & (SB.mean(2) < 150) & (yy < cy[None, :] - 1.5), 3)
gap = zar & (yy > cy[None, :] + 0.5) & (xx > 781) & (xx < 810)
SB[gap] = PLATE[gap]
SB = put(SB, stroke_alpha((H, W), arch, [2.0, 1.8, 1.35, 1.0, 0.85, 1.0, 1.35, 1.8, 2.0]) * (yy <= 1190), (30, 18, 16))
cl = stroke_alpha((H, W), [(800, 1152), (799.4, 1161), (798.6, 1168), (798.2, 1173.5)], [0.1, 0.5, 0.75, 0.8]) * 0.8
SB = SB * (1 - cl[..., None] * np.array([0.55, 0.62, 0.64], np.float32))

# ---------------- tuft: soft inverted triangle of wisps growing down and in ----------------
rng = np.random.default_rng(14)
HAIR = np.array([228, 204, 146], np.float32)
TOP, APEX, HW = 978.0, 1098.0, 56.0
layer = np.zeros((H, W), np.float32); colacc = np.zeros((H, W, 3), np.float32)
n = 0
while n < 300:
    y0 = rng.uniform(TOP - 4, APEX - 6)
    w = HW * (APEX - y0) / (APEX - 992.0)
    w = min(w, HW)
    # density: ramps in over the top 26 px (no hard edge), sparser at the sides
    pin = np.clip((y0 - TOP) / 55.0, 0, 1) ** 1.6
    x0 = rng.uniform(-w, w)
    if rng.random() > pin * (1 - (abs(x0) / max(w, 1)) ** 2.2): continue
    L = rng.uniform(8, 17)
    ang = -np.sign(x0) * (0.12 + 0.45 * abs(x0) / max(w, 1)) + rng.normal(0, 0.12)
    d = np.array([np.sin(ang), np.cos(ang)])
    p0 = np.array([C + x0, y0]); p2 = p0 + d * L
    bend = rng.normal(0, 2.0)
    p1 = (p0 + p2) / 2 + np.array([d[1], -d[0]]) * bend
    a = stroke_alpha((H, W), [tuple(p0), tuple(p1), tuple(p2)], [0.5, 0.38, 0.12], n=8) * rng.uniform(0.45, 0.8)
    col = HAIR + rng.normal(0, 9)
    upd = a > layer
    colacc[upd] = col
    layer = np.maximum(layer, a)
    n += 1
wtri = np.clip(HW * (APEX - yy) / (APEX - 992.0), 1, HW)
under = np.clip(1 - np.abs(xx - C) / wtri, 0, 1) * np.clip((yy - 985) / 60.0, 0, 1) * np.clip((APEX - 8 - yy) / 30.0, 0, 1)
under = cv2.GaussianBlur(under.astype(np.float32), (0, 0), 5) * 0.10
for k in ('B', 'C'):
    img = SB if k == 'B' else SC
    allow = np.ones((H, W), bool) if k == 'B' else ((img[..., 0] - img[..., 2] > 30) & (img.mean(2) > 110))
    allow = allow.astype(np.float32)
    allow = cv2.GaussianBlur(allow, (0, 0), 0.6) * allow
    img = img * (1 - (under * allow)[..., None]) + HAIR * (under * allow)[..., None]
    la = (layer * allow)[..., None]
    img = img * (1 - la) + colacc * la
    if k == 'B': SB = img
    else: SC = img
np.save(RP + 'gen/tuft_layer.npy', layer.astype(np.float16))
sv(SC, RP + 'stage6_C.png'); sv(SB, RP + 'stage6_B.png')
print('done')
