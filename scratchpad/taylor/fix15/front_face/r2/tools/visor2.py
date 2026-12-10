"""Round 2: a square-on visor built from the r1 visor (run from fix15/front_face).
1. segment the r1 visor's coloured interior I1 (red + maroon, divider line included) and its full footprint V1 (with outline);
2. mirror the image-right half (x >= 800) about x = 800: both ends identical, equal small maroon side faces;
3. compress each column about the brim edge: the top 5 px move down by (1-S)*h, the lower 55% (divider + brim) is kept,
   the flat red band between is squeezed;
4. re-stroke the silhouette with a clean anti-aliased brush line (8x supersampled; top edge ~TOPW px, brim edge ~BOTW px).
outputs in r2/work: v1_mask.png (r1 footprint), v2_layer.npy/png (RGBA float), v2_mask.png (new footprint)."""
import numpy as np, cv2, sys
from PIL import Image
from scipy import ndimage as ndi

S = float(sys.argv[1]) if len(sys.argv) > 1 else 0.85
TOPW, BOTW, ENDW = 2.5, 3.4, 2.6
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
I1 = ndi.binary_fill_holes(ndi.binary_closing(col, np.ones((5, 5))))
# r1 footprint with outline: interior + dark pixels within 5 px, protrusions (strand stubs) opened away
near = ndi.binary_dilation(I1, np.ones((3, 3)), iterations=5) & box
ink = near & (lum < 95)
yy_, xx_ = np.mgrid[-2:3, -2:3]; disc = (xx_ ** 2 + yy_ ** 2) <= 4.5
V1 = ndi.binary_opening(ndi.binary_fill_holes(I1 | ink), disc) | I1
# include the anti-aliased outer pixel
V1 = ndi.binary_dilation(V1, np.ones((3, 3))) & ((lum < 200) | V1)
Image.fromarray((V1 * 255).astype(np.uint8)).save('r2/work/v1_mask.png')

# interior colour, extended 3 px outward from a 1 px-eroded core (removes old ink AA from the rim)
core = ndi.binary_erosion(I1, np.ones((3, 3)))
dist, (iy, ix) = ndi.distance_transform_edt(~core, return_indices=True)
colx = c[iy, ix]
lay = np.zeros((H, W, 4), np.float32)
lay[..., :3] = colx
lay[..., 3] = I1.astype(np.float32)
# mirror
m = lay.copy()
for x in range(0, CX):
    m[:, x] = lay[:, 2 * CX - x]
# column compression (alpha interpolated, colour nearest-ish via interp of the extended colour)
out = np.zeros_like(m)
am = m[..., 3] > 0.5
cols = range(600, 1000)
for x in cols:
    ys = np.where(am[:, x])[0]
    if len(ys) == 0:
        continue
    yt, yb = ys.min() - 0.5, ys.max() + 0.5
    h = yb - yt
    d = (1 - S) * h
    yp = yb - 0.55 * h
    o_k = [yt + d, yt + d + 5, yp, yb]
    s_k = [yt, yt + 5, yp, yb]
    yy = np.arange(max(int(np.floor(yt + d)) - 4, 0), min(int(np.ceil(yb)) + 4, H))
    src = np.interp(yy + 0.5, o_k, s_k, left=-1e9, right=1e9) - 0.5
    src = np.where(src < -1e8, yy - d * 0 + 0.0 - 100, src)  # above the new top: outside
    a_col = np.interp(src, np.arange(H), m[:, x, 3], left=0, right=0)
    a_col[(yy + 0.5) < o_k[0] - 0.5] = 0
    a_col[(yy + 0.5) > yb + 0.5] = 0
    out[yy, x, 3] = a_col
    for ch in range(3):
        srcc = np.clip(src, yt + 1, yb - 1)
        out[yy, x, ch] = np.interp(srcc, np.arange(H), m[:, x, ch])
I2 = out[..., 3]
# supersampled clean silhouette and stroke
SS = 8
x0, x1, y0, y1 = 640, 960, 100, 240
sub = I2[y0:y1, x0:x1]
big = cv2.resize(sub, ((x1 - x0) * SS, (y1 - y0) * SS), interpolation=cv2.INTER_LINEAR)
big = cv2.GaussianBlur(big, (0, 0), SS * 0.6)
inside = big > 0.5
def _disc(r):
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]; return ((xx ** 2 + yy ** 2) <= r * r).astype(np.uint8)
inside = cv2.morphologyEx(inside.astype(np.uint8), cv2.MORPH_OPEN, _disc(int(3.5 * SS))) > 0
inside = cv2.morphologyEx(inside.astype(np.uint8), cv2.MORPH_CLOSE, _disc(int(2 * SS))) > 0
d_out, (ny, nx) = ndi.distance_transform_edt(~inside, return_indices=True)
d_in = ndi.distance_transform_edt(inside)
# which edge is the nearest boundary point on? top vs bottom by comparing to the column mid-line
ysI, xsI = np.where(inside)
top = np.full(inside.shape[1], np.nan); bot = np.full(inside.shape[1], np.nan)
for xc in range(inside.shape[1]):
    yc = np.where(inside[:, xc])[0]
    if len(yc): top[xc], bot[xc] = yc.min(), yc.max()
xs_valid = np.where(~np.isnan(top))[0]
xl, xr = xs_valid.min(), xs_valid.max()
mid = (top + bot) / 2
mid = np.where(np.isnan(mid), 0, mid)
Yg, Xg = np.mgrid[0:inside.shape[0], 0:inside.shape[1]]
# nearest boundary point for outside pixels is (ny, nx); for inside pixels use themselves
by = np.where(inside, Yg, ny); bx = np.where(inside, Xg, nx)
is_bot = by > mid[bx]
wpx = np.where(is_bot, BOTW, TOPW).astype(np.float32)
# ends: within 14 px of either tip use ENDW
endness = np.clip(1 - np.minimum(bx - xl, xr - bx) / (14 * SS), 0, 1)
wpx = wpx * (1 - endness) + ENDW * endness
signed = np.where(inside, -d_in, d_out) / SS
stroke = ((signed > -1.0) & (signed < wpx - 1.0)).astype(np.float32)
fillb = inside.astype(np.float32)
a_st = cv2.resize(stroke, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
a_in = cv2.resize(fillb, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
INK = np.array([22, 12, 11], np.float32)
colr = out[y0:y1, x0:x1, :3]
A = a_st + a_in * (1 - a_st)
C = (INK * a_st[..., None] + colr * (a_in * (1 - a_st))[..., None]) / np.maximum(A, 1e-4)[..., None]
L = np.zeros((H, W, 4), np.float32)
L[y0:y1, x0:x1, :3] = C
L[y0:y1, x0:x1, 3] = A
L[L[..., 3] < 0.004] = 0
np.save('r2/work/v2_layer.npy', L)
L8 = L.copy(); L8[..., 3] *= 255
Image.fromarray(np.clip(np.round(L8), 0, 255).astype(np.uint8), 'RGBA').save('r2/work/v2_layer.png')
Image.fromarray(((L[..., 3] > 0.02) * 255).astype(np.uint8)).save('r2/work/v2_mask.png')
ys, xs = np.where(L[..., 3] > 0.5)
print('V1 bbox', np.where(V1)[1].min(), np.where(V1)[1].max(), np.where(V1)[0].min(), np.where(V1)[0].max(), 'area', V1.sum())
print('V2 bbox', xs.min(), xs.max(), ys.min(), ys.max(), 'area', (L[..., 3] > 0.5).sum())
