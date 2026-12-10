"""Composite the new head layer into a v14 front image.
python composite.py v14.png head_layer_full.png out.png [mask_out.png]
- R = region above the boundary polyline (v14 line centres: shoulder tops, hair-bottom line over the trapezius,
  neck sides, collarbone line and sternal notch). The polyline is mirror-symmetric about x = 800 like v14's neck.
- Inside R: the new layer; its background is matched to v14's level, and v14's own background pixels are kept where
  neither the old nor the new head covers them.
- 4 px band above the boundary: v14's boundary ink line is re-matted over the new content (old content removed),
  except where an old line arrives from above (those stubs are dropped).
- The new neck shadow is toned to v14's neck shadow so the joins inside the shadow are invisible.
- Left collar corner: v14 had old hair remnants over the trim top; it is replaced by the mirror of v14's clean right
  corner (v14's neck/collar is an exact mirror about x = 800 below y = 468).
- Outside R (and outside the corner patch): v14 pixels, untouched."""
import sys, numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi

v14p, headp, outp = sys.argv[1:4]
V0 = np.asarray(Image.open(v14p).convert('RGB')).astype(np.float32)
H = np.asarray(Image.open(headp).convert('RGB')).astype(np.float32)
Hh, Ww = V0.shape[:2]

RIGHT = [(800, 484), (808, 489), (815, 487), (835, 479.5), (855, 473.5), (860, 466), (866, 455), (872, 446),
         (880, 446), (890, 447.5), (900, 447.5), (912, 446.5), (925, 445), (935, 443), (948, 441.5), (955, 440),
         (970, 438.5), (985, 439), (1000, 441.5), (1015, 447), (1025, 455), (1033, 470), (1150, 470)]
LEFT = [(1600 - x, y) for x, y in RIGHT[1:]][::-1]
BOUND = LEFT + RIGHT          # left to right
poly = [(450, 0)] + BOUND + [(1150, 0)]

# --- corner patch: mirror v14's clean right collar corner onto the left one (rows 438..470, x 640..700)
V = V0.copy()
CY0, CY1, CX0, CX1 = 438, 471, 638, 702
V[CY0:CY1, CX0:CX1] = V0[CY0:CY1, 1600 - CX1 + 1:1600 - CX0 + 1][:, ::-1]

# --- R coverage (anti-aliased polygon)
S = 8
big = np.zeros((480 * S, 700 * S), np.uint8)
pts = np.array([[(x - 450) * S + S // 2, y * S + S // 2] for x, y in poly], np.int32)
cv2.fillPoly(big, [pts], 255, lineType=cv2.LINE_8)
cov = cv2.resize(big.astype(np.float32) / 255, (700, 480), interpolation=cv2.INTER_AREA)
R = np.zeros((Hh, Ww), np.float32); R[0:480, 450:1150] = cov
Rin = R > 0.5

# --- new layer: matte against its own background, background shifted to v14's level
bgH = np.median(H[10:300, 460:560].reshape(-1, 3), 0)
bgV = np.median(V[10:300, 460:560].reshape(-1, 3), 0)
alpha = np.clip((np.abs(H - bgH).max(2) - 5) / 30.0, 0, 1)
# background texture: v14's own pixel where v14 is background, else a random v14 background sample
dV = np.abs(V - bgV).max(2)
oldfg = (dV > 8) & Rin
zone = cv2.dilate(oldfg.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))) > 0
oldhalo = zone & Rin & (dV > 3)          # faint halo of the old head outline
v14bg = ~(oldfg | oldhalo)
pool = V[10:300, 460:560].reshape(-1, 3)
pool = pool[np.abs(pool - bgV).max(1) <= 3]
rng = np.random.default_rng(15)
BGS = pool[rng.integers(0, len(pool), size=(Hh, Ww))]
BGS = np.where(v14bg[..., None], V, BGS)
NEW = alpha[..., None] * H + (1 - alpha)[..., None] * BGS

# --- neck-shadow tone match
lumH = H.mean(2)
nk = np.zeros((Hh, Ww), bool); nk[400:492, 690:910] = True
skin = nk & (H[..., 0] - H[..., 1] > 45) & (lumH > 95) & (lumH < 175)
newsh = np.median(H[skin].reshape(-1, 3), 0)
vref = np.concatenate([V0[449:456, 676:712].reshape(-1, 3), V0[449:456, 888:924].reshape(-1, 3)])
vsh = np.median(vref[(vref[:, 0] - vref[:, 1] > 45)], 0)
dist_c = np.sqrt(((H - newsh) ** 2).sum(2))
wsh = np.clip(1 - dist_c / 45.0, 0, 1) * nk
wsh = cv2.GaussianBlur(wsh.astype(np.float32), (0, 0), 1.0)
NEW = NEW + wsh[..., None] * (vsh - newsh)
print('neck shadow new', newsh, '-> v14', vsh)

# --- re-matte v14 ink lines in a band just above the boundary
dist = ndi.distance_transform_edt(Rin)
band = Rin & (dist <= 2.5)
ref = Rin & (dist > 5.0) & (dist <= 9.0)
_, inds = ndi.distance_transform_edt(~ref, return_indices=True)
C_old = V[inds[0], inds[1]]
K = np.array([22, 12, 10], np.float32)
num = ((C_old - V) * (C_old - K)).sum(2); den = ((C_old - K) ** 2).sum(2) + 1e-3
a = np.clip(num / den, 0, 1)
a *= (V.mean(2) < C_old.mean(2) - 15)
# drop old lines that arrive at the boundary from above (they belong to the old head)
oldink = (V.mean(2) < 100) & Rin & (dist > 4.5)
lab, n = ndi.label(oldink | ((V.mean(2) < 100) & band))
far_labels = np.unique(lab[oldink & (dist > 6)])
stub = np.isin(lab, far_labels[far_labels > 0]) & band
stub = cv2.dilate(stub.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
a[~band] = 0
a[stub & (dist > 1.5)] = 0
OUTR = a[..., None] * K + (1 - a[..., None]) * NEW

# --- keep v14 background where neither head covers
newfg = alpha > 0.02
U = cv2.dilate((oldfg | oldhalo | newfg).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
Rw = R * U
out = Rw[..., None] * OUTR + (1 - Rw[..., None]) * V
out = np.clip(np.round(out), 0, 255).astype(np.uint8)
Image.fromarray(out).save(outp)
if len(sys.argv) > 4:
    Image.fromarray((Rw * 255).astype(np.uint8)).save(sys.argv[4])
chg = np.abs(out.astype(int) - V0.astype(int)).sum(2) > 0
ys, xs = np.where(chg)
print('changed px', int(chg.sum()), 'bbox', xs.min(), xs.max(), ys.min(), ys.max())
