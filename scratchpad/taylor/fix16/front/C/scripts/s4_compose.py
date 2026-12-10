"""Step 4: compose the square-on bare head.
Order: B0 (feature-free v14) -> image-right hair/neck warp (fills where the face
got narrower and the black wedge was) -> new face skin (v14 skin, extended and
mirror-averaged) -> freckles (v14's own dots, re-placed) -> nose, mouth ->
outline, rims and the black under-chin V (fitted strokes) -> eyes -> the hair
lock (v14 pixels, in place) -> brows.
Writes work/bare_head.png (full frame) and helper masks.
"""
import sys, json
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *
from annot import POLY
import geom

B = load(V14B)
B0 = load(os.path.join(WORK, 'B0_bare.png'))
H, W = B.shape[:2]
L = {k: np.load(os.path.join(WORK, 'L_%s.npy' % k)).astype(np.float64)
     for k in ('eyeR', 'eyeL', 'browR', 'browL', 'nose', 'mouth')}

SS = 4
CX0, CY0, CX1, CY1 = 680, 240, 1000, 450          # working crop
cw, chh = CX1 - CX0, CY1 - CY0

# ------------------------------------------------------------------ geometry
edgeL = geom.skin_edge(-1)
edgeR = geom.skin_edge(+1)
face_poly = np.vstack([edgeL, edgeR[::-1]])        # closed: L top->chin, R chin->top
yj = geom.neck_junction()
vL = geom.v_lower(-1); vR = geom.v_lower(+1)
print('neck junction y %.2f' % yj)


def ink_width(y):
    # outline ink width (px): ~2.8 on the cheek (v14 cheek outline), tapering to
    # ~1.8 along the jaw (v14 L jaw line), as v14's own strokes
    return np.interp(y, [262, 330, 352, 372, 395, 405], [2.8, 2.8, 2.3, 1.9, 1.8, 2.0])


# signed distance at 4x: + inside the face (skin side), - outside
def raster4(poly):
    im = Image.new('L', (cw * SS, chh * SS), 0)
    d = ImageDraw.Draw(im)
    d.polygon([((x - CX0 + 0.5) * SS - 0.5, (y - CY0 + 0.5) * SS - 0.5) for x, y in poly], fill=255)
    return np.asarray(im) > 127


face4 = raster4(face_poly)
din = cv2.distanceTransform(face4.astype(np.uint8), cv2.DIST_L2, 5) / SS
dout = cv2.distanceTransform((~face4).astype(np.uint8), cv2.DIST_L2, 5) / SS
sd4 = np.where(face4, din - 0.5 / SS, -(dout - 0.5 / SS))
yy4, xx4 = np.mgrid[0:chh * SS, 0:cw * SS]
Y4 = CY0 + (yy4 + 0.5) / SS - 0.5
X4 = CX0 + (xx4 + 0.5) / SS - 0.5
w4 = ink_width(Y4)
# black under-chin V: a band under the jaw between the neck lines, ~2 px at
# the neck lines (the jaw line's own width) growing to V_T px at the chin, so
# its lower edge is a V pointing down at the axis (symmetric version of v14's
# comic under-jaw black).
V_T = float(os.environ.get('V_T', 9.0))
bot = np.vstack([edgeL[edgeL[:, 1] >= yj - 2], edgeR[edgeR[:, 1] >= yj - 2][::-1]])
order_ = np.argsort(bot[:, 0])
bx_, by_ = bot[order_, 0], bot[order_, 1]
vx = np.arange(AXIS - geom.NECK_HALF, AXIS + geom.NECK_HALF + 0.01, 0.25)
vy_top = np.interp(vx, bx_, by_)
tv = 1.9 + (V_T - 1.9) * (1 - np.abs(vx - AXIS) / geom.NECK_HALF)
vy_low = vy_top + tv
VPOLY = np.vstack([np.stack([vx, vy_top - 1.0], -1), np.stack([vx, vy_low], -1)[::-1]])
v4 = raster4(VPOLY) & ~face4
ink4 = ((sd4 < 0) & (sd4 > -w4) & (Y4 >= 284)) | v4
# fade the new outline in at the top (joins v14's line, which stays above 284)
fade4 = np.clip((Y4 - 284) / 6.0, 0, 1)


def down(a4):
    return a4.reshape(chh, SS, cw, SS, *a4.shape[2:]).mean((1, 3))


face1 = down(face4.astype(float))                   # coverage of the face (1x)
ink1 = down(ink4.astype(float) * np.where(v4, 1.0, fade4))
newstuff4 = face4 | ink4
newstuff1 = down(newstuff4.astype(float))

# ------------------------------------------------------- image-right warp
# Source boundary (v14): outer side of the cheek outline ink, then the outer
# (lower-right) edge of the black jaw wedge, then under the old chin. Hand
# traced on 6x zooms (z/g_jawR.png); values are image px.
OLD_CHEEK = [(883.7, 262), (883.7, 266), (885.4, 272), (886.6, 278), (888.0, 284), (889.3, 290), (890.6, 296),
             (892.0, 302), (893.4, 308), (894.7, 314), (896.2, 320), (897.4, 326), (897.6, 331)]
OLD_JAW = [(897.6, 331), (895.5, 338), (892.0, 345), (888.0, 352), (884.0, 359), (880.0, 365), (875.0, 372),
           (868.0, 381), (860.0, 391), (850.0, 400), (843.5, 405.0)]
OLD_V = [(843.5, 405.0), (836.0, 411.0), (830.0, 415.5), (824.0, 419.0), (820.0, 421.0), (815.0, 418.0),
         (810.0, 415.0), (805.0, 411.5), (800.0, 409.5)]


def resample(pts, n):
    pts = np.asarray(pts, float)
    seg = np.hypot(*np.diff(pts, axis=0).T)
    s = np.concatenate([[0], np.cumsum(seg)])
    t = np.linspace(0, s[-1], n)
    return np.stack([np.interp(t, s, pts[:, 0]), np.interp(t, s, pts[:, 1])], -1)


# New boundary (outer side of the new ink / V)
yc = np.arange(262, 331.01, 0.5)
new_cheek = np.stack([AXIS + geom.half(yc) + ink_width(yc), yc], -1)
old_cheek_x = np.interp(yc, [p[1] for p in OLD_CHEEK], [p[0] for p in OLD_CHEEK])
old_cheek = np.stack([old_cheek_x, yc], -1)
yjw = np.arange(331, yj + 0.01, 0.5)
new_jaw = np.stack([AXIS + geom.half(yjw) + ink_width(yjw), yjw], -1)
new_jaw[-1] = (AXIS + geom.NECK_HALF, yj)
n_j = len(new_jaw)
old_jaw = resample(OLD_JAW, n_j)
new_v = resample(np.stack([vx[vx >= AXIS], vy_low[vx >= AXIS]], -1)[::-1], 60)
old_v = resample(OLD_V, 60)
NEW_B = np.vstack([new_cheek, new_jaw, new_v])
OLD_B = np.vstack([old_cheek, old_jaw, old_v])
OFF = float(os.environ.get('WARP_OFF', 1.8))
tg = np.gradient(OLD_B, axis=0)
tg /= np.maximum(np.hypot(tg[:, 0], tg[:, 1]), 1e-6)[:, None]
nrm = np.stack([tg[:, 1], -tg[:, 0]], -1)
flip = ((OLD_B - np.array([800.0, 330.0])) * nrm).sum(1) < 0
nrm[flip] *= -1
OLD_B = OLD_B + OFF * nrm
Dpts = OLD_B - NEW_B

# displacement field (backward map: new(p) = old(p + D(p))) on the image-right
# region outside the new face, by harmonic interpolation (Laplace) between the
# boundary values above and D = 0 far away (hair silhouette, hair bottom, top).
WX0, WY0, WX1, WY1 = 800, 258, 996, 440
ww, wh = WX1 - WX0, WY1 - WY0
D = np.zeros((wh, ww, 2))
fixed = np.zeros((wh, ww), bool)
# outer Dirichlet D = 0 (box edges, and everything outside the allowed mask
# shrunk by 3 px, so nothing outside the mask moves)
fixed[:, -1] = True; fixed[-1, :] = True; fixed[0, :] = True
AM = load_mask(MASK) > 0.5
AMs = ndi.binary_erosion(AM, iterations=3)
fixed |= ~AMs[WY0:WY1, WX0:WX1]
# new-face pixels (and the V) are outside the domain; boundary values on the
# pixels just outside the new stuff
ns = np.zeros((H, W), bool)
ns[CY0:CY1, CX0:CX1] = newstuff1 > 0.02
nsw = ns[WY0:WY1, WX0:WX1]
ring = ndi.binary_dilation(nsw, iterations=1) & ~nsw
ry, rx = np.nonzero(ring)
from scipy.spatial import cKDTree
tree = cKDTree(NEW_B)
dd, ii = tree.query(np.stack([rx + WX0, ry + WY0], -1))
use = dd < 3.5
D[ry[use], rx[use]] = Dpts[ii[use]]
fixed[ry[use], rx[use]] = True
dom = ~nsw & ~fixed
# left edge (x = 800 column) below the chin: Neumann (just not fixed)
Df = harmonic_fill(D, dom, valid=fixed)
Df[nsw] = 0
np.save(os.path.join(WORK, 'warpD.npy'), Df)

# apply the warp to v14 bare (feature-free base) in the domain
xs_, ys_ = np.meshgrid(np.arange(WX0, WX1), np.arange(WY0, WY1))
mapx = xs_ + Df[..., 0]
mapy = ys_ + Df[..., 1]
pad = 30
src = B0[WY0 - pad:WY1 + pad, WX0 - pad:WX1 + pad]
wr = remap_patch(src, mapx - (WX0 - pad), mapy - (WY0 - pad))
wr = els(wr, 0.8, 0.8)
moved = (np.abs(Df).max(-1) > 0.05) & ~nsw & AMs[WY0:WY1, WX0:WX1]
base = B0.copy()
sub = base[WY0:WY1, WX0:WX1]
sub[moved] = wr[moved]
base[WY0:WY1, WX0:WX1] = sub
warp_mask = np.zeros((H, W), bool)
warp_mask[WY0:WY1, WX0:WX1] = moved
save_mask(warp_mask, os.path.join(WORK, 'warp_mask.png'))

# ------------------------------------------------------------- face skin
# known skin: B0 skin pixels well inside both the old and the new face, away
# from the old outline bands, the lock and the old wedge
hair, ink_, skin = classify(B0)
lockm = poly_mask((H, W), POLY['lock']) > 0
old_face = ndi.binary_fill_holes(ndi.binary_closing(skin, iterations=2))
lab, n = ndi.label(old_face)
old_face = lab == lab[340, 800]
old_face[:270] = False
dist_old = ndi.distance_transform_edt(old_face)
newF = np.zeros((H, W), bool)
newF[CY0:CY1, CX0:CX1] = face1 > 0.5
known = skin & old_face & newF & (dist_old >= 7) & ~ndi.binary_dilation(lockm, iterations=3)
known[:276] = skin[:276] & newF[:276]
work = np.zeros((H, W), bool)
work[CY0:CY1, CX0:CX1] = ndi.binary_dilation(face1 > 0.01, iterations=4)
work &= ~known
work[:262] = False
S1 = harmonic_fill(B0, work, valid=known)
# mirror-average below the eyes (smooth shading only; freckles come later)
Sm = mirror_x(S1)
wsym = np.clip((np.arange(H) - 280) / 10.0, 0, 1)[:, None, None]
both = (work | known) & mirror_x((work | known)[..., None].astype(float))[..., 0].astype(bool)
S1s = np.where(both[..., None], S1 * (1 - 0.5 * wsym) + Sm * 0.5 * wsym, S1)

# rims inside the outline (4x): lavender rim light then a dark-red form band
# on the cheek; a lavender rim along the jaw. Colours and widths measured on
# v14's own outline (image-left cheek y 312-324, image-right cheek y 316, jaw).
LAV_CHEEK = np.array([203., 180., 190.]); LAV_JAW = np.array([204., 160., 150.])
BAND = np.array([190., 113., 90.])
lav_w = np.interp(Y4, [284, 340, 360, 400, 405], [1.6, 1.6, 2.0, 1.6, 0.0])
band_w = np.interp(Y4, [284, 330, 350, 362], [3.2, 3.2, 1.0, 0.0])
lav_col = LAV_CHEEK[None, None] * np.clip((360 - Y4) / 20, 0, 1)[..., None] + \
          LAV_JAW[None, None] * (1 - np.clip((360 - Y4) / 20, 0, 1))[..., None]
lav4 = (sd4 > 0) & (sd4 < lav_w) & (Y4 >= 284)
band4 = (sd4 >= lav_w) & (sd4 < lav_w + band_w) & (Y4 >= 284)

# ------------------------------------------------------------- compose
out = base.copy()
# new face skin where the new face is (coverage), from y 280 down; above it
# keep B0 (eyes and forehead)
fa = np.zeros((H, W)); fa[CY0:CY1, CX0:CX1] = face1
fa[:280] = 0
fa[280:290] *= np.linspace(0, 1, 10)[:, None]
out = out * (1 - fa[..., None]) + S1s * fa[..., None]

# freckles: v14's own dots, de-rolled with the face (about the iris midpoint),
# copied as exact deltas over the new local skin at whole-pixel offsets
dots = json.load(open(os.path.join(WORK, 'dots.json')))
N_DOTS = int(os.environ.get('N_DOTS', 96))
Mrot = rot_about(801.0, 270.6, 4.99, -1.0, 0.0)
eye_a = np.maximum(L['eyeR'][..., 3], L['eyeL'][..., 3])
blocked = ndi.binary_dilation(eye_a > 0.3, iterations=2) | ndi.binary_dilation(lockm, iterations=3)
for k in ('nose', 'mouth'):
    blocked |= ndi.binary_dilation(L[k][..., 3] > 0.05, iterations=3)
sdi = np.zeros((H, W)); sdi[CY0:CY1, CX0:CX1] = down(sd4)
inner = sdi > 6.0
placed = []
occ = np.zeros((H, W), bool)       # footprint pixels already used
near = np.zeros((H, W), bool)      # 2 px margin around placed dots (top-ups only)
Dd = np.zeros((H, W, 3))           # darkest delta per pixel


def put_dot(d, nx, ny, margin):
    dx = int(round(nx - d['cx'])); dy = int(round(ny - d['cy']))
    pts = [(x + dx, y + dy) for x, y in d['px']]
    for x, y in pts:
        if blocked[y, x] or not inner[y, x] or occ[y, x] or (margin and near[y, x]):
            return False
    for (x, y), dl in zip(pts, d['delta']):
        dl = np.array(dl)
        if luma(dl[None])[0] < luma(Dd[y, x][None])[0]:
            Dd[y, x] = dl
    for x, y in pts:
        near[max(y - 2, 0):y + 3, max(x - 2, 0):x + 3] = True
    # core pixels only block exact reuse; rings may overlap (darkest wins)
    for (x, y), dl in zip(pts, d['delta']):
        if luma(np.array(dl)[None])[0] < -8:
            occ[y, x] = True
    placed.append((d['cx'] + dx, d['cy'] + dy, d['contrast']))
    return True


for d in dots:
    p = Mrot @ np.array([d['cx'], d['cy'], 1.0])
    put_dot(d, p[0], p[1], margin=False)
n_first = len(placed)
# top up: v14 dots re-used one by one (strongest first) at free spots next to
# the band's own dots, never as a mirrored pattern
rng = np.random.default_rng(7)
band_pts = np.array([(x, y) for x, y, c in placed])
need = max(0, N_DOTS - len(placed))
order = sorted(dots, key=lambda d: -d['contrast'])
tries = 0
while need > 0 and tries < 4000:
    tries += 1
    d = order[(tries - 1) % len(order)]
    bx, by = band_pts[rng.integers(len(band_pts))]
    ang = rng.uniform(0, 2 * np.pi); r = rng.uniform(4.0, 8.0)
    if put_dot(d, bx + r * np.cos(ang), by + 0.7 * r * np.sin(ang), margin=True):
        need -= 1
out = np.clip(out + Dd, 0, 255)
print('freckles placed: %d de-rolled + %d topped up' % (n_first, len(placed) - n_first))


def comp(img, Lr):
    a = np.clip(Lr[..., 3], 0, 1)
    return img * (1 - a[..., None]) + Lr[..., :3]


out = comp(out, L['nose'])
out = comp(out, L['mouth'])
# rims and band (4x -> 1x), then the ink
lav1 = np.zeros((H, W)); lav1[CY0:CY1, CX0:CX1] = down(lav4 * 0.85 * fade4)
band1 = np.zeros((H, W)); band1[CY0:CY1, CX0:CX1] = down(band4 * 0.75 * fade4)
lavc = np.zeros((H, W, 3)); lavc[CY0:CY1, CX0:CX1] = down(lav_col)
out = out * (1 - band1[..., None]) + BAND * band1[..., None]
out = out * (1 - lav1[..., None]) + lavc * lav1[..., None]
INK = np.array([20., 7., 4.])
ink_full = np.zeros((H, W)); ink_full[CY0:CY1, CX0:CX1] = ink1
out = out * (1 - ink_full[..., None]) + INK * ink_full[..., None]
# eyes, lock (v14 pixels in place, from B0 so no old feature shows through), brows
out = comp(out, L['eyeR'])
out = comp(out, L['eyeL'])
la = poly_mask_aa((H, W), POLY['lock'])
out = out * (1 - la[..., None]) + B0 * la[..., None]
out = comp(out, L['browR'])
out = comp(out, L['browL'])

save(out, os.path.join(WORK, 'bare_head.png'))
np.save(os.path.join(WORK, 'freckles_placed.npy'), np.array(placed))
save_mask(np.clip(fa, 0, 1), os.path.join(WORK, 'newface_cov.png'))
print('done')

if os.environ.get('DEBUG_DOTS'):
    reasons = {'blocked_eye': 0, 'blocked_lock': 0, 'blocked_nm': 0, 'not_inner': 0, 'occ': 0}
    eyeb = ndi.binary_dilation(eye_a > 0.05, iterations=3)
    lockb = ndi.binary_dilation(lockm, iterations=3)
    for d in dots:
        p = Mrot @ np.array([d['cx'], d['cy'], 1.0])
        x, y = int(round(p[0])), int(round(p[1]))
        if eyeb[y, x]: reasons['blocked_eye'] += 1
        elif lockb[y, x]: reasons['blocked_lock'] += 1
        elif not inner[y, x]: reasons['not_inner'] += 1
        elif blocked[y, x]: reasons['blocked_nm'] += 1
    print(reasons)
    print('dot y range', min(d['cy'] for d in dots), max(d['cy'] for d in dots))
