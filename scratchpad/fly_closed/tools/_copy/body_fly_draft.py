"""Close the open jeans fly on his canon front, locally (no Venice).

python3 body_fly_draft.py <canon.png> <outdir>

Writes
  <outdir>/work/fly_region.png     edit region (255 inside), full size
  <outdir>/work/fly_covered.png    canon with the region filled by plain smooth denim only (what may be sent out)
  <outdir>/work/fly_draft.png      canon with the closed fly drawn locally (waistband, button, placket, J-stitch,
                                   centre seam, pocket-arc extensions)
Everything outside the region is the canon, byte for byte (the region is pasted with a 1.5 px feather that lies
inside the region only).

Geometry (canon pixels; his right = image-left):
  waistband top    quadratic curve from the left jeans corner (662,1013) to the right corner (1003,1027),
                   lowest at the centre (about y 1040): the line the waistband top makes when the two folded-out
                   lapels are folded back up and buttoned.
  waistband        36 px deep, with a lighter topstitch under the top edge and above the lower seam.
  button           the canon's own brass button (cut from his right flap at 714,1122) moved to the closure,
                   centre (836, 1060). The overlapping tab end edge sits 13 px image-left of it.
  fly opening      straight line x 836 -> 831 from the band down to the crotch (y 1205).
  J-stitch         double topstitch on his LEFT (image-right) panel, x about 872, curving into the opening at y 1203.
  pockets          each scoop-pocket arc continued from where it met the folded lapel up to the waistband.
"""
import sys, os
import numpy as np, cv2
from PIL import Image, ImageDraw

SRC, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT + '/work', exist_ok=True)
canon = np.asarray(Image.open(SRC).convert('RGB')).astype(np.float32)
H, W = canon.shape[:2]
S = 4  # supersampling for the drawn lines


def bez(p0, p1, p2, n=200):
    t = np.linspace(0, 1, n)[:, None]
    return (1 - t) ** 2 * np.float32(p0) + 2 * (1 - t) * t * np.float32(p1) + t ** 2 * np.float32(p2)


# ---- geometry -------------------------------------------------------------------------------------------------
WB_L, WB_C, WB_R = (662, 1013), (832, 1060), (1003, 1027)      # quadratic control points of the waistband top
TOP = bez(WB_L, WB_C, WB_R, 400)
BAND = 36


def top_y(x):
    return float(np.interp(x, TOP[:, 0], TOP[:, 1]))


# edit region: under the waistband top curve, inside both lapel fold lines, above the zipper rows + pull tab
left_side = [(684, 1162), (686, 1120), (677, 1075), (667, 1042), (663, 1030), (657, 1012)]
right_side = [(1006, 1026), (1004, 1040), (1004, 1068), (998, 1110), (997, 1184)]
bottom = [(997, 1184), (990, 1190), (987, 1205), (944, 1206), (900, 1213), (852, 1226), (850, 1250), (810, 1250),
          (806, 1226), (740, 1196), (700, 1174), (684, 1162)]
poly = [tuple(p) for p in TOP[::4].round(1).tolist()] + right_side + bottom + left_side
rm = Image.new('L', (W, H), 0)
ImageDraw.Draw(rm).polygon(poly, fill=255)
region = np.asarray(rm) > 0
# composite region: the same, plus 4 px above the waistband top so the whole top outline lands inside it

re_ = Image.new('L', (W, H), 0)
ImageDraw.Draw(re_).polygon([(x, y - 4) for x, y in TOP[::4].round(1).tolist()] + right_side + bottom + left_side, fill=255)
region_ext = np.asarray(re_) > 0

# ---- plain smooth denim fill (normalised convolution over a ring of denim just outside the region) ------------
Y = canon @ np.float32([0.3, 0.59, 0.11])
yy, xx = np.mgrid[0:H, 0:W]
ring = (cv2.dilate(region.astype(np.uint8), np.ones((25, 25), np.uint8)) > 0) & ~region
known = ring & (Y < 70) & (Y > 14)            # denim only: skin, background, silver teeth and outlines left out
# the skin above the waistband must not bleed in: drop ring pixels above the top curve
yy, xx = np.mgrid[0:H, 0:W]
above = yy < np.interp(xx, TOP[:, 0], TOP[:, 1]) + 2
known &= ~above
fill = np.zeros_like(canon)
wsum = np.zeros((H, W), np.float32)
k = known.astype(np.float32)
med = cv2.medianBlur(np.clip(canon, 0, 255).astype(np.uint8), 9).astype(np.float32)   # drop thin lines/sheen ticks
for sig in (16, 30, 60):
    num = cv2.GaussianBlur(med * k[..., None], (0, 0), sig)
    den = cv2.GaussianBlur(k, (0, 0), sig)
    ok = (den > 1e-3) & (wsum < 0.5)
    fill[ok] = num[ok] / den[ok][:, None]
    wsum[ok] = 1
# keep the fill near-black and clean: clamp it to the jeans' range
fill = np.clip(fill, 14, 48)
# soft vertical sheen down each front panel, like the canon's grey gloss streaks (kept faint)
for cx, cy, sx, sy, g in ((765, 1120, 22, 60, 13), (930, 1125, 20, 55, 10), (858, 1150, 9, 45, 8)):
    fill += (g * np.exp(-((xx - cx) / sx) ** 2 - ((yy - cy) / sy) ** 2))[..., None] * np.float32([1, 0.95, 1.08])
rng = np.random.default_rng(7)
grain = rng.normal(0, 2.2, (H, W)).astype(np.float32)
fill = fill + cv2.GaussianBlur(grain, (0, 0), 0.6)[..., None]

covered = canon.copy()
covered[region] = fill[region]


# ---- draw the closed fly on a supersampled overlay ----------------------------------------------------------
class Pen:
    def __init__(self):
        self.box = (640, 990, 1020, 1260)
        x0, y0, x1, y1 = self.box
        self.img = Image.new('RGBA', ((x1 - x0) * S, (y1 - y0) * S), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img)

    def P(self, pts):
        x0, y0 = self.box[:2]
        return [((x - x0) * S, (y - y0) * S) for x, y in pts]

    def line(self, pts, col, w):
        self.d.line(self.P(pts), fill=col, width=int(round(w * S)), joint='curve')

    def dashed(self, pts, col, w, on=5, off=3):
        return self.line(pts, col, w)
        pts = np.float32(pts)
        seg = np.hypot(*np.diff(pts, axis=0).T)
        s = np.concatenate([[0], np.cumsum(seg)])
        L = s[-1]
        t = 0.0
        while t < L:
            t1 = min(t + on, L)
            ts = np.linspace(t, t1, 6)
            q = np.stack([np.interp(ts, s, pts[:, 0]), np.interp(ts, s, pts[:, 1])], 1)
            self.line(q.tolist(), col, w)
            t += on + off

    def poly(self, pts, col):
        self.d.polygon(self.P(pts), fill=col)

    def array(self):
        x0, y0, x1, y1 = self.box
        a = np.asarray(self.img.resize((x1 - x0, y1 - y0), Image.LANCZOS)).astype(np.float32)
        return a


def offset(curve, d):
    """offset a polyline by d px along its normal (down = +)"""
    c = np.float32(curve)
    tg = np.gradient(c, axis=0)
    tg /= np.maximum(np.linalg.norm(tg, axis=1, keepdims=True), 1e-6)
    nrm = np.stack([-tg[:, 1], tg[:, 0]], 1)
    return c + nrm * d


OUTLINE = (10, 8, 12, 255)
STITCH = (84, 78, 90, 150)
SEAM = (8, 6, 10, 235)
SHEEN = (70, 64, 76, 120)
pen = Pen()
# waistband body: slightly lighter than the panel, with a rounded sheen just under the top edge
band_top = TOP[(TOP[:, 0] >= 662) & (TOP[:, 0] <= 1003)]
band_bot = offset(band_top, BAND)
band_bot = band_bot[(band_bot[:, 0] >= 676) & (band_bot[:, 0] <= 995)]
pen.poly(band_top.tolist() + band_bot[::-1].tolist(), (36, 32, 39, 255))
pen.line(offset(band_top, 5).tolist(), SHEEN, 4)
pen.line(offset(band_top, 9)[20:-20].tolist(), (82, 76, 88, 70), 3)
pen.dashed(offset(band_top, 6)[8:-8].tolist(), STITCH, 1.3)
pen.dashed(offset(band_bot, -5).tolist(), STITCH, 1.3)
pen.line(band_bot.tolist(), SEAM, 2.6)
pen.line(offset(band_bot, 2.5).tolist(), (60, 55, 64, 90), 1.5)       # lit lip of the seam
pen.dashed(offset(band_bot, 6).tolist(), STITCH, 1.3)
# overlapping tab end on the band (his left tab, image-right side, ends just image-left of the button)
bx, by = 836, top_y(836) + BAND / 2
tab_x = bx - 14
pen.line([(tab_x, top_y(tab_x) + 1), (tab_x - 1, top_y(tab_x) + BAND)], SEAM, 2.4)
pen.line([(tab_x + 3, top_y(tab_x) + 4), (tab_x + 2, top_y(tab_x) + BAND - 3)], (70, 64, 76, 110), 1.5)
# fly placket: opening edge, sheen beside it, J-stitch (double) on his left (image-right)
yb = top_y(836) + BAND
open_line = [(836, yb), (835, 1120), (833, 1170), (831, 1205)]
pen.line([(p[0] + 4, p[1]) for p in open_line], (64, 58, 70, 110), 5)
pen.line(open_line, SEAM, 2.6)
J = np.concatenate([np.stack([np.full(40, 873), np.linspace(yb + 6, 1150, 40)], 1), bez((873, 1150), (872, 1199), (834, 1205), 40)])
pen.dashed(J.tolist(), STITCH, 1.4)
pen.dashed(offset(J, -4).tolist(), STITCH, 1.4)
pen.line(offset(J, 3).tolist(), (8, 6, 10, 90), 1.5)                  # soft crease outside the stitching
# centre seam from the fly bottom to the canon's seam under the pull tab
pen.line([(831, 1203), (830, 1226), (829, 1252)], SEAM, 2.4)
# pocket arcs continued up to the waistband (left from (690,1110), right from (989,1140))
pl = bez((689, 1112), (694, 1080), (712, top_y(712) + BAND + 1), 30)
pen.line(pl.tolist(), SEAM, 2.6)
pen.dashed(offset(pl, 5).tolist(), STITCH, 1.2)
pr = bez((990, 1142), (983, 1100), (962, top_y(962) + BAND + 1), 30)
pen.line(pr.tolist(), SEAM, 2.6)
pen.dashed(offset(pr, -5).tolist(), STITCH, 1.2)
# waistband top outline last, so it is crisp against the skin
pen.line(band_top.tolist(), OUTLINE, 3.4)
ov = pen.array()

draft = covered.copy()
x0, y0, x1, y1 = pen.box
sub = draft[y0:y1, x0:x1]
a = ov[..., 3:] / 255
sub[:] = sub * (1 - a) + ov[..., :3] * a

# ---- gloss pass: the canon's jeans are wet-look, with soft airbrushed grey sheen streaks --------------------
TINT = np.float32([1.0, 0.95, 1.08])
bm = Image.new('L', (W, H), 0)
ImageDraw.Draw(bm).polygon([tuple(p) for p in band_top.tolist()] + [tuple(p) for p in band_bot[::-1].tolist()], fill=255)
band_m = cv2.GaussianBlur(np.asarray(bm).astype(np.float32) / 255, (0, 0), 0.7)
dy = yy - np.interp(xx, TOP[:, 0], TOP[:, 1])                 # px below the waistband top
glow = np.zeros((H, W), np.float32)
for cx, cy, sx, sy, g in ((728, 13, 36, 5.5, 26), (905, 12, 44, 5.5, 22), (792, 22, 20, 4, 12), (965, 22, 16, 3.5, 10)):
    glow += g * np.exp(-((xx - cx) / sx) ** 2 - ((dy - cy) / sy) ** 2)
glow -= 7 * np.clip((dy - (BAND - 9)) / 9, 0, 1)             # the band's lower edge rolls into shade
draft += (glow * band_m)[..., None] * TINT
# soft cast shadow of the band on the panels below it
below = dy - BAND
shadow = np.where((below > 0) & region, 0.38 * np.exp(-below / 5.0), 0)
draft *= (1 - shadow)[..., None]


def streak(p0, p1, g, w):
    """additive soft streak along the segment p0-p1, gaussian across (w px), tapered at both ends"""
    p0, p1 = np.float32(p0), np.float32(p1)
    d = p1 - p0
    L = float(np.hypot(*d))
    u = d / L
    rx, ry = xx - p0[0], yy - p0[1]
    t = (rx * u[0] + ry * u[1]) / L
    n = np.abs(rx * u[1] - ry * u[0])
    taper = np.clip(np.sin(np.clip(t, 0, 1) * np.pi), 0, 1) ** 0.7
    return g * np.exp(-(n / w) ** 2) * taper * ((t > 0) & (t < 1))


pan = region & (dy > BAND + 2)
sheen = (streak((706, 1092), (786, 1184), 17, 7) + streak((748, 1088), (806, 1146), 8, 5)
         + streak((976, 1098), (896, 1174), 15, 7) + streak((935, 1092), (884, 1128), 7, 5)
         + streak((842, 1090), (840, 1190), 9, 3)
         + streak((996, 1150), (982, 1206), 26, 6))                    # the canon's sheen wedge right of the old lapel
draft += (sheen * pan)[..., None] * TINT

# brass button: the canon's own button (centre 714.5,1122.5, r 9.5) moved to the closure
r = 10
src = canon[int(1122.5 - r) - 1:int(1122.5 + r) + 2, int(714.5 - r) - 1:int(714.5 + r) + 2]
hh, ww = src.shape[:2]
yy0, xx0 = np.mgrid[0:hh, 0:ww].astype(np.float32)
cy0, cx0 = 1122.5 - (int(1122.5 - r) - 1), 714.5 - (int(714.5 - r) - 1)
dd = np.hypot(yy0 - cy0, xx0 - cx0)
al = np.clip(r + 0.5 - dd, 0, 1)[..., None]
ty, tx = int(round(by - cy0)), int(round(bx - cx0))
dst = draft[ty:ty + hh, tx:tx + ww]
# a soft drop shadow under the button
sh = np.clip(r + 3 - np.hypot(yy0 - cy0 - 2, xx0 - cx0 - 1), 0, 3)[..., None] / 3
dst[:] = dst * (1 - 0.55 * sh) + np.float32([6, 5, 8]) * 0.55 * sh
dst[:] = dst * (1 - al) + src * al

# paste back with a feather that stays inside the composite region (outside pixels are the canon exactly):
# crisp (1 px) along the waistband top where it meets skin, wider (3.5 px) along the denim-to-denim edges
re8 = region_ext.astype(np.uint8)
m_crisp = cv2.GaussianBlur(cv2.erode(re8, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 0.8)
m_soft = cv2.GaussianBlur(cv2.erode(re8, np.ones((13, 13), np.uint8)).astype(np.float32), (0, 0), 3.5)
light_out = (cv2.dilate(re8, np.ones((7, 7), np.uint8)) > 0) & ~region_ext & (Y > 80)   # skin/background outside
near_light = cv2.dilate(light_out.astype(np.uint8), np.ones((17, 17), np.uint8)) > 0
topzone = (yy < np.interp(xx, TOP[:, 0], TOP[:, 1]) + 14) | near_light
fm = np.where(topzone, m_crisp, m_soft) * region_ext
for name, img in (('fly_covered', covered), ('fly_draft', draft)):
    o = canon * (1 - fm[..., None]) + img * fm[..., None]
    Image.fromarray(np.clip(o + 0.5, 0, 255).astype(np.uint8)).save(f'{OUT}/work/{name}.png')
Image.fromarray((fm * 255 + 0.5).astype(np.uint8)).save(f'{OUT}/work/fly_region.png')
print('region px', int(region.sum()), 'button at', bx, round(by, 1), 'band top at centre', round(top_y(836), 1))
