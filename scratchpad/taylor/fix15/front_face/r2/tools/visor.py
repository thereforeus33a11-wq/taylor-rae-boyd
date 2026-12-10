"""Round 2: build a square-on visor layer from the r1 visor.
- segment the r1 visor (fill + its black outline) -> V1 footprint and an RGBA layer (alpha from the outer ink edge);
- take the image-right half (x >= 800) and mirror it about x = 800 -> symmetric ends, equal small side faces;
- compress each column vertically by S about the brim's bottom edge (top edge comes down; brim edge stays);
outputs (r2/work): v1_mask.png, v2_layer.png (RGBA, full-size), v2_mask.png
run from fix15/front_face."""
import numpy as np, cv2, sys
from PIL import Image
from scipy import ndimage as ndi

S = float(sys.argv[1]) if len(sys.argv) > 1 else 0.85
CX = 800
c = np.asarray(Image.open('clothed_v15face.png').convert('RGB')).astype(np.float32)
H, W = c.shape[:2]
R, G, B = c[..., 0], c[..., 1], c[..., 2]
lum = 0.299 * R + 0.587 * G + 0.114 * B
box = np.zeros((H, W), bool); box[95:240, 640:940] = True
red = (R > 140) & (G < 95) & (B < 95) & (R > 1.9 * G)
mar = (R > 60) & (R > 1.6 * G) & (G < 80) & (B < 90) & (R > B)
col = (red | mar) & box
col = ndi.binary_opening(col, np.ones((2, 2)))
lab, n = ndi.label(col)
sz = ndi.sum(col, lab, range(1, n + 1))
col = lab == (np.argmax(sz) + 1)
fill = ndi.binary_fill_holes(ndi.binary_closing(col, np.ones((7, 7)), iterations=1))
# ink belongs to the visor if it is dark and within 6 px of the fill
near = ndi.binary_dilation(fill, np.ones((3, 3)), iterations=6) & box
ink = near & (lum < 95) & ~fill
# drop ink that is part of hair strands leaving the visor: keep only ink pixels whose distance to the fill <= 5
dist_fill = ndi.distance_transform_edt(~fill)
ink &= dist_fill <= 5.5
core = ndi.binary_fill_holes(fill | ink)
yy_, xx_ = np.mgrid[-2:3, -2:3]; disc = (xx_**2 + yy_**2) <= 4.5
core = ndi.binary_opening(core, disc) | fill
# alpha: 1 in core interior; at the outer rim of the ink, alpha from darkness vs local hair
hair_bg = cv2.medianBlur(np.where(core, 0, lum).astype(np.uint8), 1).astype(np.float32)
ring = ndi.binary_dilation(core, np.ones((3, 3)), iterations=2) & ~core
# local hair luminance: mean of non-core, non-dark pixels in an 11px window
dco = ndi.distance_transform_edt(~core)
hm = (~core) & (lum > 90) & (dco >= 3) & (dco <= 8)
num = cv2.boxFilter((lum * hm).astype(np.float32), -1, (15, 15), normalize=False)
den = cv2.boxFilter(hm.astype(np.float32), -1, (15, 15), normalize=False)
hl = num / np.maximum(den, 1)
ink_l = 25.0
alpha = core.astype(np.float32)
# soften the outer one-pixel band of the core using darkness (partial coverage pixels)
edge = core & ~ndi.binary_erosion(core, np.ones((3, 3)))
a_edge = np.clip((hl - lum) / np.maximum(hl - ink_l, 1), 0, 1)
alpha[edge] = np.maximum(a_edge[edge], 0.0)
alpha[ring] = np.clip(a_edge[ring], 0, 1) * (lum[ring] < hl[ring] - 25)
# colour of the layer: core keeps its colour; partial pixels are pure ink
layer = np.zeros((H, W, 4), np.float32)
layer[..., :3] = c
partial = (alpha > 0) & (alpha < 1) & (ring | edge)
layer[partial, :3] = ink_l
layer[..., 3] = alpha
v1 = alpha > 0
Image.fromarray((v1 * 255).astype(np.uint8)).save('r2/work/v1_mask.png')
L1 = layer.copy(); L1[..., 3] *= 255
Image.fromarray(np.clip(L1, 0, 255).astype(np.uint8), 'RGBA').save('r2/work/v1_layer.png')

# mirror right half (premultiplied)
layer[..., :3] *= layer[..., 3:4]
m = layer.copy()
xs = np.arange(W)
for x in range(0, CX):
    xm = 2 * CX - x
    if xm < W: m[:, x] = layer[:, xm]
# vertical compression about the bottom edge, per column
am = m[..., 3] > 0.02
out = np.zeros_like(m)
for x in range(600, 1000):
    ys = np.where(am[:, x])[0]
    if len(ys) == 0: continue
    yb = ys.max() + 0.5
    yt = ys.min() - 0.5
    h = yb - yt
    d = (1 - S) * h
    yp = yb - 0.55 * h            # protected lower part (divider + brim) keeps scale 1
    # output knots -> source knots
    o_k = [yt + d, yt + d + 5, yp, yb]
    s_k = [yt, yt + 5, yp, yb]
    yy = np.arange(int(np.floor(yt + d)) - 1, int(np.ceil(yb)) + 1)
    src = np.interp(yy + 0.5, o_k, s_k) - 0.5
    src[(yy + 0.5) < o_k[0]] = -10
    for ch in range(4):
        colv = m[:, x, ch]
        out[yy, x, ch] = np.interp(src, np.arange(H), colv, left=0, right=0)
out[..., :3] /= np.maximum(out[..., 3:4], 1e-3)
out[out[..., 3] < 0.02] = 0
np.save('r2/work/v2_layer.npy', out)
L2 = out.copy(); L2[..., 3] *= 255
Image.fromarray(np.clip(np.round(L2), 0, 255).astype(np.uint8), 'RGBA').save('r2/work/v2_layer.png')
Image.fromarray(((out[..., 3] > 0.02) * 255).astype(np.uint8)).save('r2/work/v2_mask.png')
ys, xs2 = np.where(out[..., 3] > 0.5)
print('v1 bbox', np.where(v1)[1].min(), np.where(v1)[1].max(), np.where(v1)[0].min(), np.where(v1)[0].max(), 'area', v1.sum())
print('v2 bbox', xs2.min(), xs2.max(), ys.min(), ys.max(), 'area', (out[..., 3] > 0.5).sum())
