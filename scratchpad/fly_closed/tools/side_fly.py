"""Close the open jeans fly on the soft-chest SIDE views (his left, his right), locally.
Same recipe as rig_him/tools/body_fly_draft.py (front): plain smooth denim fill from the surrounding denim, then the
closed waistband / placket drawn in the canon's line style, pasted through a feathered mask that lies inside the region.

python3 -I side_fly.py <scratchpad> <view: hisleft|hisright> <out.png> [<workdir>]

Geometry is written in "his-left orientation" (he faces image-left, front edge on the left). His right is the mirror
case: the image is flipped (x' = 1663 - x), edited with its own numbers, and flipped back, so every pixel outside the
region is still the input, byte for byte.

What changes, per view:
  * the outer folded-out lapel that sticks out past his front becomes background again (smooth background fill);
  * the lower-belly skin wedge in the open V, the inner lapel, the zipper teeth / slider / pull and the folded-down
    front of the waistband become plain denim;
  * drawn on top: the closed waistband (top outline, topstitch, lower seam) carried forward to his front edge, a new
    front outline, the fly's J-stitch just behind the front edge, a small brass button seen edge-on at the front of the
    band, and the scoop-pocket arc carried up to the band.
"""
import sys, os, json
import numpy as np, cv2
from PIL import Image, ImageDraw

S, VIEW, OUTP = sys.argv[1], sys.argv[2], sys.argv[3]
WORK = sys.argv[4] if len(sys.argv) > 4 else None
SRC = f'{S}/chest_swell/final/clothed_{VIEW}.png'
src8 = np.asarray(Image.open(SRC).convert('RGB'))
FLIP = VIEW == 'hisright'
img8 = src8[:, ::-1].copy() if FLIP else src8.copy()
canon = img8.astype(np.float32)
H, W = canon.shape[:2]
SS = 4


def bez(p0, p1, p2, n=200):
    t = np.linspace(0, 1, n)[:, None]
    return (1 - t) ** 2 * np.float32(p0) + 2 * (1 - t) * t * np.float32(p1) + t ** 2 * np.float32(p2)


# ---- per-view geometry (his-left orientation; for his right these are flipped coordinates) ----------------------
P = {
    'hisleft': dict(
        top=((802, 1056), (748, 1077), (675, 1081)),           # new waistband top: old top kept right of x 802
        bot=((802, 1105), (740, 1125), (678, 1124)),           # new lower seam, joins the old seam at x ~800
        front=[(675, 1081), (676, 1100), (678, 1135), (681, 1175), (683, 1210), (684, 1240), (685, 1258), (686, 1268)],
        region=[(806, 1050), (808, 1106), (786, 1118), (770, 1127), (752, 1137), (744, 1148), (734, 1162), (726, 1178),
                (719, 1194), (712, 1206), (700, 1212), (694, 1225), (693, 1245), (692, 1270), (676, 1272),
                (664, 1240), (650, 1214), (626, 1174), (624, 1140), (644, 1112), (662, 1100), (668, 1078)],
        pocket=((747, 1146), (741, 1137), (738, 1126)),
        soft=(13, 3.5),         # canon arc reaches (747,1146); carried up to the band
        jstitch=((691, 1124), (693, 1185), (684, 1214)),
        button=(679.5, 1099.0),
        sheen=[((698, 1140), (710, 1205), 16, 6), ((745, 1090), (785, 1080), 16, 3), ((720, 1150), (745, 1185), 12, 5)],
    ),
    'hisright': dict(
        top=((778, 1056), (728, 1072), (681, 1070)),
        bot=((780, 1104), (725, 1116), (684, 1112)),
        front=[(681, 1070), (683, 1100), (684, 1130), (686, 1170), (687, 1195), (686, 1208), (684, 1218), (681, 1226), (678, 1236), (675, 1244), (673, 1254)],
        region=[(782, 1050), (784, 1108), (772, 1150), (760, 1160), (728, 1164), (716, 1176), (718, 1196),
                (722, 1214), (726, 1238), (721, 1250), (708, 1250), (701, 1238), (698, 1224), (694, 1222),
                (689, 1224), (685, 1232), (681, 1242), (678, 1250), (668, 1250), (668, 1236), (662, 1206), (630, 1166), (628, 1140), (650, 1112), (668, 1084),
                (674, 1068)],
        pocket=None,
        soft=(7, 2.0),                                          # narrow zipper strip: tighter feather
        jstitch=((695, 1118), (697, 1180), (691, 1212)),
        button=(684.5, 1090.0),
        sheen=[((704, 1130), (712, 1200), 10, 6), ((735, 1082), (770, 1076), 14, 3)],
    ),
}[VIEW]

TOP = bez(*P['top'], 400)
BOT = bez(*P['bot'], 400)
FR = np.float32(P['front'])
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
top_at = lambda x: np.interp(x, TOP[::-1, 0], TOP[::-1, 1])
front_at = lambda y: np.interp(y, FR[:, 1], FR[:, 0])

rm = Image.new('L', (W, H), 0)
ImageDraw.Draw(rm).polygon([tuple(p) for p in P['region']], fill=255)
poly = np.asarray(rm) > 0
# rows above the new waistband top keep the input (belly skin, old band); 4 px above the curve may take the outline
above_top = yy < top_at(xx) - 4
region = poly & ~above_top
inside = region & (xx >= front_at(yy)) & (yy >= top_at(xx))       # becomes jeans
outside = region & ~inside & (xx < front_at(yy) + 0.5) & (yy >= top_at(xx) - 1)   # becomes background

Y = canon @ np.float32([0.3, 0.59, 0.11])

# ---- background: smooth fill from the clean background around the flap ------------------------------------------
sys.path.insert(0, f'{S}/chest_swell/sheet/tools')
from measure2 import figure  # noqa: E402  (the sheet's own figure mask)
_, _, fig, *_ = figure(SRC)
fig = fig[:, ::-1] if FLIP else fig
bgk = (~(cv2.dilate(fig.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0)).astype(np.float32)
bgfill = np.zeros_like(canon)
done = np.zeros((H, W), bool)
for sig in (8, 20, 50):
    num = cv2.GaussianBlur(canon * bgk[..., None], (0, 0), sig)
    den = cv2.GaussianBlur(bgk, (0, 0), sig)
    ok = (den > 0.05) & ~done
    bgfill[ok] = num[ok] / den[ok][:, None]
    done |= ok
rng = np.random.default_rng(11)
bgfill += cv2.GaussianBlur(rng.normal(0, 1.1, (H, W)).astype(np.float32), (0, 0), 0.6)[..., None]

# ---- denim: normalised convolution of the median-filtered denim ring just outside the region ----------------------
ring = (cv2.dilate(region.astype(np.uint8), np.ones((25, 25), np.uint8)) > 0) & ~poly
known = ring & (Y < 70) & (Y > 14) & (yy >= top_at(xx) + 2) & fig
med = cv2.medianBlur(img8, 9).astype(np.float32)
k = known.astype(np.float32)
fill = np.zeros_like(canon)
wsum = np.zeros((H, W), np.float32)
for sig in (12, 24, 50):
    num = cv2.GaussianBlur(med * k[..., None], (0, 0), sig)
    den = cv2.GaussianBlur(k, (0, 0), sig)
    ok = (den > 1e-3) & (wsum < 0.5)
    fill[ok] = num[ok] / den[ok][:, None]
    wsum[ok] = 1
fill = np.clip(fill, 14, 52)
fill = fill + cv2.GaussianBlur(rng.normal(0, 2.2, (H, W)).astype(np.float32), (0, 0), 0.6)[..., None]

work = canon.copy()
work[inside] = fill[inside]
work[outside] = bgfill[outside]


# ---- drawing (supersampled overlay, as in body_fly_draft.py) -------------------------------------------------------
class Pen:
    def __init__(self, box):
        self.box = box
        x0, y0, x1, y1 = box
        self.img = Image.new('RGBA', ((x1 - x0) * SS, (y1 - y0) * SS), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img)

    def P(self, pts):
        x0, y0 = self.box[:2]
        return [((x - x0) * SS, (y - y0) * SS) for x, y in pts]

    def line(self, pts, col, w):
        self.d.line(self.P(pts), fill=col, width=int(round(w * SS)), joint='curve')

    def ellipse(self, cx, cy, rx, ry, col):
        x0, y0 = self.box[:2]
        self.d.ellipse(((cx - rx - x0) * SS, (cy - ry - y0) * SS, (cx + rx - x0) * SS, (cy + ry - y0) * SS), fill=col)

    def array(self):
        x0, y0, x1, y1 = self.box
        return np.asarray(self.img.resize((x1 - x0, y1 - y0), Image.LANCZOS)).astype(np.float32)


def offset(curve, d):
    c = np.float32(curve)
    tg = np.gradient(c, axis=0)
    tg /= np.maximum(np.linalg.norm(tg, axis=1, keepdims=True), 1e-6)
    nrm = np.stack([-tg[:, 1], tg[:, 0]], 1)
    return c + nrm * d


OUTLINE = (10, 8, 12, 255)
STITCH = (84, 78, 90, 150)
SEAM = (8, 6, 10, 235)
SHEEN = (70, 64, 76, 120)
pen = Pen((600, 1020, 820, 1290))
fx0 = P['front'][0][0]
band_top = TOP[TOP[:, 0] >= fx0 + 0.5]           # TOP runs back -> front (x decreasing)
band_bot = BOT[BOT[:, 0] >= P['bot'][2][0] + 0.5]
# offset() normal for a curve running right->left points up; use negative offsets to go down
dn = -1.0
pen.line(offset(band_top, dn * 5).tolist(), SHEEN, 4)
pen.line(offset(band_top, dn * 9)[20:-20].tolist(), (82, 76, 88, 70), 3)
pen.line(offset(band_top, dn * 6)[8:-8].tolist(), STITCH, 1.3)
pen.line(offset(band_bot, -dn * 5)[8:].tolist(), STITCH, 1.3)
pen.line(band_bot.tolist(), SEAM, 2.6)
pen.line(offset(band_bot, dn * 2.5).tolist(), (60, 55, 64, 90), 1.5)
pen.line(offset(band_bot, dn * 6)[8:].tolist(), STITCH, 1.3)
# fly J-stitch just behind the front edge (double), with a soft crease
J = bez(*P['jstitch'], 60)
JST = (84, 78, 90, 110)
pen.line(J.tolist(), JST, 1.3)
pen.line((J + np.float32([4, 0])).tolist(), JST, 1.3)
pen.line((J + np.float32([7, 0])).tolist(), (8, 6, 10, 80), 1.5)
if P['pocket']:
    pk = bez(*P['pocket'], 30)
    pen.line(pk.tolist(), SEAM, 2.6)
# front outline (jeans silhouette) and waistband top outline, last
fr = np.stack([np.interp(np.linspace(FR[0, 1], FR[-1, 1], 200), FR[:, 1], FR[:, 0]),
               np.linspace(FR[0, 1], FR[-1, 1], 200)], 1)
rim = fr + np.float32([3.2, 0])
for i in range(0, len(rim) - 1, 4):
    t = i / (len(rim) - 1)
    al_ = int(95 * min(1.0, t / 0.15, (1 - t) / 0.1))
    pen.line(rim[i:i + 5].tolist(), (78, 72, 84, al_), 1.6)
pen.line(fr.tolist(), OUTLINE, 3.2)
pen.line(band_top.tolist(), OUTLINE, 3.4)
ov = pen.array()
x0, y0, x1, y1 = pen.box
sub = work[y0:y1, x0:x1]
a = ov[..., 3:] / 255
sub[:] = sub * (1 - a) + ov[..., :3] * a

# gloss: soft grey streaks like the canon's wet-look sheen, only on the new jeans pixels
TINT = np.float32([1.0, 0.95, 1.08])


def streak(p0, p1, g, w):
    p0, p1 = np.float32(p0), np.float32(p1)
    d = p1 - p0
    L = float(np.hypot(*d))
    u = d / L
    rx, ry = xx - p0[0], yy - p0[1]
    t = (rx * u[0] + ry * u[1]) / L
    n = np.abs(rx * u[1] - ry * u[0])
    taper = np.clip(np.sin(np.clip(t, 0, 1) * np.pi), 0, 1) ** 0.7
    return g * np.exp(-(n / w) ** 2) * taper * ((t > 0) & (t < 1))


sh = sum(streak(p0, p1, g, w) for p0, p1, g, w in P['sheen'])
work += (sh * inside)[..., None] * TINT

# brass button seen edge-on at the front of the band: the canon front's own button, squeezed to a sliver
FRONT_CANON = np.asarray(Image.open(f'{S}/venice_help/turnaround/final/clothed_front.png').convert('RGB')).astype(np.float32)
r = 10
bsrc = FRONT_CANON[int(1122.5 - r) - 1:int(1122.5 + r) + 2, int(714.5 - r) - 1:int(714.5 + r) + 2]
bw = 7
bt = cv2.resize(bsrc, (bw, bsrc.shape[0]), interpolation=cv2.INTER_AREA)
hh, ww = bt.shape[:2]
gy, gx = np.mgrid[0:hh, 0:ww].astype(np.float32)
cy0, cx0 = (hh - 1) / 2, (ww - 1) / 2
al = np.clip(1.0 - np.hypot((gx - cx0) / (bw / 2), (gy - cy0) / (r + 0.5)) * 1.0, 0, 1)
al = np.clip(al * 6, 0, 1)[..., None]
bx, by = P['button']
ty, tx = int(round(by - cy0)), int(round(bx - cx0))
dst = work[ty:ty + hh, tx:tx + ww]
dst[:] = dst * (1 - al) + bt * al

# ---- paste back: feather stays inside the region; crisp where it meets skin/background, soft denim-to-denim -----
reg8 = region.astype(np.uint8)
m_crisp = cv2.GaussianBlur(cv2.erode(reg8, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 0.8)
ek, es = P['soft']
m_soft = cv2.GaussianBlur(cv2.erode(reg8, np.ones((ek, ek), np.uint8)).astype(np.float32), (0, 0), es)
light_out = (cv2.dilate(reg8, np.ones((7, 7), np.uint8)) > 0) & ~region & (Y > 80)
near_light = cv2.dilate(light_out.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
topzone = (yy < top_at(xx) + 6) | near_light
fm = np.where(topzone, m_crisp, m_soft) * region
# region pixels that become background are always taken at full weight (no ghost of the old lapel)
fm = np.where(outside & (cv2.erode(reg8, np.ones((3, 3), np.uint8)) > 0), 1.0, fm)
o = canon * (1 - fm[..., None]) + work * fm[..., None]
o8 = np.clip(o + 0.5, 0, 255).astype(np.uint8)
o8[fm == 0] = img8[fm == 0]
if FLIP:
    o8 = o8[:, ::-1]
    fm = fm[:, ::-1]
    region = region[:, ::-1]
Image.fromarray(np.ascontiguousarray(o8), 'RGB').save(OUTP, optimize=True)
if WORK:
    os.makedirs(WORK, exist_ok=True)
    Image.fromarray(np.ascontiguousarray((fm * 255 + 0.5).astype(np.uint8))).save(f'{WORK}/fly_region_{VIEW}.png')
    Image.fromarray(np.ascontiguousarray(region.astype(np.uint8) * 255)).save(f'{WORK}/fly_polygon_{VIEW}.png')
print(json.dumps(dict(view=VIEW, region_px=int(region.sum()), feather_px=int((fm > 0).sum()))))
