"""Stage 1 of the v14 second pass: square the front torso.
Right half of the upper body is placed square (midline -> C, sleeve/arm rigid ARM_DX), the left half of the upper body is
its mirror image (logo excluded), the head moves HEAD_DX (integer, pixels kept), the pelvis is de-rotated (button/fly -> C),
hair and background follow a smooth harmonic displacement field. Old hands and the old left forearm are erased (new
hands come in a later stage)."""
import numpy as np, cv2, sys, json
from PIL import Image
from scipy.sparse import lil_matrix, csr_matrix
from scipy.sparse.linalg import spsolve
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/repose2')
from geom import *
from seg2 import ld

RP = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/repose2/'
C0 = ld(RP + '../clothed_v14a.png')
B0 = ld(RP + '../repose/fr/bare_pre_freckles.png')
lab = np.load(RP + 'in/lab_C.npy')
Lum = C0.mean(2)

def sv(a, p): Image.fromarray(np.clip(np.round(a), 0, 255).astype(np.uint8)).save(p)

# ---------------- background plate (grain of the far background, tiled) --------------
def bg_plate():
    strip = C0[:, 20:320].copy()
    reps = int(np.ceil(W / 300)) + 1
    plate = np.concatenate([strip] * reps, 1)[:, :W]
    return plate
PLATE = bg_plate()

# ---------------- erase old hands and the old left forearm (below the hair tips) ----------
def comp(ids): return np.isin(lab, ids)
def dil(m, r): return cv2.dilate(m.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*r+1, 2*r+1))) > 0
yy, xx = np.mgrid[0:H, 0:W]

erase = np.zeros((H, W), bool)
# right hand: everything right of the leg (x>=1062) from the cuff line down
erase |= (xx >= 1062) & (yy >= 1040) & (yy <= 1350) & (xx <= 1200)
# left hand
erase |= (xx <= 557) & (yy >= 1038) & (yy <= 1350) & (xx >= 440)
# left forearm below the hair tips: comp 57 + its outline, rows >= 868
armL = dil(comp([57]), 7) & (yy >= 868) & (yy <= 1060) & (xx < 700)
# keep the torso/hip comps out of it
armL &= ~dil(comp([58]), 2)
erase |= armL
# but never erase non-background around the hips: restrict left erase to x < hip outline-4
Lh = pchip([860, 900, 940, 960, 980, 1000, 1020, 1040, 1060, 1080, 1100, 1140, 1180, 1220, 1400],
           [660, 645, 625, 618, 611, 607, 600, 592, 582, 577, 572, 564, 560, 560, 560])
Rh = pchip([860, 900, 940, 960, 980, 1000, 1020, 1040, 1060, 1080, 1100, 1140, 1180, 1220, 1400],
           [944, 963, 981, 990, 996, 1002, 1010, 1017, 1024, 1030, 1036, 1045, 1050, 1051, 1051])
hipL = np.array([Lh(y) for y in range(H)]); hipR = np.array([Rh(y) for y in range(H)])
erase &= ~((xx > hipL[:, None] - 5) & (xx < hipR[:, None] + 5) & (yy >= 860))
C1 = C0.copy(); B1 = B0.copy()
C1[erase] = PLATE[erase]; B1[erase] = PLATE[erase]
np.save(RP + 'gen/erase.npy', erase)

# ---------------- torso layer: right half warped ---------------------------------------------
mapx_T = np.zeros((H, W), np.float32); mapy_T = yy.astype(np.float32)
xt = np.arange(W, dtype=np.float64)
for y in range(H):
    if 430 <= y <= 1010:
        mapx_T[y] = row_map_right(y, xt)
    else:
        mapx_T[y] = xt
T_C = cv2.remap(C1, mapx_T, mapy_T, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
T_B = cv2.remap(B1, mapx_T, mapy_T, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)

# torso mask (source): torso 58 + shirt 48 + chest skin of 47 below the neck cut, right side, with outlines
NECK_CUT = 452
tm = comp([58, 48]) | (comp([47]) & (yy >= NECK_CUT))
# include the red trims enclosed by the shirt (collar/underbust/sleeve hems): ink-dilated closing
tm = cv2.morphologyEx(tm.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15, 15))) > 0
tm = dil(tm, 4) & ~dil(comp([52, 60, 64, 49, 1, 57]), 0)
tm &= (yy >= 436) & (yy <= 1010)
# the outline pixels shared with neighbours: keep pixels that are dark ink adjacent to tm
tm_src = tm
# map mask to target
TM_t = cv2.remap(tm_src.astype(np.float32), mapx_T, mapy_T, cv2.INTER_LINEAR) > 0.5
TM_t &= xx >= C - 2

# ---------------- base field (harmonic, target space, quarter resolution) --------------------
S = 4; h, w = H // S, W // S
val = np.full((h, w), np.nan)
ys4 = (np.arange(h) * S + S / 2); xs4 = (np.arange(w) * S + S / 2)
Y4, X4 = np.meshgrid(ys4, xs4, indexing='ij')
def smooth(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)
# head: rows <= 340 everything; face comp 19 + jaw wedge region
val[Y4 <= 340] = HEAD_DX
face_t = np.roll(dil(comp([19]), 6), HEAD_DX, axis=1)
face4 = cv2.resize(face_t.astype(np.uint8), (w, h), interpolation=cv2.INTER_NEAREST) > 0
val[face4] = HEAD_DX
# jaw wedge (black cast shadow under the right jaw): source polygon, kept with the head
wedge = np.zeros((H, W), np.uint8)
cv2.fillPoly(wedge, [np.array([[812, 398], [900, 345], [912, 352], [912, 392], [860, 430], [818, 432]], np.int32)], 1)
wedge_t = np.roll(wedge > 0, HEAD_DX, axis=1)
val[cv2.resize(wedge_t.astype(np.uint8), (w, h), interpolation=cv2.INTER_NEAREST) > 0] = HEAD_DX
# right side: arm zone rigid
Rt_row = np.array([Rt(y) for y in ys4])
right_zone = (X4 >= np.maximum(Rt_row[:, None] + 14, 0)) & (Y4 >= 560) & (Y4 <= 1075) & (X4 <= 1260)
right_zone |= (X4 >= 1000) & (Y4 >= 520) & (Y4 < 560) & (X4 <= 1260)
val[right_zone] = ARM_DX
# left side hair zone
dLy = lambda y: np.interp(y, [480, 560, 640, 720, 1100], [-60, -60, -50, -40, -40])
left_zone = (X4 <= (2 * C - Rt_row[:, None] - 14)) & (Y4 >= 560) & (Y4 <= 1075) & (X4 >= 330)
left_zone |= (X4 <= 600) & (Y4 >= 520) & (Y4 < 560) & (X4 >= 330)
val[left_zone] = dLy(Y4)[left_zone]
# legs and pelvis: rows >= 1100 inside the legs -> pelvis map / 0
for i, y in enumerate(ys4):
    if y >= YS - 30:
        lh, rh = Lh(y), Rh(y)
        inside = (xs4 >= lh - 3) & (xs4 <= rh + 3)
        if y <= 1200:
            xs_src = pelvis_map(y, xs4, lh, rh)
            d = xs4 - xs_src
        else:
            d = np.zeros_like(xs4)
        val[i, inside] = d[inside]
    if y >= 1240:
        val[i, :] = 0
# solve Laplace for the free cells (Neumann at the canvas border)
free = np.isnan(val)
idx = -np.ones((h, w), int); idx[free] = np.arange(free.sum())
n = free.sum(); A = lil_matrix((n, n)); b = np.zeros(n)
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
# exact values where constrained at full res: head rows, face, wedge, arm zone, legs
D_full[yy <= 336] = HEAD_DX
D_full[face_t | wedge_t] = HEAD_DX
np.save(RP + 'gen/D_base.npy', D_full)

mapx_B = (xx - D_full).astype(np.float32)
base_C = cv2.remap(C1, mapx_B, mapy_T, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
base_B = cv2.remap(B1, mapx_B, mapy_T, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
# exact integer copies where the field is an integer constant (no resampling softening)
for d0 in (HEAD_DX, ARM_DX, 0):
    msk = np.abs(D_full - d0) < 1e-3
    src = np.clip(xx - d0, 0, W - 1)
    base_C[msk] = C1[yy[msk], src[msk]]; base_B[msk] = B1[yy[msk], src[msk]]

# ---------------- compose right half ------------------------------------------------------------
R_C = base_C.copy(); R_B = base_B.copy()
R_C[TM_t] = T_C[TM_t]; R_B[TM_t] = T_B[TM_t]

# ---------------- mirror band -------------------------------------------------------------------
# right arm outer edge (source) from comp 52 extents; sleeve outer edge from shirt comp 48
arm52 = comp([52]); sh48 = comp([48])
outer_src = np.full(H, np.nan)
for y in range(436, 1062):
    xs = np.nonzero(arm52[y, 950:1300])[0]
    o = []
    if len(xs): o.append(950 + xs.max() + 5)
    xs2 = np.nonzero(sh48[y, 950:1300])[0]
    if len(xs2): o.append(950 + xs2.max() + 5)
    if o: outer_src[y] = max(o)
# sleeve red hem/trim extends past the white: use dark/red scan to the background
for y in range(436, 1062):
    if np.isnan(outer_src[y]): continue
    x = int(outer_src[y])
    while x < 1250 and np.abs(C0[y, x] - 201.5).max() > 12 and not (lab[y, x] in (49, 60, 64)): x += 1
    outer_src[y] = x + 1
outer_t = outer_src + ARM_DX
band = np.zeros((H, W), bool)
for y in range(436, 1062):
    if np.isnan(outer_t[y]): continue
    band[y, C:int(np.ceil(outer_t[y])) + 1] = True
# top boundary: only below the shirt top (torso mask) for the shirt rows; arm rows below 560 fully
top_ok = np.zeros((H, W), bool)
cum = np.maximum.accumulate(TM_t | (yy >= 600), axis=0)  # below first torso-mask pixel in each column
band &= cum
# rows of the pelvis: only the arm part (beyond the hip outline + 3)
for y in range(YS, 1062):
    band[y, :int(hipR[y]) + 4] = False
np.save(RP + 'gen/band_R.npy', band)

band_L = band[:, ::-1]
band_L = np.roll(band_L, 2 * C - (W - 1), axis=1)  # x -> 2C - x
def mirror_img(a):
    m = a[:, ::-1]
    return np.roll(m, 2 * C - (W - 1), axis=1)
# logo-free copy of the clothed right half for the mirror
R_Cn = R_C.copy()
lb = np.zeros((H, W), bool); lb[525:615, 860:1000] = True
red = lb & ((R_C[..., 0] - R_C[..., 1]) > 25)
red = dil(red, 2) & lb
R_Cn = cv2.inpaint(np.clip(R_C, 0, 255).astype(np.uint8), red.astype(np.uint8), 6, cv2.INPAINT_TELEA).astype(np.float32)
M_C = mirror_img(R_Cn); M_B = mirror_img(R_B)
# logo-free shirt for the mirrored copy: paint the logo area of the right half white-shirt first
logo_t = np.zeros((H, W), np.uint8)
cv2.rectangle(logo_t, (868, 528), (995, 612), 1, -1)
logo_t = logo_t > 0
np.save(RP + 'gen/logo_box_t.npy', logo_t)

out_C = R_C.copy(); out_B = R_B.copy()
# soft alpha at the band boundary (1.5 px)
dist_in = cv2.distanceTransform(band_L.astype(np.uint8), cv2.DIST_L2, 3)
dist_out = cv2.distanceTransform((~band_L).astype(np.uint8), cv2.DIST_L2, 3)
alpha = np.clip(0.5 + dist_in - dist_out * 0.0, 0, 1)
alpha[~band_L] = 0
alpha = np.where(band_L, np.clip(dist_in / 1.5, 0.5, 1), 0)
left = xx < C
a3 = (alpha * left)[..., None]
out_C = out_C * (1 - a3) + M_C * a3
out_B = out_B * (1 - a3) + M_B * a3

sv(out_C, RP + 'stage1_C.png'); sv(out_B, RP + 'stage1_B.png')
sv(R_C, RP + 'gen/stage1_RC.png')
np.save(RP + 'gen/TM_t.npy', TM_t)
json.dump({'note': 'stage1'}, open(RP + 'gen/stage1.json', 'w'))
print('done')
