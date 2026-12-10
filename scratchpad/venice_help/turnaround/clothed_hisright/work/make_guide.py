#!/usr/bin/env python3
"""Build a paint-over guide from FINAL.png (r1_b) for the v2 fix round.
Raises the near arm (A-pose arm seen from the side is foreshortened: hand higher),
redraws the hand palm-forward / thumb toward the viewer, adds the profile bulge,
removes the extra chin dot and ear dot, covers the top of the ear with wisps and
moves the rim hoop to mid-ear, tones the outseam down, shades the nape tips.
Writes work/guide_v2.png (never touches FINAL.png)."""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/turnaround/clothed_hisright'
SRC = HERE + '/FINAL.png'
OUT = sys.argv[1] if len(sys.argv) > 1 else HERE + '/work/guide_v2.png'

src = Image.open(SRC).convert('RGB')
W, H = src.size
A = np.asarray(src).astype(np.float32)
img = A.copy()


def poly_mask(pts, ss=4):
    m = Image.new('L', (W * ss, H * ss), 0)
    ImageDraw.Draw(m).polygon([(x * ss, y * ss) for x, y in pts], fill=255)
    m = m.resize((W, H), Image.LANCZOS)
    return np.asarray(m).astype(np.float32) / 255.0


def blend(dst, col, alpha):
    a = alpha[..., None]
    return dst * (1 - a) + np.asarray(col, np.float32) * a


# ---------------------------------------------------------------- 1. arm
ANCHOR, S = 760, 0.822          # target y = ANCHOR + (src y - ANCHOR) * S
ARM_CUT = 1232                  # source rows below this (old glove body, fingers, thumb) are dropped
arm_L = [(721, 736), (720, 760), (719, 800), (718, 850), (717, 880), (712, 900), (713, 930), (715, 960), (719, 1000),
         (725, 1025), (730, 1050), (735, 1080), (741, 1125), (743, 1170), (736, 1180), (736, ARM_CUT)]
arm_R = [(836, ARM_CUT), (836, 1180), (822, 1170), (821, 1100), (818, 1050), (814, 1000), (812, 950),
         (812, 900), (807, 850), (812, 800), (818, 760), (818, 736)]
arm_src_mask = poly_mask(arm_L + arm_R)

# erase region = whole old arm below the anchor, plus old glove, fingers and thumb
erase_pts = arm_L[:-1] + [(735, 1240), (734, 1320), (735, 1342), (742, 1372), (749, 1406), (758, 1416),
                          (814, 1416), (824, 1396), (826, 1340), (846, 1322), (880, 1318), (906, 1320),
                          (913, 1305), (902, 1290), (882, 1272), (862, 1258), (856, 1236), (846, 1226),
                          (836, 1222)] + arm_R[2:-1]
E = poly_mask(erase_pts)
Eb = E > 0.02

# plate: row-wise interpolation between the colours just outside the erased run
plate = img.copy()
for y in range(ANCHOR, 1420):
    row = Eb[y]
    xs = np.where(row)[0]
    if xs.size == 0:
        continue
    runs = np.split(xs, np.where(np.diff(xs) > 1)[0] + 1)
    for r in runs:
        a, b = r[0], r[-1]
        lc = np.median(A[y, max(a - 9, 0):a - 3], axis=0)
        rc = np.median(A[y, b + 4:b + 10], axis=0)
        if y >= 1060:
            jb = np.array([28, 26, 31], np.float32)
            if lc.mean() > 60: lc = jb
            if rc.mean() > 60: rc = jb
        t = np.linspace(0, 1, b - a + 1)[:, None]
        plate[y, a:b + 1] = lc * (1 - t) + rc * t
# smooth the filled area vertically so it does not streak
pl_img = Image.fromarray(plate.clip(0, 255).astype(np.uint8)).filter(ImageFilter.BoxBlur(6))
plate_s = np.asarray(pl_img).astype(np.float32)
plate = np.where(Eb[..., None], plate_s, img)
# the hip under the old hand is jeans: pull that part to the jeans base tone with a faint sheen
jeans = np.array([28, 26, 31], np.float32)
low = np.zeros((H, W), bool); low[1060:1420, :] = True
jm = Eb & low
plate[jm] = plate[jm] * 0.6 + jeans * 0.4

# rebuild the corner of the high thigh rip that the old thumb covered
rip = Image.new('RGBA', (W * 4, H * 4), (0, 0, 0, 0)); dr = ImageDraw.Draw(rip)
q = lambda pts: [(x * 4, y * 4) for x, y in pts]
lens = [(874, 1300), (884, 1292), (900, 1289), (918, 1293), (930, 1300), (926, 1318), (912, 1338), (900, 1360),
        (888, 1338), (878, 1318)]
dr.polygon(q(lens), fill=(70, 66, 74, 255))
inner = [(880, 1303), (888, 1297), (902, 1295), (917, 1298), (925, 1303), (921, 1318), (909, 1334), (900, 1350),
         (890, 1334), (883, 1318)]
dr.polygon(q(inner), fill=(226, 168, 160, 255))
for yy, th in ((1311, 4), (1325, 3)):
    dr.line(q([(882, yy), (925, yy - 2)]), fill=(96, 92, 100, 255), width=th * 4)
dr.line(q([(881, 1304), (898, 1298), (921, 1302)]), fill=(120, 40, 36, 255), width=4)   # red-brown inner edge
rip = rip.resize((W, H), Image.LANCZOS)
rip_a = np.asarray(rip).astype(np.float32)
thumb_zone = poly_mask([(840, 1262), (870, 1268), (900, 1284), (914, 1300), (910, 1322), (870, 1322), (842, 1318)])
ra = rip_a[..., 3] / 255.0 * np.clip(thumb_zone * 1.2, 0, 1)
plate = plate * (1 - ra[..., None]) + rip_a[..., :3] * ra[..., None]
img = plate

# scaled arm (x unchanged, y compressed toward the anchor)
ys_t = np.arange(736, int(ANCHOR + (ARM_CUT - ANCHOR) * S) + 1)
ys_s = np.where(ys_t < ANCHOR, ys_t, ANCHOR + (ys_t - ANCHOR) / S).astype(np.float64)
y0 = np.floor(ys_s).astype(int); fy = (ys_s - y0)[:, None, None]
arm_rows = A[y0] * (1 - fy) + A[np.minimum(y0 + 1, H - 1)] * fy
m_rows = arm_src_mask[y0] * (1 - fy[..., 0]) + arm_src_mask[np.minimum(y0 + 1, H - 1)] * fy[..., 0]
m_rows[ys_s > ARM_CUT - 1] = 0
seg = img[ys_t]
img[ys_t] = seg * (1 - m_rows[..., None]) + arm_rows * m_rows[..., None]
CUFF_BOTTOM = ANCHOR + (1226 - ANCHOR) * S      # about 1143

# ---------------------------------------------------------------- 2. new hand (seen from the thumb side)
SS = 4
hand = Image.new('RGBA', (W * SS, H * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(hand)
OUTL = (58, 16, 13, 255); GLOVE = (21, 19, 21, 255); SHEEN = (52, 49, 54, 255)
SKIN = (232, 182, 172, 255); SKIN_D = (206, 146, 138, 255); NAIL = (14, 10, 10, 255)
w = lambda n: n * SS


def P(pts, fill, outline=None, width=2):
    d.polygon(q(pts), fill=fill)
    if outline:
        d.line(q(pts + [pts[0]]), fill=outline, width=int(w(width)), joint='curve')

cb = CUFF_BOTTOM


def bez(p0, p1, p2, n=24):
    t = np.linspace(0, 1, n)[:, None]
    return (1 - t) ** 2 * np.array(p0) + 2 * (1 - t) * t * np.array(p1) + t ** 2 * np.array(p2)


def finger(base, ctrl, tip, w0, w1, col, shade, nail_len=8):
    c = bez(base, ctrl, tip)
    dv = np.gradient(c, axis=0); dv /= np.linalg.norm(dv, axis=1, keepdims=True)
    nv = np.stack([dv[:, 1], -dv[:, 0]], 1)            # left normal (image-left when going down)
    wd = np.linspace(w0, w1, len(c))[:, None] / 2
    left = c + nv * wd; right = c - nv * wd
    ang = np.arctan2(dv[-1, 1], dv[-1, 0])
    cap = [tuple(c[-1] + wd[-1, 0] * np.array([np.cos(ang + a_), np.sin(ang + a_)])) for a_ in np.linspace(np.pi / 2, -np.pi / 2, 9)]
    poly = [tuple(p) for p in left] + cap + [tuple(p) for p in right[::-1]]
    d.polygon(q(poly), fill=col)
    # palm-side shade (image-right half of the finger)
    sh = [tuple(p) for p in (c - nv * wd * 0.15)] + [tuple(p) for p in right[::-1]]
    d.polygon(q(sh), fill=shade)
    d.line(q(poly + [poly[0]]), fill=OUTL, width=6, joint='curve')
    # pointed almond nail on the fingertip, pointing along the finger
    tipc = c[-1] + dv[-1] * wd[-1, 0] * 0.55
    nail = [tuple(tipc - nv[-1] * wd[-1, 0] * 0.85), tuple(tipc + dv[-1] * nail_len), tuple(tipc + nv[-1] * wd[-1, 0] * 0.6),
            tuple(tipc - dv[-1] * 6 + nv[-1] * wd[-1, 0] * 0.2), tuple(tipc - dv[-1] * 6 - nv[-1] * wd[-1, 0] * 0.6)]
    d.polygon(q(nail), fill=NAIL)


SKIN_SH = (214, 156, 148, 255); SKIN_SH2 = (198, 138, 131, 255); SKIN2 = (224, 172, 163, 255)
# back to front: pinky (most curled, slightly apart), ring, middle, index (nearest the viewer)
finger((797, 1206), (800, 1250), (815, 1278), 16, 13, SKIN2, SKIN_SH2, 7)
finger((792, 1208), (793, 1262), (806, 1292), 18, 15, SKIN2, SKIN_SH2, 8)
finger((787, 1208), (786, 1266), (796, 1300), 19, 16, SKIN, SKIN_SH, 8)
finger((781, 1208), (778, 1262), (785, 1296), 20, 16, SKIN, SKIN_SH, 8)
# glove body: rounded, back of the hand at image-left, thumb pad (thenar) bulging at image-right
gl = ([(752, cb - 2)] + [tuple(p) for p in bez((752, cb + 2), (749, cb + 40), (760, 1212), 14)]
      + [tuple(p) for p in bez((760, 1212), (786, 1222), (812, 1210), 12)]
      + [tuple(p) for p in bez((812, 1210), (832, cb + 34), (818, cb + 2), 14)] + [(820, cb - 2)])
P(gl, GLOVE, (8, 6, 7, 255), 2)
d.line(q([tuple(p) for p in bez((764, 1204), (786, 1212), (808, 1203), 10)]), fill=(48, 45, 50, 255), width=w(2))   # stub seam
d.line(q([tuple(p) for p in bez((806, cb + 6), (822, cb + 30), (812, cb + 58), 10)]), fill=SHEEN, width=w(3))      # pad sheen
d.line(q([tuple(p) for p in bez((758, cb + 10), (756, cb + 36), (763, cb + 58), 10)]), fill=(36, 34, 38, 255), width=w(2))
# thumb: sheath over its base, bare tip pointing out toward the viewer and a little forward/down
th_sheath = [tuple(p) for p in bez((806, cb + 18), (830, cb + 16), (842, cb + 34), 10)] + \
            [tuple(p) for p in bez((842, cb + 34), (836, cb + 50), (812, cb + 50), 10)]
P(th_sheath, GLOVE, (8, 6, 7, 255), 2)
d.line(q([tuple(p) for p in bez((818, cb + 21), (834, cb + 22), (840, cb + 33), 8)]), fill=SHEEN, width=w(2))
finger((836, cb + 35), (846, cb + 40), (852, cb + 52), 17, 14, SKIN, SKIN_SH, 9)
hand = hand.resize((W, H), Image.LANCZOS)
ha = np.asarray(hand).astype(np.float32)
img = img * (1 - ha[..., 3:4] / 255) + ha[..., :3] * (ha[..., 3:4] / 255)
# soft cast shadow of the hand on the jeans (no contact: just a faint darkening offset behind it)
sh = Image.fromarray((ha[..., 3]).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6))
sha = np.roll(np.asarray(sh).astype(np.float32) / 255 * 0.25, -6, axis=1) * (1 - ha[..., 3] / 255)
sha[:1100] = 0
img = img * (1 - sha[..., None])

# ---------------------------------------------------------------- 3. outseam: thinner, darker, continued up to the hand
lum = img.mean(axis=2)
cx = 789.0
centers = {}
for y in range(1388, 2010):
    lo, hi = int(cx) - 14, int(cx) + 15
    prof = np.convolve(lum[y, lo:hi], np.ones(5) / 5, mode='same')
    k = int(np.argmax(prof)); val = prof[k]
    base = min(np.median(lum[y, lo - 14:lo]), np.median(lum[y, hi:hi + 14]))
    if val - base < 18:
        continue
    cx = 0.7 * cx + 0.3 * (lo + k)
    centers[y] = cx
ys_c = sorted(centers)
for y in ys_c:
    c = centers[y]
    lo, hi = int(c) - 10, int(c) + 11
    left = np.median(img[y, lo - 14:lo], axis=0); right = np.median(img[y, hi:hi + 14], axis=0)
    base = np.minimum(left, right)
    for x in range(lo, hi):
        dx = abs(x - c)
        k = 0.55 if dx <= 2 else (0.35 if dx <= 3.5 else 0.12)
        img[y, x] = base + (img[y, x] - base).clip(0) * k
seam_top = ys_c[0] if ys_c else 1395
x_top = centers.get(seam_top, 789.0)
for y in range(1296, seam_top):
    t = (y - 1296) / max(seam_top - 1296, 1)
    c = 787 + (x_top - 787) * t
    for x in range(int(c) - 4, int(c) + 5):
        dx = abs(x - c); a = 0.55 if dx <= 2 else (0.3 if dx <= 3.5 else 0)
        img[y, x] = img[y, x] * (1 - a) + np.array([62, 60, 66]) * a

# ---------------------------------------------------------------- 4. profile bulge below the zipper
lum = img.mean(axis=2)
edge = {}
for y in range(1190, 1330):
    xs = np.where(lum[y, 900:1080] < 90)[0]
    if xs.size:
        edge[y] = 900 + xs[-1]
Y0, Y1, AMP = 1203, 1314, 27
ys_e = np.array(sorted(edge)); xs_e = np.array([edge[y] for y in ys_e], np.float64)
fit = np.poly1d(np.polyfit(ys_e, xs_e, 3))                      # smooth original front contour
outline = []
for y in np.arange(Y0, Y1 + 0.5, 0.5):
    t = (y - Y0) / (Y1 - Y0)
    dpx = AMP * (np.sin(np.pi * t) ** 1.25) * (1.0 + 0.25 * (t - 0.5))
    outline.append((fit(y) + dpx, y))
base = np.median(img[1230:1290, 935:950].reshape(-1, 3), axis=0)
bl = Image.new('L', (W * 4, H * 4), 0)
ImageDraw.Draw(bl).polygon(q([(fit(Y0) - 8, Y0)] + outline + [(fit(Y1) - 8, Y1)]), fill=255)
bl = np.asarray(bl.resize((W, H), Image.LANCZOS)).astype(np.float32) / 255
img = blend(img, base, bl)
ol = Image.new('L', (W * 4, H * 4), 0)
ImageDraw.Draw(ol).line(q(outline), fill=255, width=11, joint='curve')
ol = np.asarray(ol.resize((W, H), Image.LANCZOS)).astype(np.float32) / 255
img = blend(img, (12, 10, 12), ol)
# soft sheen on the upper half, and a soft crease running back from the underside into the thigh
yy, xx = np.mgrid[0:H, 0:W]
glow = np.exp(-(((xx - (fit(1236) + 10)) / 8.0) ** 2 + ((yy - 1236) / 18.0) ** 2))
img = img + glow[..., None] * np.array([34, 32, 38]) * bl[..., None]
cr = Image.new('L', (W * 4, H * 4), 0)
ImageDraw.Draw(cr).line(q([(fit(Y1) - 2, Y1 - 2), (fit(Y1) - 14, Y1 + 6), (fit(Y1) - 30, Y1 + 12)]), fill=255, width=7)
cr = np.asarray(cr.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32) / 255
img = blend(img, (8, 7, 9), cr * 0.7)

# ---------------------------------------------------------------- 5. face: extra chin dot
def patch_fill(cx, cy, r, ring=(6, 9)):
    ang = np.linspace(0, 2 * np.pi, 48, endpoint=False)
    samp = [img[int(cy + rr * np.sin(a)), int(cx + rr * np.cos(a))] for a in ang for rr in ring]
    col = np.median(np.array(samp), axis=0)
    m = np.exp(-(((xx - cx) ** 2 + (yy - cy) ** 2) / (r * r)) ** 2)
    return blend(img, col, m)
img = patch_fill(941, 452, 6.5, ring=(8, 10))
img = patch_fill(773, 386, 4.0, ring=(5, 7))      # ear dot above the lobe hoop

# ---------------------------------------------------------------- 6. ear: wisps over the top third, rim hoop down to mid-ear
hoop_box = (729, 340, 756, 361)
hp = A[hoop_box[1]:hoop_box[3], hoop_box[0]:hoop_box[2]].copy()
hl = hp.mean(axis=2); sat = hp.max(axis=2) - hp.min(axis=2)
hm = ((hl < 165) & (sat < 40)).astype(np.float32)
hm = np.asarray(Image.fromarray((hm * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(0.7))).astype(np.float32) / 255
wisp = Image.new('RGBA', (W * 4, H * 4), (0, 0, 0, 0)); dw = ImageDraw.Draw(wisp)
HO = (132, 104, 104, 255); BK = (16, 14, 16, 255)
wisps = [([(708, 272), (766, 276), (764, 318), (758, 344), (750, 364), (742, 369), (731, 357), (722, 332), (714, 300)], (214, 202, 203, 255)),
         ([(746, 270), (802, 270), (798, 300), (788, 322), (778, 340), (771, 322), (762, 330), (756, 300)], (222, 210, 210, 255)),
         ([(786, 272), (812, 274), (806, 302), (799, 328), (793, 306)], (204, 192, 195, 255))]
for pts, col in wisps:
    dw.polygon(q(pts), fill=col)
    dw.line(q(pts[1:-1]), fill=HO, width=6, joint='curve')
for (x0, y0, x1, y1) in ((740, 300, 744, 352), (752, 298, 752, 330), (770, 296, 774, 326), (786, 296, 784, 318)):
    dw.line(q([(x0, y0), (x1, y1)]), fill=(184, 172, 176, 255), width=5)          # strand shading
for pts in ([(824, 282), (834, 288), (820, 316), (805, 348), (811, 314)], [(830, 296), (838, 300), (826, 318), (815, 336)]):
    dw.polygon(q(pts), fill=BK)
wisp = wisp.resize((W, H), Image.LANCZOS)
wa = np.asarray(wisp).astype(np.float32)
ramp = np.clip((np.arange(H) - 280) / 22.0, 0, 1)[:, None]        # fade the wisp tops into the hair above
dark = (wa[..., :3].mean(axis=2) < 60)
wal = wa[..., 3] / 255 * np.where(dark, np.clip((np.arange(H)[:, None] - 288) / 10.0, 0, 1), ramp)
shade = np.clip((np.arange(H) - 300) / 60.0, 0, 1)[:, None, None] * np.array([0.10, 0.12, 0.10])
wcol = wa[..., :3] * (1 - shade)
img = img * (1 - wal[..., None]) + wcol * wal[..., None]
dy = 24
ty0, ty1 = hoop_box[1] + dy, hoop_box[3] + dy
img[ty0:ty1, hoop_box[0]:hoop_box[2]] = img[ty0:ty1, hoop_box[0]:hoop_box[2]] * (1 - hm[..., None]) + hp * hm[..., None]

# ---------------------------------------------------------------- 7. nape tips into the grey-mauve shadow
reg = np.zeros((H, W), np.float32)
reg[400:492, 600:772] = 1
reg = np.asarray(Image.fromarray((reg * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(12))).astype(np.float32) / 255
lum = img.mean(axis=2); sat = img.max(axis=2) - img.min(axis=2)
hairish = np.clip((lum - 188) / 12.0, 0, 1) * (sat < 30)   # white hair only, never the ~178 grey background
k = reg * hairish
img = img * (1 - k[..., None]) + img * np.array([0.86, 0.82, 0.86]) * k[..., None]

Image.fromarray(img.clip(0, 255).astype(np.uint8)).save(OUT)
print('wrote', OUT, 'cuff bottom', round(CUFF_BOTTOM), 'seam top', seam_top, 'edge rows', len(edge))
