"""Bare head prep (run from fix15/front_face):
1. start from the r2 clothed head (r2/work/cfill_s0.png);
2. relight the visor's cast shadow band under the brim (flat khaki hair / dark skin with a hard lower edge) to the lit
   hair / lit skin colours by a per-class multiplicative ratio, keeping every strand line and the fringe shapes;
3. paint the new visor footprint (V2, grown 2 px) magenta for a hair fill.
outputs: r2/work/b_relit.png, r2/work/hole_b.npy, r2/in/b_hole_1536.png"""
import numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi

c = np.asarray(Image.open('r2/work/cfill_s0.png').convert('RGB')).astype(np.float32)
H, W = c.shape[:2]
L = np.load('r2/work/v2_layer.npy')
v2 = L[..., 3] > 0.02
# brim bottom per column
yb = np.full(W, -1)
for x in range(640, 960):
    ys = np.where(v2[:, x])[0]
    if len(ys): yb[x] = ys.max()
R, G, B = c[..., 0], c[..., 1], c[..., 2]
lum = 0.299 * R + 0.587 * G + 0.114 * B
SH_H = np.array([175, 144, 114.]); SH_S = np.array([173, 99, 76.])
LIT_H = np.array([232, 213, 180.]); LIT_S = np.array([222, 155, 130.])
dh = np.linalg.norm(c - SH_H, axis=2); ds = np.linalg.norm(c - SH_S, axis=2)
band = np.zeros((H, W), bool)
Y = np.arange(H)[:, None]
for x in range(650, 950):
    if yb[x] < 0: continue
    band[yb[x] + 1: yb[x] + 42, x] = True
shadow = ((dh < 14) | (ds < 14)) & band
# keep only components touching the brim (within 6 px below its edge)
lab, n = ndi.label(shadow)
touch = np.zeros((H, W), bool)
for x in range(650, 950):
    if yb[x] >= 0: touch[yb[x] + 1: yb[x] + 7, x] = True
keep = np.unique(lab[touch & shadow]); keep = keep[keep > 0]
shadow = np.isin(lab, keep)
# include ink lines and AA inside the shadow area (closing), stay in band
sh_c = ndi.binary_closing(shadow, np.ones((5, 5))) & band
sh_c = ndi.binary_fill_holes(sh_c) & band
ring = ndi.binary_dilation(sh_c, np.ones((3, 3)), iterations=2) & ~sh_c & band
w_skin = np.clip((0.82 - G / np.maximum(R, 1)) / (0.82 - 0.57), 0, 1)[..., None]
# per-column lit references: the first non-shadow hair / skin pixel below the shadow area in that column
gr = G / np.maximum(R, 1)
isskin = (gr < 0.72) & (lum > 120) & (lum < 200)
ishair = (gr > 0.86) & (lum > 195) & (lum < 235)
blocked = ndi.binary_dilation(sh_c, np.ones((3, 3)), iterations=3)
def field(cls, default, sig=7.0):
    """smooth colour field from known lit pixels of a class (normalized convolution), grown until it covers the band."""
    known = cls & ~blocked & ndi.binary_dilation(band, np.ones((3, 3)), iterations=20)
    wts = known.astype(np.float32)
    num = np.stack([cv2.GaussianBlur(c[..., ch] * wts, (0, 0), sig) for ch in range(3)], -1)
    den = cv2.GaussianBlur(wts, (0, 0), sig)[..., None]
    f = num / np.maximum(den, 1e-6)
    for s2 in (14.0, 28.0):
        num2 = np.stack([cv2.GaussianBlur(c[..., ch] * wts, (0, 0), s2) for ch in range(3)], -1)
        den2 = cv2.GaussianBlur(wts, (0, 0), s2)[..., None]
        f2 = num2 / np.maximum(den2, 1e-6)
        f = np.where(den > 0.02, f, f2); den = np.maximum(den, den2)
    f[den[..., 0] < 1e-4] = default
    return f
fS = field(isskin, LIT_S); fH = field(ishair, LIT_H)
print('skin ref in band', np.percentile(fS[sh_c], [5, 50, 95], axis=0).round())
kS = fS / SH_S; kH = fH / SH_H
k = kH * (1 - w_skin) + kS * w_skin
lit_ref = fH * (1 - w_skin) + fS * w_skin
out = c.copy()
out[sh_c] = np.minimum(c[sh_c] * k[sh_c], 255)
rr = ring & (lum > 90)
out[rr] = np.maximum(c[rr], np.minimum(c[rr] * k[rr], lit_ref[rr]))
Image.fromarray(np.clip(np.round(out), 0, 255).astype(np.uint8)).save('r2/work/b_relit.png')
np.save('r2/work/b_shadowmask.npy', sh_c | rr)
hole = ndi.binary_dilation(v2, np.ones((3, 3)), iterations=2)
np.save('r2/work/hole_b.npy', hole)
m = out.copy(); m[hole] = (255, 0, 255)
X0, Y0, X1, Y1 = 560, 0, 1040, 480
Image.fromarray(np.clip(np.round(m), 0, 255).astype(np.uint8)).crop((X0, Y0, X1, Y1)).resize((1536, 1536), Image.LANCZOS).save('r2/in/b_hole_1536.png')
print('shadow px', sh_c.sum(), 'ring', rr.sum(), 'hole', hole.sum())
