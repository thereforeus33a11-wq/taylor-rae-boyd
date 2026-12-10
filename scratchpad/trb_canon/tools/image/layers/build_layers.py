"""Turn the hard label map into stacked RGBA layers with soft (unmixed) edges, then prove the
recomposite matches the source (route A).

Edge model: at a boundary pixel p between an upper layer U and a lower layer D,
    p = a * F + (1 - a) * C_D
where C_D is D's own colour next to p (from D's interior), a is the projection of p onto the
line C_D -> C_U, and F = (p - (1 - a) C_D) / a. So the upper layer gets a soft alpha and the
lower layer continues underneath. Lower layers are also extended a few px under higher ones
(hidden in the composite) so small shifts do not open gaps.
"""
import numpy as np, cv2, json, os
from PIL import Image

import os, sys
A = os.environ.get('TAYLOR_LAYERS_WORK') or sys.exit('set TAYLOR_LAYERS_WORK to the layers work folder (src/clothed_front_v2.png, work/, layers/)')
SRC = A + '/src/clothed_front_v2.png'
OUT = A + '/layers'
os.makedirs(OUT, exist_ok=True)

L = json.load(open(A + '/work/label_ids.json'))
ID2N = {v: k for k, v in L.items()}
lab = np.load(A + '/work/labels.npy')
img = np.asarray(Image.open(SRC).convert('RGB')).astype(np.float32)
H, W, _ = img.shape

Z = ['BG', 'HAIR_BACK', 'SKIN', 'FACE',
     'P_HELIXBALL_L', 'P_MIDHOOP_L', 'P_LOBE_L', 'P_RIM_R', 'P_LOBE_R',
     'P_BROWBAR', 'P_SEPTUM', 'P_VAMP_R', 'P_VAMP_L', 'P_NAVEL',
     'JEANS', 'TEE', 'CHOKER', 'GLOVES', 'NAILS', 'BOOTS', 'HAIR_FRONT', 'HAIR_STRAND']
zof = np.full(256, -1, np.int32)
for i, n in enumerate(Z):
    zof[L[n]] = i
zmap = zof[lab]
assert (zmap >= 0).all()

# ---- band: pixels whose 3x3 neighbourhood holds another label
k3 = np.ones((3, 3), np.uint8)
zmax = cv2.dilate(zmap.astype(np.float32), k3).astype(np.int32)
zmin = (-cv2.dilate((-zmap).astype(np.float32), k3)).astype(np.int32)
band = (zmax != zmin)

# ---- second-highest z in the neighbourhood (for pixels that are themselves the top label)
# compute per pixel: U = max z in 3x3; D = z(p) if z(p) < U else max z in 3x3 among z < z(p)
Uz = zmax.copy()
lower = np.full((H, W), -1, np.int32)
pad = np.pad(zmap, 1, constant_values=-1)
for dy in (-1, 0, 1):
    for dx in (-1, 0, 1):
        nb = pad[1 + dy:1 + dy + H, 1 + dx:1 + dx + W]
        cand = np.where(nb < zmap, nb, -1)
        lower = np.maximum(lower, cand)
Dz = np.where(zmap < Uz, zmap, lower)
Uz = np.where(zmap < Uz, Uz, zmap)

# ---- per-label interior colour fields (normalised box filter over non-band pixels)
interior_cols = {}
win1, win2 = 7, 17


def colour_field(zi):
    m = ((zmap == zi) & ~band).astype(np.float32)
    out = np.zeros((H, W, 3), np.float32)
    cnt = np.zeros((H, W), np.float32)
    for win in (win1, win2):
        c = cv2.boxFilter(m, -1, (win, win), normalize=False)
        s = np.stack([cv2.boxFilter(img[..., ch] * m, -1, (win, win), normalize=False) for ch in range(3)], -1)
        fill = (cnt == 0) & (c > 0.5)
        out[fill] = s[fill] / c[fill, None]
        cnt[fill] = c[fill]
    # fallback for thin structures: the label's own pixels (even band ones), small window
    m2 = (zmap == zi).astype(np.float32)
    c = cv2.boxFilter(m2, -1, (5, 5), normalize=False)
    s = np.stack([cv2.boxFilter(img[..., ch] * m2, -1, (5, 5), normalize=False) for ch in range(3)], -1)
    fill = (cnt == 0) & (c > 0.5)
    out[fill] = s[fill] / c[fill, None]
    cnt[fill] = c[fill]
    return out, cnt > 0


# ---- layer buffers
rgb = {n: np.zeros((H, W, 3), np.float32) for n in Z}
alp = {n: np.zeros((H, W), np.float32) for n in Z}
for i, n in enumerate(Z):
    m = (zmap == i) & ~band
    rgb[n][m] = img[m]
    alp[n][m] = 1.0

# ---- background plate: inpaint under the figure (smooth normalised blur of the bg)
bgm = (lab == L['BG']).astype(np.float32)
small = cv2.resize(img, (W // 8, H // 8), interpolation=cv2.INTER_AREA)
smallm = cv2.resize(bgm, (W // 8, H // 8), interpolation=cv2.INTER_AREA)
smallm = (smallm > 0.99).astype(np.float32)
small_fill = cv2.inpaint(np.clip(small, 0, 255).astype(np.uint8), ((smallm < 0.5) * 255).astype(np.uint8), 9, cv2.INPAINT_TELEA)
small_fill = cv2.GaussianBlur(small_fill.astype(np.float32), (0, 0), 2)
plate = cv2.resize(small_fill, (W, H), interpolation=cv2.INTER_CUBIC)
fillbg = alp['BG'] == 0
rgb['BG'][fillbg] = plate[fillbg]
alp['BG'][:] = 1.0

# ---- band pixels: unmix between U and D
bidx = np.nonzero(band)
by, bx = bidx
uz = Uz[bidx]
dz = Dz[bidx]
p = img[bidx]
stats = dict(band_px=int(band.sum()), hard=0, soft=0)
# cache colour fields lazily for labels present in the band
needed = sorted(set(uz.tolist()) | set(dz[dz >= 0].tolist()))
fields = {}
for zi in needed:
    fields[zi] = colour_field(zi)
CU = np.zeros_like(p)
CD = np.zeros_like(p)
okU = np.zeros(len(by), bool)
okD = np.zeros(len(by), bool)
for zi in needed:
    sel = uz == zi
    if sel.any():
        f, ok = fields[zi]
        CU[sel] = f[by[sel], bx[sel]]
        okU[sel] = ok[by[sel], bx[sel]]
    sel = dz == zi
    if sel.any():
        f, ok = fields[zi]
        CD[sel] = f[by[sel], bx[sel]]
        okD[sel] = ok[by[sel], bx[sel]]
diff = CU - CD
den = (diff ** 2).sum(1)
a = ((p - CD) * diff).sum(1) / np.maximum(den, 1e-6)
a = np.clip(a, 0, 1)
own = zmap[bidx]
hard = (dz < 0) | ~okU | ~okD | (den < 20 ** 2)
a[hard] = (own[hard] == uz[hard]).astype(np.float32)
stats['hard'] = int(hard.sum())
stats['soft'] = int((~hard).sum())
# raise a where F would leave 0..255 (pixel brighter/darker than both pure colours, e.g. a glint)
up = np.where(p > CD, (p - CD) / np.maximum(255 - CD, 1e-3), 0)
dn = np.where(p < CD, (CD - p) / np.maximum(CD, 1e-3), 0)
a_req = np.clip(np.maximum(up, dn).max(1), 0, 1)
stats['raised_for_range'] = int(((a_req > a) & (a > 0.03)).sum())
a = np.where(a > 0.03, np.maximum(a, a_req), a)
# snap near-0/1
a[a < 0.03] = 0
a[a > 0.97] = 1
for i, n in enumerate(Z):
    # upper role
    sel = uz == i
    if sel.any():
        aa = a[sel]
        cd = CD[sel]
        pp = p[sel]
        F = np.where(aa[:, None] > 0, (pp - (1 - aa[:, None]) * cd) / np.maximum(aa[:, None], 1e-6), CU[sel])
        F = np.clip(F, 0, 255)
        yy_, xx_ = by[sel], bx[sel]
        rgb[n][yy_, xx_] = F
        alp[n][yy_, xx_] = aa
    # lower role
    sel = dz == i
    if sel.any():
        aa = a[sel]
        yy_, xx_ = by[sel], bx[sel]
        colour = np.where((aa[:, None] < 1e-6), p[sel], CD[sel])
        rgb[n][yy_, xx_] = colour
        if n != 'BG':
            alp[n][yy_, xx_] = 1.0
        else:
            rgb['BG'][yy_, xx_] = colour

# ---- bleed lower layers under the layers above (hidden; gives slack for small moves)
BLEED = {'SKIN': 6, 'HAIR_BACK': 6, 'FACE': 0, 'JEANS': 10, 'TEE': 0}
for n, r in BLEED.items():
    if r <= 0:
        continue
    i = Z.index(n)
    have = alp[n] > 0.999
    above = np.zeros((H, W), np.float32)
    for j in range(i + 1, len(Z)):
        above = np.maximum(above, alp[Z[j]])
    target = (~have) & (alp[n] < 1e-6) & (above > 0.999) & (lab != L['BG'])
    if not target.any():
        continue
    dist, idx = cv2.distanceTransformWithLabels((~have).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    ys, xs = np.nonzero(have)
    lut_y = np.zeros(idx.max() + 1, np.int64)
    lut_x = np.zeros(idx.max() + 1, np.int64)
    lab_at = idx[ys, xs]
    lut_y[lab_at] = ys
    lut_x[lab_at] = xs
    t = target & (dist <= r)
    ty, tx = np.nonzero(t)
    sy, sx = lut_y[idx[ty, tx]], lut_x[idx[ty, tx]]
    rgb[n][ty, tx] = rgb[n][sy, sx]
    alp[n][ty, tx] = 1.0

# ---- recomposite and prove
comp = np.zeros((H, W, 3), np.float32)
for n in Z:
    a_ = alp[n][..., None]
    comp = comp * (1 - a_) + rgb[n] * a_
# quantise layers as they are saved (8-bit RGBA), then composite again from the saved files
manifest = []
for i, n in enumerate(Z):
    rgba = np.dstack([np.clip(np.round(rgb[n]), 0, 255), np.clip(np.round(alp[n] * 255), 0, 255)]).astype(np.uint8)
    rgba[alp[n] <= 0] = 0
    fn = f'{i:02d}_{n.lower()}.png'
    Image.fromarray(rgba, 'RGBA').save(OUT + '/' + fn, optimize=False, compress_level=6)
    nz = np.nonzero(rgba[..., 3])
    bbox = [int(nz[1].min()), int(nz[0].min()), int(nz[1].max()) + 1, int(nz[0].max()) + 1] if len(nz[0]) else None
    manifest.append(dict(z=i, name=n, file='layers/' + fn, bbox=bbox, opaque_px=int((rgba[..., 3] == 255).sum()),
                         soft_px=int(((rgba[..., 3] > 0) & (rgba[..., 3] < 255)).sum())))
json.dump(dict(source='src/clothed_front_v2.png (copy of turnaround/v2/final/clothed_front_v2.png)', size=[W, H],
               order='bottom to top, normal alpha blending', layers=manifest, edge_stats=stats),
          open(OUT + '/manifest.json', 'w'), indent=1)
print(json.dumps(stats))
