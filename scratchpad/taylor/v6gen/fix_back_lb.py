"""Back view: rebuild the bare lower back where the long shirt used to be (between the hair tips).

python fix_back_lb.py orig.png base.png dst.png [overlay.png]
orig = untouched back__seedream-v5-5-edit__0 (hair pixels + geometry), base = current back (other fixes kept).

Inside a zone around the torso (rows 712-875) everything is redrawn as layers, at 4x for crisp edges:
  background grey -> torso skin (cast-shadow shade, a lit wedge and the right flank band that continue the
  shading below) -> blue rim along the left contour, warm rim along the right -> 3 px torso contour ink ->
  a clean 2.8 px outline round every hair edge in the zone -> the original hair pixels on top.
The torso contours follow the original shirt edge (a smooth concave waist) and join the original hip
outlines below row 876, where the image is left as it is.
"""
import sys
import cv2, numpy as np
from PIL import Image, ImageDraw

o_p, b_p, d_p = sys.argv[1:4]
ov_p = sys.argv[4] if len(sys.argv) > 4 else None
o = np.asarray(Image.open(o_p).convert('RGB')).astype(np.float32)
base = np.asarray(Image.open(b_p).convert('RGB')).astype(np.float32)
H, W = o.shape[:2]
X0, X1, Y0, Y1 = 660, 1012, 700, 892          # work crop
S = 4                                          # supersampling
cw, ch = X1 - X0, Y1 - Y0
oc = o[Y0:Y1, X0:X1]

BG = np.array([203, 203, 204], np.float32)
SHADE = np.array([171, 106, 83], np.float32)
LIT = np.array([228, 162, 137], np.float32)
BAND = np.array([191, 119, 94], np.float32)
RIM_L = np.array([184, 193, 207], np.float32)
RIM_R = np.array([240, 190, 176], np.float32)
INK = np.array([30, 19, 17], np.float32)

# ---- contours (x as a function of y), from the original shirt edge / hip outline ----
L_PTS = [(686, 708), (684.5, 716), (683.2, 726), (683, 736), (684.5, 744), (686, 750), (687.2, 756), (688.2, 762),
         (689.1, 768), (690, 774), (690.8, 780), (691.6, 786), (692.4, 792), (693.2, 798), (694, 804), (694.7, 810),
         (695.2, 816), (695.4, 822), (695.2, 828), (694.6, 834), (693.6, 840), (692.3, 846), (690.9, 852),
         (689.6, 858), (688.6, 864), (688.1, 870), (688, 876), (685.5, 882), (683, 888), (679.5, 894)]
# down to the strand tip (y~846) the right edge runs just under the hanging strand's outline (no sliver of grey)
R_PTS = [(974, 708), (974, 762), (974.5, 780), (975, 792), (975, 800), (974.5, 810), (973.5, 820), (972.5, 828),
         (971.2, 834), (970, 840), (968.8, 846), (968.2, 852), (968.4, 858), (968.9, 864), (969.5, 870),
         (970, 876), (973, 882), (976, 888), (979, 894)]


def smooth_curve(pts, step=0.25, sig=3.0):
    ys = np.arange(pts[0][1], pts[-1][1] + 1e-6, step)
    xs = np.interp(ys, [p[1] for p in pts], [p[0] for p in pts])
    k = int(sig / step * 3)
    g = np.exp(-0.5 * (np.arange(-k, k + 1) * step / sig) ** 2); g /= g.sum()
    xp = np.concatenate([np.full(k, xs[0]), xs, np.full(k, xs[-1])])
    xs2 = np.convolve(xp, g, 'valid')
    # keep the ends pinned where the curve joins the untouched outline below
    return list(zip(xs2, ys))


LC, RC = smooth_curve(L_PTS), smooth_curve(R_PTS)


def to4(pts):
    return [((x - X0) * S + S / 2 - 0.5, (y - Y0) * S + S / 2 - 0.5) for x, y in pts]


def down(m4):
    return m4.reshape(ch, S, cw, S).mean((1, 3))


def raster(draw_fn):
    im = Image.new('L', (cw * S, ch * S), 0)
    draw_fn(ImageDraw.Draw(im))
    return np.asarray(im) > 0


torso4 = raster(lambda d: d.polygon(to4(LC) + to4(RC[::-1]), fill=1))
tcov = down(torso4.astype(np.float32))

# distance (in 1x px) from each contour line, at 4x
def line_dist(curve):
    m = raster(lambda d: d.line(to4(curve), fill=1, width=1))
    return cv2.distanceTransform((~m).astype(np.uint8), cv2.DIST_L2, 5) / S


DL, DR = line_dist(LC), line_dist(RC)
yy4 = (np.arange(ch * S)[:, None] + 0.5) / S - 0.5 + Y0
xx4 = (np.arange(cw * S)[None, :] + 0.5) / S - 0.5 + X0
# contour ink: 3 px line
ink_w = 1.5
cont4 = (DL <= ink_w) | (DR <= ink_w)
ccov = down(cont4.astype(np.float32))
# rims inside the torso: left blue rim 5.5 px at the hip, tapering away up the waist; right warm rim up to 850
wl = np.interp(yy4, [738, 752, 800, 860, 876, 900], [0, 3.5, 4.5, 5.5, 6.3, 7])
wr = np.interp(yy4, [846, 852, 876, 900], [0, 1.5, 5.0, 5.0])
riml4 = torso4 & (DL <= ink_w + wl) & (xx4 < 760)
rimr4 = torso4 & (DR <= ink_w + wr) & (xx4 > 900)
rlcov, rrcov = down(riml4.astype(np.float32)), down(rimr4.astype(np.float32))

# lit wedge between the right hair tips (continues the lit area below) and the right flank band
LIT_POLY = [(915, 877.5), (911, 867.2), (920, 858.8), (930, 849.4), (934, 845.6), (938, 855.6), (942, 865.5),
            (946.6, 877.5)]
BAND_POLY = [(934, 845.6), (936, 845), (940, 840), (944, 835), (948, 828), (952, 821), (956, 813), (960, 803),
             (964, 792), (967, 786), (985, 786), (985, 877.5), (946.6, 877.5), (942, 865.5), (938, 855.6)]
litcov = down(raster(lambda d: d.polygon(to4(LIT_POLY), fill=1)).astype(np.float32))
bandcov = down(raster(lambda d: d.polygon(to4(BAND_POLY), fill=1)).astype(np.float32))

# ---- hair silhouette from the original ----
R, G, B = o[..., 0], o[..., 1], o[..., 2]
gr, br = G / np.maximum(R, 1), B / np.maximum(R, 1)
hairish = (gr > 0.76) & (br < 0.84) & (R > 150)
n, lab, st, _ = cv2.connectedComponentsWithStats(hairish.astype(np.uint8), connectivity=8)
big = np.zeros(n, bool); big[1:] = st[1:, cv2.CC_STAT_AREA] > 300
hair = big[lab]
hair[878:] = False                             # warm rim light on the hip is not hair
hair[866:, 950:990] = False
hc = cv2.morphologyEx(hair.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)).astype(np.float32)
hsoft = cv2.GaussianBlur(hc, (0, 0), 1.2)[Y0:Y1, X0:X1]
h4 = cv2.resize(hsoft, (cw * S, ch * S), interpolation=cv2.INTER_LINEAR) > 0.5
hcov = down(h4.astype(np.float32))
HW = 2.8                                       # hair outline width
Dh = cv2.distanceTransform((~h4).astype(np.uint8), cv2.DIST_L2, 5) / S
hink4 = (~h4) & (Dh <= HW)
hinkcov = down(hink4.astype(np.float32))

# ---- composite ----
c = np.broadcast_to(BG, oc.shape).copy()
skin = np.broadcast_to(SHADE, oc.shape).copy()
skin = skin * (1 - bandcov[..., None]) + BAND * bandcov[..., None]
skin = skin * (1 - litcov[..., None]) + LIT * litcov[..., None]
c = c * (1 - tcov[..., None]) + skin * tcov[..., None]
c = c * (1 - rlcov[..., None]) + RIM_L * rlcov[..., None]
c = c * (1 - rrcov[..., None]) + RIM_R * rrcov[..., None]
c = c * (1 - ccov[..., None]) + INK * ccov[..., None]
c = c * (1 - hinkcov[..., None]) + INK * hinkcov[..., None]
c = c * (1 - hcov[..., None]) + oc * hcov[..., None]

# ---- zone: around the torso, rows 712-875, feathered ----
yy = np.arange(Y0, Y1)[:, None] + np.zeros((1, cw))
xx = np.arange(X0, X1)[None, :] + np.zeros((ch, 1))
lx = np.interp(yy, [p[1] for p in LC], [p[0] for p in LC])
rx = np.interp(yy, [p[1] for p in RC], [p[0] for p in RC])
zone = ((xx > lx - 7) & (xx < rx + 7) & (yy >= 712) & (yy < 876)).astype(np.float32)
zone = cv2.GaussianBlur(zone, (0, 0), 0.8)
zone[yy < 712] = 0
zone[yy >= 878] = 0
out = base.copy()
bc = base[Y0:Y1, X0:X1]
out[Y0:Y1, X0:X1] = bc * (1 - zone[..., None]) + c * zone[..., None]
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(d_p)
print('zone px', int((zone > 0.5).sum()))
if ov_p:
    v = out[Y0:Y1, X0:X1].copy()
    v[zone > 0.5] = v[zone > 0.5] * 0.7 + np.array([0, 255, 0]) * 0.3
    Image.fromarray(np.clip(v, 0, 255).astype(np.uint8)).resize((cw * 2, ch * 2), Image.NEAREST).save(ov_p)
