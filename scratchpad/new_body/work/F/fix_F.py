"""cand_F = cand_A + local repairs (no new image-model calls):
 1 neck: regenerate the background beside the neck (patch boxes) from the surrounding background level + grain
 2 short red hair strand tip: original strand tip + outline restored (no halo)
 3 hands: original hands/cuffs with their own crisp outline restored, halo around them replaced by background
 4 chest: two point-like highlights removed, mid-frequency pec shading softened (flat chest)
 5 thigh gap: inner outline edges smoothed (scalloped teeth removed)
"""
import sys, json, numpy as np, cv2
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/work/tools')
from fig import *
ND = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/'
O = load(ND + 'user_front_clothed_51489.png'); A = load(ND + 'test/cand_A.png')
out = A.copy()
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
info = {}

def bgtex(img):
    left = img[:, 8:150]; tiles = [left if i % 2 == 0 else left[:, ::-1] for i in range(13)]
    t = np.concatenate(tiles, axis=1)[:, :W]
    return t - cv2.GaussianBlur(t, (0, 0), 3)
TEX = bgtex(A)

def lowfill(img, valid, sig=(3, 6, 12, 24, 48, 96)):
    """per-channel low-pass of valid pixels, filled outward with growing sigma"""
    w = valid.astype(np.float32); res = np.zeros_like(img); have = np.zeros((H, W), np.float32)
    for s in sig:
        num = cv2.GaussianBlur(img * w[..., None], (0, 0), s); den = cv2.GaussianBlur(w, (0, 0), s)
        est = num / np.maximum(den[..., None], 1e-6)
        conf = np.clip(den / 0.25, 0, 1) * (1 - have)
        res += est * conf[..., None]; have += conf
        if have.min() > 0.999: break
    return res / np.maximum(have[..., None], 1e-6)

def bgfill(img, Z, fig, feather=0):
    valid = (~Z) & (~fig)
    L = lowfill(img, valid)
    new = L + TEX
    if feather:
        m = cv2.GaussianBlur(Z.astype(np.float32), (0, 0), feather); m[Z] = np.maximum(m[Z], 0)
        m = np.clip(m * 2, 0, 1) * (~fig)
    else:
        m = Z.astype(np.float32)
    return img * (1 - m[..., None]) + new * m[..., None]

figA = figure_mask(A); figO = figure_mask(O)
figA2 = ndi.binary_dilation(figA, iterations=2)

# ---- 2 short strand tip from the original (before the neck fill so the fill sees the final figure)
g_o = O.mean(2); r, gg, b = O[..., 0], O[..., 1], O[..., 2]
tipbox = (xx >= 648) & (xx < 712) & (yy >= 452) & (yy < 505)
strandO = tipbox & ndi.binary_dilation(figO, iterations=1)
tipm = cv2.GaussianBlur(ndi.binary_dilation(strandO, iterations=3).astype(np.float32), (0, 0), 1.0) * tipbox
out = out * (1 - tipm[..., None]) + O * tipm[..., None]
info['strand_tip_px'] = int((tipm > 0.5).sum())

# ---- 1 neck background
figN = figure_mask(out); figN2 = ndi.binary_dilation(figN, iterations=2)
rect = (xx >= 676) & (xx < 972) & (yy >= 428) & (yy < 552)
Zn = rect & ~figN2
out = bgfill(out, Zn, figN2)
# soften the rectangle's outer border into the untouched background
info['neck_bg_px'] = int(Zn.sum())

# ---- 3 hands: original pixels inside the original figure (+outline AA), halo ring -> background
L = (((xx - 368) * -0.57 + (yy - 1067) * 0.82) > 0) & (xx < 470) & (yy < 1320)
R = (((xx - 1269) * 0.59 + (yy - 1071) * 0.81) > 0) & (xx > 1195) & (yy < 1320)
handside = L | R
figO1 = ndi.binary_dilation(figO, iterations=1)
ring = handside & ndi.binary_dilation(figO, iterations=16) & ~figO1
# keep forearm continuity: don't touch the ring right at the cuff line (outline of forearm meets there)
figF = figure_mask(out)
ring &= ~(ndi.binary_dilation(figF & ~handside, iterations=3))
sL = (xx - 368) * -0.57 + (yy - 1067) * 0.82; sR = (xx - 1269) * 0.59 + (yy - 1071) * 0.81
ring &= ~((L & (sL < 24)) | (R & (sR < 24)))   # keep A's own outline where the forearm meets the cuff corners
out = bgfill(out, ring, figO1 & handside | (figF & ~handside))
hm = cv2.GaussianBlur((figO1 & handside).astype(np.float32), (0, 0), 0.7) * handside
hm[figO & handside] = 1
# black nail on the image-right hand's finger: dark, so figure_mask(O) leaves it out; add it explicitly
nb = (xx >= 1372) & (xx < 1416) & (yy >= 1218) & (yy < 1266)
nail = nb & (g_o < 90) & ~figO
lab_, n_ = ndi.label(nail)
touch = np.unique(lab_[ndi.binary_dilation(figO, iterations=1) & nail])
nail = np.isin(lab_, touch[touch > 0])
nail = ndi.binary_dilation(nail, iterations=3) & nb & ~(ndi.distance_transform_edt(~figO) > 14)
hm = np.maximum(hm, cv2.GaussianBlur(nail.astype(np.float32), (0, 0), 0.7) * nb)
hm[nail & ndi.binary_erosion(nail, iterations=1)] = 1
info['nail_px'] = int(nail.sum())
out = out * (1 - hm[..., None]) + O * hm[..., None]
info['hand_restored_px'] = int((hm > 0.5).sum()); info['hand_ring_px'] = int(ring.sum())

# ---- 4 chest
g = out.mean(2)
poly = np.array([(650, 600), (1020, 600), (1035, 700), (1030, 790), (995, 830), (680, 830), (640, 790), (632, 700)], np.int32)
P = np.zeros((H, W), np.uint8); cv2.fillPoly(P, [poly], 1)
fabric = P.astype(bool) & ndi.binary_erosion(g < 75, iterations=6)
fm = cv2.GaussianBlur(ndi.binary_erosion(fabric, iterations=12).astype(np.float32), (0, 0), 5)
low = cv2.GaussianBlur(out, (0, 0), 16); hi = out - cv2.GaussianBlur(out, (0, 0), 1.2)
mid = out - low - hi
# also remove isolated point highlights near the lower pec edge
pts = [(695, 743), (955, 742)]
spot = np.zeros((H, W), np.float32)
for px, py in pts: spot = np.maximum(spot, np.clip(1 - np.hypot(xx - px, yy - py) / 22, 0, 1) ** 0.7)
k = 0.40 * fm * (1 - spot) + 0.0 * spot  # keep 40% of the mid-frequency shading; 0% at the points
k = np.where(fabric, k, 1.0)
ch = low + mid * k[..., None] + hi
blendm = np.maximum(fm, spot * fabric)
out = out * (1 - blendm[..., None]) + ch * blendm[..., None]
info['chest_fabric_px'] = int(fabric.sum())

# ---- 5 thigh gap: smooth both inner outline edges
g = out.mean(2); sat = out.max(2) - out.min(2)
y0, y1 = 1342, 2262
rows = []
for y in range(y0, y1):
    bright = (g[y] > 95) & (sat[y] < 40)
    rs = [(a, b) for a, b in runs(bright[700:960], merge=1)]
    rs = [(a + 700, b + 700) for a, b in rs if b - a >= 2]
    c = rows[-1][4] if rows else 832
    left = [q for q in rs if q[1] <= c + 2]; right = [q for q in rs if q[0] >= c - 2]
    if not left or not right: rows.append(None); continue
    lo, li = max(left, key=lambda q: q[1]); ri, ro = min(right, key=lambda q: q[0])
    if li >= ri: rows.append(None); continue
    rows.append((lo, li, ri, ro, (li + ri) / 2))
ok = np.array([r_ is not None for r_ in rows])
info['gap_rows'] = int(ok.sum()); info['gap_rows_missing'] = int((~ok).sum())
arr = np.array([r_[:4] if r_ else (np.nan,) * 4 for r_ in rows], np.float64)
for j in range(4):
    col = arr[:, j]; idx = np.arange(len(col)); good = ~np.isnan(col)
    col = np.interp(idx, idx[good], col[good])
    col = ndi.median_filter(col, 17, mode='nearest'); col = ndi.gaussian_filter1d(col, 3, mode='nearest')
    arr[:, j] = col
gap_med = np.median(np.r_[[g[y0 + i, int(arr[i, 1]) + 2:int(arr[i, 2]) - 1].mean() for i in range(len(rows)) if arr[i, 2] - arr[i, 1] > 4]])
olc = np.median(np.concatenate([out[y0 + i, int(arr[i, 0]) + 1:int(arr[i, 1]) - 1] for i in range(0, len(rows), 3)]), axis=0)
info['gap_outline_rgb'] = olc.round().tolist()
bgc = np.median(np.concatenate([out[y0 + i, int(arr[i, 1]) + 2:int(arr[i, 2]) - 2] for i in range(0, len(rows), 3) if arr[i, 2] - arr[i, 1] > 6]), axis=0)
info['gap_bg_rgb'] = bgc.round().tolist()
newg = out.copy()
xs = np.arange(W, dtype=np.float64)
for i in range(len(rows)):
    y = y0 + i; lo, li, ri, ro = arr[i]
    if ri - li < 1: continue
    # coverage functions with 1px AA
    def cov(a, b): return np.clip(np.minimum(xs + 1, b) - np.maximum(xs, a), 0, 1)
    gapc = cov(li, ri); olL = cov(lo, li); olR = cov(ri, ro)
    span = (xs >= np.floor(lo) - 1) & (xs <= np.ceil(ro) + 1)
    row = out[y].astype(np.float64)
    # denim stays where neither outline nor gap covers
    rest = np.clip(1 - gapc - olL - olR, 0, 1)
    nr = row * rest[:, None] + olc[None] * (olL + olR)[:, None] + (bgc[None] + TEX[y]) * gapc[:, None]
    ramp = min(1.0, i / 8.0, (len(rows) - 1 - i) / 8.0)
    newg[y, span] = row[span] * (1 - ramp) + nr[span] * ramp
out = newg


# ---- 6 jaw/neck outline: the old head mask cut the jaw at y 462 (left) and left a 1-2 px outline (right)
g = out.mean(2); sat = out.max(2) - out.min(2)
OL = np.array([170, 170, 170], np.float32); DK = np.array([39, 17, 13], np.float32)
xsf = np.arange(W, dtype=np.float64)
def cov(a_, b_): return np.clip(np.minimum(xsf + 1, b_) - np.maximum(xsf, a_), 0, 1)
for y in range(457, 474):
    os_ = 753 + (y - 456) * (777 - 753) / 18.0
    row = out[y].astype(np.float64)
    skin_x = next(x for x in range(int(os_), 830) if sat[y, x] >= 25 and g[y, x] > 90)
    skin = out[y, skin_x + 2:skin_x + 8].mean(0)
    cO = cov(os_, os_ + 5); cD = cov(os_ + 5, os_ + 10); cS = cov(os_ + 10, skin_x)
    seg = (xsf >= np.floor(os_)) & (xsf < skin_x)
    new = row * (1 - cO - cD - cS)[:, None] + OL[None] * cO[:, None] + DK[None] * cD[:, None] + skin[None] * cS[:, None]
    # left edge AA: pixel at floor(os_) partly background already handled by cov
    out[y, seg] = new[seg]
xr = []
for y in range(455, 487):
    x = 880
    while x < 945 and not (g[y, x] < 30 and sat[y, x] < 15) and not (g[y, x] > 120 and sat[y, x] < 25): x += 1
    xr.append(x)
xr = ndi.median_filter(np.array(xr, np.float64), 5, mode='nearest')
for i, y in enumerate(range(455, 487)):
    c = cov(xr[i], xr[i] + 5.0)
    out[y] = out[y] * (1 - c[:, None]) + OL[None] * c[:, None]
info['jaw_rows_left'] = 17; info['jaw_rows_right'] = 32
# ---- 7 final: head interior (above the choker) byte-exact from the original, as in exact_restore.py
innerO = ndi.binary_erosion(figO, iterations=4)
hx = innerO & (yy < 455)
out[hx] = O[hx]
Image.fromarray(np.clip(out, 0, 255).round().astype(np.uint8)).save(ND + 'test/cand_F.png')
print(json.dumps(info))
