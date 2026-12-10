"""Stage 2 (replaces build1): square the front torso.
Layers (target space): base (hair/background/pelvis/legs/head, smooth harmonic field) -> torso layer (right half, per-row
map, midline -> C) -> right arm layer (rigid ARM_DX). The left upper body is the mirror image of the right one (logo
excluded); below the seam row YS the original pelvis is kept and de-rotated (fly/button -> C). Head shift is an integer
(face pixels kept exactly). Old hands are erased (new hands in a later stage)."""
import numpy as np, cv2, sys, json
from PIL import Image
from scipy.sparse import lil_matrix, csr_matrix
from scipy.sparse.linalg import spsolve
RP = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/repose2/'
sys.path.insert(0, RP)
from geom import *
from seg2 import ld

C0 = ld(RP + '../clothed_v14a.png')
B0 = ld(RP + '../repose/fr/bare_pre_freckles.png')
lab = np.load(RP + 'in/lab_C.npy')
yy, xx = np.mgrid[0:H, 0:W]

def sv(a, p): Image.fromarray(np.clip(np.round(a), 0, 255).astype(np.uint8)).save(p)
def comp(ids): return np.isin(lab, ids)
def dil(m, r):
    if r <= 0: return m.copy()
    return cv2.dilate(m.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*r+1, 2*r+1))) > 0
def shift(a, dx):
    o = np.empty_like(a)
    if dx < 0:
        o[:, :W+dx] = a[:, -dx:]; o[:, W+dx:] = a[:, -1:]
    elif dx > 0:
        o[:, dx:] = a[:, :W-dx]; o[:, :dx] = a[:, :1]
    else: o[:] = a
    return o
def mirror(a):
    """x -> 2C - x"""
    m = a[:, ::-1]
    return np.roll(m, 2 * C - (W - 1), axis=1)

strip = C0[:, 20:320].copy()
PLATE = np.concatenate([strip] * (W // 300 + 2), 1)[:, :W]

Lh = pchip([860, 900, 940, 960, 980, 1000, 1020, 1040, 1060, 1080, 1100, 1140, 1180, 1220, 1400],
           [660, 645, 625, 618, 611, 607, 598, 588, 580, 575, 570, 565, 562, 561, 561])
Rh = pchip([860, 900, 940, 960, 980, 1000, 1020, 1040, 1060, 1080, 1100, 1140, 1180, 1220, 1400],
           [944, 963, 981, 990, 996, 1002, 1010, 1017, 1024, 1030, 1036, 1045, 1050, 1051, 1051])
hipL = np.array([Lh(y) for y in range(H)]); hipR = np.array([Rh(y) for y in range(H)])
import geom
geom.Lh_at_YS[0] = float(Lh(YS))

# ---------------- erase old hands and the old left forearm --------------------------------------
erase = np.zeros((H, W), bool)
erase |= (xx >= 1062) & (yy >= 1040) & (yy <= 1350) & (xx <= 1205)
erase |= (xx <= 557) & (yy >= 1020) & (yy <= 1350) & (xx >= 435)
erase |= (xx <= 567) & (yy >= 1058) & (yy <= 1100) & (xx >= 540)
armL = dil(comp([57]), 7) & (yy >= 868) & (yy <= 1060) & (xx < 700) & ~dil(comp([58]), 2)
erase |= armL
erase &= ~((xx > hipL[:, None] - 6) & (xx < hipR[:, None] + 6) & (yy >= 860))
C1 = C0.copy(); B1 = B0.copy()
C1[erase] = PLATE[erase]; B1[erase] = PLATE[erase]

# ---------------- torso layer (right half) ---------------------------------------------------------
mapy = yy.astype(np.float32)
mapx_T = xx.astype(np.float32).copy()
xt = np.arange(W, dtype=np.float64)
for y in range(430, 1011):
    mapx_T[y] = row_map_right(y, xt)
T_C = cv2.remap(C1, mapx_T, mapy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
T_B = cv2.remap(B1, mapx_T, mapy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
NECK_CUT = 452
tm = comp([58, 48]) | (comp([47]) & (yy >= NECK_CUT))
tm = cv2.morphologyEx(tm.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))) > 0
tm = dil(tm, 5) & ~comp([52, 60, 64, 49, 1, 57])
tm &= (yy >= 436) & (yy <= 1010)
TM_t = (cv2.remap(tm.astype(np.float32), mapx_T, mapy, cv2.INTER_LINEAR) > 0.5) & (xx >= C - 2)

# ---------------- right arm layer (rigid) -------------------------------------------------------
am = dil(comp([52]), 5) & ~comp([60, 64, 49, 1, 58, 48, 47]) & (yy >= 560) & (yy <= 1064)
# include the red sleeve hem trim pieces touching the arm's top (non-white, non-skin comps above y 600)
AM_t = shift(am, ARM_DX)
A_C = shift(C1, ARM_DX); A_B = shift(B1, ARM_DX)
# arm inner / outer edges in target (per row)
Ai_t = np.full(H, np.nan); Ao_t = np.full(H, np.nan)
for y in range(560, 1065):
    xs = np.nonzero(AM_t[y])[0]
    if len(xs): Ai_t[y] = xs.min(); Ao_t[y] = xs.max()

# ---------------- base source: torso (rows < YS) and right arm removed (nearest outside fill) ---------
hole = (tm & (yy < YS)) | am
# exclude the neck/chest V and the head
hole &= (yy >= 436) & (yy < YS - 32)
# label each non-hole pixel, then distance transform on the hole mask gives the nearest zero (non-hole) pixel label
inv = (~hole).astype(np.uint8)
dist, lbl = cv2.distanceTransformWithLabels(1 - inv, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
zy, zx = np.nonzero(inv == 1)
# labels are assigned to zero pixels of (1-inv) in scan order
order = np.zeros(lbl.max() + 1, int); order_y = np.zeros(lbl.max() + 1, int)
lab_at_zero = lbl[zy, zx]
order[lab_at_zero] = zx; order_y[lab_at_zero] = zy
fy_, fx_ = order_y[lbl], order[lbl]
C1b = C1.copy(); B1b = B1.copy()
C1b[hole] = C1[fy_[hole], fx_[hole]]; B1b[hole] = B1[fy_[hole], fx_[hole]]

# ---------------- base field --------------------------------------------------------------------
S = 4; h, w = H // S, W // S
val = np.full((h, w), np.nan)
ys4 = np.arange(h) * S + S / 2; xs4 = np.arange(w) * S + S / 2
Y4, X4 = np.meshgrid(ys4, xs4, indexing='ij')
iy = np.clip(ys4.astype(int), 0, H - 1)
val[Y4 <= 340] = HEAD_DX
face_t = shift(dil(comp([19]), 6), HEAD_DX)
wedge = np.zeros((H, W), np.uint8)
cv2.fillPoly(wedge, [np.array([[812, 398], [900, 345], [912, 352], [912, 392], [860, 430], [818, 432]], np.int32)], 1)
wedge_t = shift(wedge > 0, HEAD_DX)
q = lambda m: cv2.resize(m.astype(np.uint8), (w, h), interpolation=cv2.INTER_NEAREST) > 0
val[q(face_t | wedge_t)] = HEAD_DX
Rt4 = np.array([Rt(y) for y in ys4]); Rs4 = np.array([Rs(y) for y in ys4])
Ai4 = Ai_t[iy]; Ao4 = Ao_t[iy]
# (a) visible gap next to the torso outline follows the outline
gapz = (Y4 >= 640) & (Y4 < YS) & (X4 >= Rt4[:, None] - 6) & (X4 <= np.nan_to_num(Ai4, nan=0)[:, None] - 1)
val[gapz] = (Rt4 - Rs4)[:, None].repeat(w, 1)[gapz]
# (b) outside the arm: rigid with the arm
outz = (Y4 >= 560) & (Y4 <= 1068) & (X4 >= np.nan_to_num(Ao4, nan=1e9)[:, None] + 2) & (X4 <= 1290)
outz |= (X4 >= 1000) & (Y4 >= 520) & (Y4 < 560) & (X4 <= 1290)
val[outz] = ARM_DX
# (c) left hair zone (covered where the mirrored band lies)
dLy = lambda y: np.interp(y, [480, 560, 640, 720, 1100], [-60, -60, -50, -40, -40])
Lb4 = 2 * C - np.nan_to_num(Ao4, nan=1e9)
leftz = (X4 <= Lb4[:, None] - 2) & (Y4 >= 560) & (Y4 <= 1068) & (X4 >= 330)
leftz |= (X4 <= 600) & (Y4 >= 520) & (Y4 < 560) & (X4 >= 330)
val[leftz] = dLy(Y4)[leftz]
# (d) pelvis and legs
for i, y in enumerate(ys4):
    if y >= YS - 30:
        lh, rh = Lh(y), Rh(y)
        rh_s = float(Rs(y)) if y <= 1000 else rh
        lt = left_target(y, lh); rt_ = float(Rt(y)) if y <= 1000 else rh
        inside = (xs4 >= lt - 14) & (xs4 <= rt_ + 14)
        if y <= 1200:
            d = xs4 - pelvis_map(y, xs4, lh, rh_s, lt, rt_)
        else:
            d = np.zeros_like(xs4)
        val[i, inside] = d[inside]
    if y >= 1240: val[i, :] = 0
free = np.isnan(val)
idx = -np.ones((h, w), int); idx[free] = np.arange(free.sum())
n = int(free.sum()); A = lil_matrix((n, n)); b = np.zeros(n)
fy, fx = np.nonzero(free)
for k, (i, j) in enumerate(zip(fy, fx)):
    cnt = 0
    for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        ii, jj = i + di, j + dj
        if 0 <= ii < h and 0 <= jj < w:
            cnt += 1
            if free[ii, jj]: A[k, idx[ii, jj]] = -1
            else: b[k] += val[ii, jj]
    A[k, k] = cnt
sol = spsolve(csr_matrix(A), b)
D = val.copy(); D[free] = sol
D_full = cv2.resize(D.astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
D_full[yy <= 336] = HEAD_DX
D_full[face_t | wedge_t] = HEAD_DX
np.save(RP + 'gen/D_base.npy', D_full)
mapx_B = (xx - D_full).astype(np.float32)
base_C = cv2.remap(C1b, mapx_B, mapy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
base_B = cv2.remap(B1b, mapx_B, mapy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
for d0 in (HEAD_DX, ARM_DX, 0):
    msk = np.abs(D_full - d0) < 1e-3
    src = np.clip(xx - d0, 0, W - 1)
    base_C[msk] = C1b[yy[msk], src[msk]]; base_B[msk] = B1b[yy[msk], src[msk]]

# ---------------- compose right half --------------------------------------------------------------
R_C = base_C.copy(); R_B = base_B.copy()
R_C[TM_t] = T_C[TM_t]; R_B[TM_t] = T_B[TM_t]
R_C[AM_t] = A_C[AM_t]; R_B[AM_t] = A_B[AM_t]

# ---------------- mirror band ---------------------------------------------------------------------
sh48 = comp([48])
outer_t = np.full(H, np.nan)
for y in range(436, 1065):
    o = []
    if not np.isnan(Ao_t[y]): o.append(Ao_t[y] + 1)
    xs2 = np.nonzero(sh48[y, 950:1300])[0]
    if len(xs2):
        x = 950 + xs2.max() + 1
        while x < 1250 and np.abs(C0[y, x] - 201.5).max() > 12 and lab[y, x] not in (49, 60, 64, 1): x += 1
        o.append(x + 1 + ARM_DX)
    if o: outer_t[y] = max(o)
band = np.zeros((H, W), bool)
for y in range(436, 1065):
    if np.isnan(outer_t[y]): continue
    band[y, C:int(np.ceil(outer_t[y])) + 1] = True
cum = np.maximum.accumulate(TM_t | AM_t | (yy >= 640), axis=0)
band &= cum
for y in range(YS, 1065):
    band[y, :] &= AM_t[y]
band = dil(band, 1) & (xx >= C)
band_L = mirror(band)
r = C0[537:594, 862:948]
lr = np.zeros((H, W), bool)
lr[537:594, 862:948] = ((r[..., 0] - r[..., 1]) > 18) & (r[..., 0] > 110)
lr = dil(lr, 2)
red = cv2.remap(lr.astype(np.float32), mapx_T, mapy, cv2.INTER_LINEAR) > 0.05
red = dil(red, 1)
np.save(RP + 'gen/logo_t.npy', red)
R_Cn = cv2.inpaint(np.clip(R_C, 0, 255).astype(np.uint8), red.astype(np.uint8), 6, cv2.INPAINT_TELEA).astype(np.float32)
M_C = mirror(R_Cn); M_B = mirror(R_B)
din = cv2.distanceTransform(band_L.astype(np.uint8), cv2.DIST_L2, 3)
alpha = np.where(band_L, np.clip(din / 1.5, 0.45, 1.0), 0.0) * (xx < C)
# seam blend (rows YS-28..YS) in the torso interior on the left: fade the mirror out
seam = (yy >= YS - 28) & (yy < YS + 3) & (xx < C) & (xx > hipL[:, None] - 30) & ~mirror(AM_t)
t = np.clip((yy - (YS - 28)) / 27.0, 0, 1)
alpha = np.where(seam, alpha * (1 - t), alpha)
a3 = alpha[..., None]
out_C = R_C * (1 - a3) + M_C * a3
out_B = R_B * (1 - a3) + M_B * a3

# navel + piercing from the source, centred on C (source navel x 780 -> 800)
nm = np.zeros((H, W), np.uint8)
cv2.ellipse(nm, (780, 852), (17, 46), 0, 0, 360, 1, -1)
nmf = cv2.GaussianBlur(nm.astype(np.float32), (0, 0), 3.0)
nmf = shift(nmf, C - 780)[..., None]
out_C = out_C * (1 - nmf) + shift(C1, C - 780) * nmf
out_B = out_B * (1 - nmf) + shift(B1, C - 780) * nmf
np.save(RP + 'gen/s2_masks.npy', np.stack([TM_t, AM_t, band, band_L]))
np.save(RP + 'gen/s2_outer_t.npy', outer_t)
sv(out_C, RP + 'stage2_C.png'); sv(out_B, RP + 'stage2_B.png')
sv(R_C, RP + 'gen/stage2_RC.png'); sv(R_B, RP + 'gen/stage2_RB.png')
print('done')
