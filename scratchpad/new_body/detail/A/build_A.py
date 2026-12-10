#!/usr/bin/env python3
"""Candidate A: code-painted detail pass on T5 (deterministic).
Inputs: tall5/T5.png, A/edit_sd1.png (Seedream edit of T5 only). Output: detail/cand_A.png + masks in A/work/."""
import os, json, numpy as np, cv2
from PIL import Image
from skimage.color import rgb2lab, lab2rgb
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
DET = os.path.dirname(HERE)
T5P = os.path.join(os.path.dirname(DET), 'tall5', 'T5.png')
WORK = os.path.join(HERE, 'work'); os.makedirs(WORK, exist_ok=True)
rng = np.random.default_rng(20261210)

T = np.array(Image.open(T5P).convert('RGB')).astype(np.float32)
H, W = T.shape[:2]
E = np.array(Image.open(os.path.join(HERE, 'edit_sd1.png')).convert('RGB').resize((W, H), Image.LANCZOS)).astype(np.float32)
Ti = T.astype(int); R, G, B = Ti[..., 0], Ti[..., 1], Ti[..., 2]
gray = T.mean(2)

def hexc(h): h = h.lstrip('#'); return np.array([int(h[i:i+2], 16) for i in (0, 2, 4)], np.float32)
def gblur(a, s): return cv2.GaussianBlur(a.astype(np.float32), (0, 0), s)
def save_mask(m, n): Image.fromarray((np.clip(m, 0, 1) * 255).astype(np.uint8)).save(os.path.join(WORK, n))

# ---------------- protected zones ----------------
YY, XX = np.mgrid[0:H, 0:W]
def box(x0, y0, x1, y1): return (XX >= x0) & (XX < x1) & (YY >= y0) & (YY < y1)
EYES = box(862, 292, 946, 372) | box(952, 276, 1068, 364)     # eyes, lids, lashes, brows (both sides)
NOSE_STUD = (XX - 928) ** 2 + (YY - 393) ** 2 <= 12 ** 2       # stud plus 3 px clear ring
BROW_STUD = (XX - 1034) ** 2 + (YY - 284) ** 2 <= 12 ** 2

# ---------------- skin masks ----------------
skin = (R > 150) & (R >= G) & (G >= B - 5) & ((R - B) > 12) & ((R - B) < 120)
# soft skin weight (1 on skin, fades on lines/hair/metal)
lab = rgb2lab(T / 255.0)
Lc = lab[..., 0]
skin_w = np.clip((Lc - 50) / 20, 0, 1) * skin
skin_w = np.minimum(skin_w, np.clip(((R - B) - 8) / 10.0, 0, 1))

filled = cv2.morphologyEx(skin.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
filled = ndi.binary_fill_holes(filled).astype(np.uint8)
ncomp, lbl = cv2.connectedComponents(filled)
def comp_at(x, y):
    l = lbl[y, x]; assert l > 0, (x, y); return lbl == l
ARM_L, HAND_L = comp_at(620, 900), comp_at(300, 1290)
ARM_R, HAND_R = comp_at(1300, 900), comp_at(1620, 1290)
BELLY = comp_at(951, 1150)
NECK = filled.astype(bool) & box(840, 515, 1065, 640)
FACE = skin & box(830, 230, 1100, 497)
for n, m in (('ARM_L', ARM_L), ('HAND_L', HAND_L), ('ARM_R', ARM_R), ('HAND_R', HAND_R), ('BELLY', BELLY), ('NECK', NECK)):
    print(n, int(m.sum()))
assert not (ARM_L & HAND_L).any() and not (ARM_R & HAND_R).any()
BODY = ARM_L | HAND_L | ARM_R | HAND_R | BELLY | NECK

# outline grey and big dark objects (tee, jeans, belt, cuffs, nails, choker, tattoos)
outline = (np.abs(R - B) < 16) & (np.abs(R - G) < 16) & (gray > 120) & (gray < 215)
dark = gray < 90
objects = cv2.morphologyEx(dark.astype(np.uint8), cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)) > 0
objects = cv2.dilate(objects.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
metal = box(912, 1058, 982, 1150) & (((R - B) < 22) | (gray < 175))
metal = cv2.dilate(metal.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
# body region including its own contour lines, never the grey outline or objects
REG = (cv2.dilate(BODY.astype(np.uint8), np.ones((13, 13), np.uint8)) > 0) & ~outline & ~objects & ~metal & (YY > 500)
REG &= ~(cv2.dilate(outline.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0) | BODY
save_mask(REG, 'REG.png')

# ---------------- 1. edit composite (abdomen, arms, neck/collarbone skin only) ----------------
def region_of(c):
    return (cv2.dilate(c.astype(np.uint8), np.ones((13, 13), np.uint8)) > 0) & REG
ER = region_of(ARM_L) | region_of(ARM_R) | region_of(BELLY) | region_of(NECK)
# reject edit pixels that are new dark ink blobs not in T5 (its invented tattoo strokes on the hips)
Eg = E.mean(2); Esat = E.max(2) - E.min(2)
tat_new = (Eg < Lc * 0 + gray - 35) & (Esat < 45) & BELLY & ((XX < 880) | (XX > 1020)) & (YY > 1075)
tat_new = cv2.dilate(tat_new.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
ER &= ~tat_new
# T5's own hip tattoos (dark grey ink at the belt line): protected, stay T5
tattoo = (BELLY | (cv2.dilate(BELLY.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0)) & (box(730, 1110, 830, 1185) | box(1080, 1110, 1190, 1185)) \
    & (((R - B) < 20) | (gray < 150))
tattoo = cv2.dilate(tattoo.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
ER &= ~tattoo
# the edit's elbow crook is a hard V notch: keep T5 there (a gentle crease is painted in code below)
ER_a = gblur(cv2.erode(ER.astype(np.uint8), np.ones((3, 3), np.uint8)), 2.0) * ER
for (ex, ey) in ((592, 948), (1312, 964)):
    ER_a *= 1 - np.clip((1.0 - np.sqrt((XX - ex) ** 2 + (YY - ey) ** 2) / 50.0) * 2.5, 0, 1)
# remove the edit's colour cast per region (match T5's base skin), so the body stays as pale as his face
Elab = rgb2lab(E / 255.0); Tlab = rgb2lab(T / 255.0)
for comp in (ARM_L, ARM_R, BELLY, NECK):
    m = comp & (Tlab[..., 0] > 80) & (Elab[..., 0] > 80)
    sh = np.median(Tlab[m], 0) - np.median(Elab[m], 0)
    print('edit cast fix', np.round(sh, 2))
    reg = region_of(comp)
    Elab[reg] += sh
E = np.clip(lab2rgb(Elab) * 255, 0, 255).astype(np.float32)
# neck: the edit's sternum wedge is too black and its strokes too hard: soften to 70% and cap darkening
neck_reg = region_of(NECK)
OUT = T.copy()
diff = E - T
lum_d = diff.mean(2, keepdims=True)
capped = np.where(lum_d < -45, diff * (-45 / np.minimum(lum_d, -1e-3)), diff)
d_use = np.where(neck_reg[..., None], 0.45 * capped, diff)
# belly: drop the edit's small isolated dark dashes (they read as scratches), keep its soft groove/navel shading
Tl, El = T.mean(2), E.mean(2)
Dk = np.clip(Tl - El, 0, 255).astype(np.float32)
th = Dk - cv2.morphologyEx(Dk, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
dash = (th > 16) & region_of(BELLY) & ((XX - 946) ** 2 + (YY - 1095) ** 2 > 40 ** 2)
dash = gblur(cv2.dilate(dash.astype(np.uint8), np.ones((5, 5), np.uint8)), 1.5)
d_use = d_use * (1 - np.clip(dash * 1.5, 0, 1))[..., None]
# belly: cap the edit's pale rim stripe (lightening) to a gentle +16 levels
lum_u = d_use.mean(2, keepdims=True)
d_use = np.where(region_of(BELLY)[..., None] & (lum_u > 16), d_use * (16 / np.maximum(lum_u, 1e-3)), d_use)
OUT = OUT + ER_a[..., None] * d_use
# the edit redrew the ring edges slightly differently: keep T5 in a feathered band around the metal
near_metal = cv2.dilate(metal.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(np.float32)
nm_a = gblur(near_metal, 1.5) * near_metal
OUT = OUT + nm_a[..., None] * (T - OUT)
save_mask(ER_a, 'edit_alpha.png')

# ---------------- 2. skin gradient remap (warm, lighter shadows) on all body skin ----------------
def tolab(c): return rgb2lab(np.asarray(c, np.float32)[None, None] / 255.0)[0, 0]
srcL = np.array([0, 48, 59.3, 69.3, 74.9, 81.9, 86.7, 91.0, 100])
dstL = np.array([0, 48, 64.5, 74.0, 78.0, 83.0, 86.7, 91.0, 100])
src_ab = [tolab(hexc('#af857d'))[1:], tolab(hexc('#d19d92'))[1:], tolab(hexc('#dcaea2'))[1:],
          tolab(hexc('#e9c4b6'))[1:], tolab(hexc('#f1d3c5'))[1:]]
tgt_ab = [tolab(hexc('#dc9888'))[1:], tolab(hexc('#ecbfae'))[1:], tolab(hexc('#ecbfae'))[1:] * 0.6 + tolab(hexc('#f1d3c5'))[1:] * 0.4,
          tolab(hexc('#e9c4b6'))[1:], tolab(hexc('#f1d3c5'))[1:]]   # no hue shift at base values: he stays pale
abL = np.array([59.3, 69.3, 74.9, 81.9, 86.7])
lab2 = rgb2lab(np.clip(OUT, 0, 255) / 255.0)
L2 = lab2[..., 0]
off_a = 0.8 * np.interp(L2, abL, [t[0] - s[0] for t, s in zip(tgt_ab, src_ab)])
off_b = 0.8 * np.interp(L2, abL, [t[1] - s[1] for t, s in zip(tgt_ab, src_ab)])
fade = np.clip((L2 - 48) / 8, 0, 1)            # lines (L<48) untouched
bw = (cv2.dilate(BODY.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0) & REG
bw_a = gblur(bw, 1.5) * bw
newL = np.interp(L2, srcL, dstL)
lab3 = lab2.copy()
k = fade * bw_a
lab3[..., 0] = L2 + k * (newL - L2)
lab3[..., 1] = lab2[..., 1] + k * off_a
lab3[..., 2] = lab2[..., 2] + k * off_b
OUT = np.clip(lab2rgb(lab3) * 255, 0, 255).astype(np.float32)

# soften shadow edges (airbrush) on skin only, away from lines
Lnow = rgb2lab(OUT / 255.0)[..., 0]
lineish = (Lnow < 60) & bw
near_line = cv2.dilate(lineish.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
sk = (bw & ~near_line & (Lnow >= 60)).astype(np.float32)
num = np.stack([gblur(OUT[..., c] * sk, 2.4) for c in range(3)], -1)
den = gblur(sk, 2.4)[..., None]
soft = num / np.maximum(den, 1e-4)
dist_line = cv2.distanceTransform((~near_line).astype(np.uint8), cv2.DIST_L2, 3)
sw = np.clip((dist_line - 1) / 3, 0, 1) * sk * np.where(HAND_L | HAND_R, 0.3, 0.6) * (den[..., 0] > 0.3)
OUT = OUT + sw[..., None] * (soft - OUT)

# ---------------- 3. line evening on body lines (head colour, crisper, slightly thinner) ----------------
# alpha of ink over local skin; unmix the ink colour, shift its hue to the head's line colour, then
# recomposite with a coverage eroded ~0.5 px per skin side (the grey-outline side is held, so contours
# never open a skin gap next to the sticker outline). Old lines are never morphologically thinned as pixels.
Lo = rgb2lab(OUT / 255.0)[..., 0]
sk2 = (bw & (Lo > 62)).astype(np.float32)
bg = np.stack([gblur(OUT[..., c] * sk2, 4) for c in range(3)], -1) / np.maximum(gblur(sk2, 4), 1e-4)[..., None]
Lbg = rgb2lab(np.clip(bg, 0, 255) / 255.0)[..., 0]
a = np.clip((Lbg - Lo) / np.maximum(Lbg - 8.0, 1), 0, 1)
hold = (cv2.dilate(outline.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0) | objects
a_ext = np.where(hold, 1.0, a).astype(np.float32)
a_er = cv2.erode(a_ext, np.ones((3, 3), np.uint8))
contour_zone = cv2.dilate(hold.astype(np.uint8), np.ones((13, 13), np.uint8)) > 0   # within 6 px of outline/objects
a_new = np.where(contour_zone, np.minimum(a, 0.62 * a + 0.38 * a_er), a)   # interior lines (creases, fingers) keep their weight
a_new = np.clip((a_new - 0.06) / 0.88, 0, 1)                    # crisper edge
au = np.maximum(a, 0.3)[..., None]
inkpix = np.clip((OUT - bg * (1 - au)) / au, 0, 255)
HEAD_INK, BODY_INK = hexc('#43191a'), hexc('#372420')           # measured medians (head lines, T5 body lines)
inkpix = np.clip(inkpix + 0.85 * (HEAD_INK - BODY_INK), 0, 255)
relined = bg * (1 - a_new[..., None]) + inkpix * a_new[..., None]
linezone = bw & (a > 0.10) & ~objects & ~(near_metal > 0) & ~tattoo & (gblur(sk2, 4) > 0.15)
lz = gblur(linezone, 0.6) * linezone
OUT = OUT + lz[..., None] * (relined - OUT)
save_mask(lz, 'line_zone.png')

# ---------------- painting helpers ----------------
def disc(cx, cy, rx, ry, feather_frac=0.33, ang=0.0):
    ca, sa = np.cos(np.radians(ang)), np.sin(np.radians(ang))
    x0, x1 = int(cx - 2 * max(rx, ry)), int(cx + 2 * max(rx, ry)) + 1
    y0, y1 = int(cy - 2 * max(rx, ry)), int(cy + 2 * max(rx, ry)) + 1
    m = np.zeros((H, W), np.float32)
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    u = ((xx - cx) * ca + (yy - cy) * sa) / rx; v = (-(xx - cx) * sa + (yy - cy) * ca) / ry
    d = np.sqrt(u * u + v * v)
    f = feather_frac
    val = np.clip((1 + f / 2 - d) / f, 0, 1); val = val * val * (3 - 2 * val)
    m[y0:y1, x0:x1] = val
    return m

skin_now = lambda A: ((A[..., 0] > 140) & (A[..., 0] >= A[..., 1]) & ((A[..., 0] - A[..., 2]) > 12)).astype(np.float32)

# ---------------- 4. flush ----------------
FL = hexc('#f08a80')
flush = np.zeros((H, W), np.float32)
def addf(m, op): global flush; flush = np.maximum(flush, m * op)
# face (18-25%)
addf(disc(899, 392, 27, 13, 0.65, -4), 0.18)     # image-left cheek
addf(disc(1012, 386, 34, 14, 0.65, -6), 0.19)    # image-right cheek
addf(disc(950, 382, 15, 7, 0.45), 0.19)          # nose bridge (under the freckle band)
addf(disc(935, 393, 9, 7, 0.45), 0.21)           # nose tip
addf(disc(1074, 362, 8, 26, 0.45, 8), 0.20)      # ear rim (image-right ear)
addf(disc(1058, 398, 7, 7, 0.45), 0.20)          # lobe around the hoop
addf(disc(858, 425, 6, 8, 0.45), 0.18)           # image-left lobe by the hoop
# arms/elbows (15-22%)
addf(disc(566, 928, 20, 28, 0.4, 35), 0.19); addf(disc(598, 952, 13, 11, 0.4), 0.13)
addf(disc(1366, 930, 20, 28, 0.4, -35), 0.19); addf(disc(1324, 958, 13, 11, 0.4), 0.13)
# wrists just below cuffs (faint)
addf(disc(352, 1262, 30, 11, 0.5, -35), 0.12); addf(disc(1548, 1262, 30, 11, 0.5, 35), 0.12)
# knuckles / finger joints / fingertips (small discs)
for (x, y, r) in [(212, 1302, 7), (246, 1297, 7), (285, 1316, 7), (322, 1336, 6),
                  (186, 1350, 5), (229, 1360, 5), (266, 1370, 5), (305, 1374, 5),
                  (1612, 1304, 7), (1650, 1306, 7), (1690, 1316, 7), (1722, 1330, 6),
                  (1617, 1350, 5), (1660, 1356, 5), (1705, 1360, 5), (1742, 1346, 5)]:
    addf(disc(x, y, r * 1.2, r, 0.9), 0.14)
# fingertips: skin right next to the nails and at finger ends
nails = objects & (box(130, 1330, 340, 1450) | box(1590, 1360, 1780, 1420)) & (gray < 60)
tipzone = gblur(cv2.dilate(nails.astype(np.uint8), np.ones((11, 11), np.uint8)), 3) * (HAND_L | HAND_R)
for (x, y) in [(163, 1398), (218, 1432), (272, 1424), (318, 1396), (1770, 1355), (1740, 1388), (1682, 1402), (1612, 1392)]:
    tipzone = np.maximum(tipzone, disc(x, y, 6, 6, 0.5))
flush = np.maximum(flush, tipzone * 0.17)
# belly: one faint wash at the navel, the lower-belly fold above the belt, hip points at the belt line
addf(disc(948, 1102, 30, 34, 0.5), 0.10)
addf(disc(951, 1170, 150, 15, 0.5), 0.17)
addf(disc(772, 1162, 26, 20, 0.45), 0.16); addf(disc(1132, 1162, 26, 20, 0.45), 0.16)
fl_mask = (FACE | (BODY & (YY > 500))).astype(np.float32)
sk_now = skin_now(OUT)
flush = flush * fl_mask * gblur(sk_now, 0.8) * sk_now
flush[EYES | NOSE_STUD | BROW_STUD | metal] = 0
OUT = OUT + flush[..., None] * (FL - OUT)
save_mask(flush * 4, 'flush.png')

# ---------------- 5. freckles ----------------
FRK = {'light': hexc('#f0a08c'), 'norm': hexc('#de877d'), 'dark': hexc('#bd6763')}
SS = 4
def render_dots(dots, base, region_box):
    """dots: list of (x, y, diam, colour, alpha, angle, ecc). Multiply-blend against base colour."""
    x0, y0, x1, y1 = region_box
    w, h = (x1 - x0) * SS, (y1 - y0) * SS
    acc_a = np.zeros((h, w), np.float32); acc_c = np.zeros((h, w, 3), np.float32)   # acc_c is premultiplied
    for (x, y, d, col, al, ang, ecc) in dots:
        m = np.zeros((h, w), np.uint8)
        c = (int(round((x - x0) * SS)), int(round((y - y0) * SS)))
        ax = (max(1, int(round(d * SS / 2 * ecc))), max(1, int(round(d * SS / 2 / ecc))))
        cv2.ellipse(m, c, ax, ang, 0, 360, 255, -1, cv2.LINE_AA)
        if d >= 6.5:   # larger irregular ones: union of two offset blobs
            c2 = (c[0] + int(d * SS * 0.25), c[1] - int(d * SS * 0.12))
            cv2.ellipse(m, c2, (int(ax[0] * 0.7), int(ax[1] * 0.7)), ang + 40, 0, 360, 255, -1, cv2.LINE_AA)
        mf = gblur(m / 255.0, SS * 0.45) * al
        acc_c = acc_c * (1 - mf[..., None]) + col * mf[..., None]
        acc_a = acc_a + mf * (1 - acc_a)
    a = cv2.resize(acc_a, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
    num = cv2.resize(acc_c, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
    col = num / np.maximum(a[..., None], 1e-5)
    full_a = np.zeros((H, W), np.float32); full_c = np.zeros((H, W, 3), np.float32)
    full_a[y0:y1, x0:x1] = a; full_c[y0:y1, x0:x1] = col
    return full_a, full_c

def sample(n_target, density, bx, min_gap, size_fn, tries=6000):
    x0, y0, x1, y1 = bx; pts = []
    for _ in range(tries):
        if len(pts) >= n_target: break
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        p = density(x, y)
        if rng.uniform() > p: continue
        d = size_fn(p)
        if any((x - q[0]) ** 2 + (y - q[1]) ** 2 < ((d + q[2]) / 2 * min_gap) ** 2 for q in pts): continue
        pts.append((x, y, d, p))
    return pts

def colour_pick(p):
    u = rng.uniform()
    if p < 0.35: return FRK['light'] if u < 0.75 else FRK['norm']
    return FRK['light'] if u < 0.3 else (FRK['norm'] if u < 0.85 else FRK['dark'])

def face_density(x, y):
    # band under the eyes, across the nose bridge; lid line rises from y~363 (image-left) to ~352 (image-right)
    lid = np.interp(x, [870, 930, 960, 1060], [364, 366, 358, 352])
    yc = lid + 21; sy = 8.0
    if y < lid + 8: return 0.0
    px = np.exp(-((x - 950) / 50.0) ** 2)
    py = np.exp(-((y - yc) / sy) ** 2)
    if x < 862 or x > 1058 or y > 412: return 0.0
    return float(px * py)

def size_from_p(p):
    d = float(np.clip(rng.lognormal(np.log(3.9), 0.25), 2.5, 6.0))
    return d * (0.65 + 0.35 * p)

dots = []
cand = [c for c in sample(44, face_density, (862, 360, 1060, 412), 2.6, size_from_p) if c[3] > 0.06]
face_ok = skin_now(OUT) * (~(EYES | NOSE_STUD | BROW_STUD)) * box(830, 230, 1100, 470)
face_dots = []
for (x, y, d, p) in cand:
    xi, yi = int(round(x)), int(round(y))
    if face_ok[yi, xi] < 0.5: continue          # under hair / on lines: skip the centre; edges get cut by the mask
    face_dots.append((x, y, d, colour_pick(p), 0.62 + 0.3 * p, rng.uniform(0, 180), rng.uniform(1.0, 1.25)))
# two larger irregular ones on the cheeks, a few small ones at the nose tip
face_dots += [(990, 376, 7.5, FRK['norm'], 0.75, 20, 1.15), (905, 382, 7.0, FRK['light'], 0.72, 70, 1.1)]
face_dots += [(941, 388, 2.6, FRK['light'], 0.7, 0, 1.0), (944, 396, 2.8, FRK['norm'], 0.65, 0, 1.1)]
print('face freckles placed', len(face_dots))
fa, fc = render_dots(face_dots, None, (840, 340, 1080, 430))
face_clip = gblur(face_ok, 0.6) * face_ok
fa = fa * face_clip
fa[EYES | NOSE_STUD | BROW_STUD] = 0
BASEF = hexc('#f9e1d5')
OUT = OUT * (1 - fa[..., None]) + (OUT * fc / BASEF) * fa[..., None]
face_frk_mask = fa > 0.02

# body freckles
body_dots = []
def arm_dots(p0, p1, width, n, seed_skin):
    p0, p1 = np.array(p0, float), np.array(p1, float); ax = p1 - p0; L = np.linalg.norm(ax); ax /= L; nrm = np.array([-ax[1], ax[0]])
    out = []; tries = 0
    while len(out) < n and tries < 4000:
        tries += 1
        t = rng.exponential(0.16)
        if t > 0.55: continue
        s = rng.uniform(-1, 1)
        pt = p0 + ax * t * L + nrm * s * width
        xi, yi = int(pt[0]), int(pt[1])
        if not seed_skin[yi, xi]: continue
        p = np.exp(-t / 0.2) * (1 - 0.4 * abs(s))
        d = float(np.clip(rng.lognormal(np.log(4.2), 0.22), 3.0, 6.0)) * (0.8 + 0.2 * p)
        if any((pt[0] - q[0]) ** 2 + (pt[1] - q[1]) ** 2 < (2.2 * (d + q[2]) / 2) ** 2 for q in out): continue
        out.append((pt[0], pt[1], d, colour_pick(p * 0.45), 0.34 + 0.2 * p, rng.uniform(0, 180), rng.uniform(1, 1.3)))
    return out
sk_body = (skin_now(OUT) > 0) & bw & ~near_line
body_dots += arm_dots((655, 846), (330, 1230), 42, 9, sk_body & ARM_L)
body_dots += arm_dots((1262, 852), (1560, 1230), 40, 8, sk_body & ARM_R)
for (x, y, d) in [(889, 536, 2.8), (896, 552, 3.2), (1006, 538, 3.0), (1014, 556, 2.6), (884, 562, 2.5),
                  (944, 578, 2.8), (958, 586, 2.5), (936, 590, 2.6),
                  (342, 1282, 2.5), (1586, 1288, 2.6)]:
    body_dots.append((x, y, d, FRK['light'], 0.36, rng.uniform(0, 180), 1.1))
print('body freckles placed', len(body_dots))
ba, bc = render_dots(body_dots, None, (100, 500, 1840, 1460))
bclip = gblur(sk_body.astype(np.float32), 0.6) * sk_body
ba = ba * bclip
BASEB = hexc('#f1d3c5')
OUT = OUT * (1 - ba[..., None]) + (OUT * bc / BASEB) * ba[..., None]
body_frk_mask = ba > 0.02

# ---------------- 6. abdomen extras: navel depth, ring shadows, iliac lines, rim light, glints ----------------
belly_sk = (BELLY & ~metal).astype(np.float32)
def mult(mask, col, op):
    global OUT
    m = mask * op
    OUT = OUT * (1 - m[..., None]) + (OUT * col / 255.0) * m[..., None]
# warm deep halo + near-black interior, partly hidden by the bead (metal stays T5)
mult(disc(946, 1096, 15, 22, 0.6) * belly_sk, hexc('#dc9888'), 0.35)
mult(disc(946, 1097, 7, 12, 0.35) * belly_sk, hexc('#3a1a1c'), 0.92)
mult(disc(946, 1088, 9, 4, 0.6) * belly_sk, hexc('#7a3f3a'), 0.55)       # shadow under the overhanging upper rim
lower_rim = disc(946, 1113, 8, 3, 0.6) * belly_sk
OUT = OUT + (lower_rim * 0.25)[..., None] * (hexc('#f6d6c8') - OUT)       # lighter lower rim
# contact shadow under the upper ball; drop shadow of the ring 3 px down
ball = box(934, 1064, 955, 1084) & metal
mult(gblur(np.roll(ball, 2, 0), 1.2) * belly_sk * (~ball), hexc('#b8746a'), 0.55)
ringm = box(915, 1086, 980, 1148) & metal
drop = gblur(np.roll(np.roll(ringm, 3, 0), 1, 1).astype(np.float32), 1.8) * belly_sk * (~ringm)
mult(drop, hexc('#c98276'), 0.45)

# iliac (V) lines: thin interior weight, broken, tapered; highlight ridge inside, warm shade outside
def bez(p0, p1, p2, n=80):
    t = np.linspace(0, 1, n)[:, None]
    return (1 - t) ** 2 * np.array(p0) + 2 * (1 - t) * t * np.array(p1) + t ** 2 * np.array(p2)
def stroke(pts, wmax, gaps=((0.46, 0.56),), segs=None):
    m = np.zeros((H * 2, W * 2), np.uint8); n = len(pts)
    for i in range(n - 1):
        t = i / (n - 1)
        if segs is not None:
            sg = [(a0, a1) for a0, a1 in segs if a0 <= t <= a1]
            if not sg: continue
            a0, a1 = sg[0]; tt = (t - a0) / (a1 - a0)
            w = wmax * np.sin(np.pi * tt) ** 1.2
        else:
            if any(g0 <= t <= g1 for g0, g1 in gaps): continue
            w = wmax * np.sin(np.pi * min(max(t, 0.02), 0.98)) ** 0.8
        if w < 0.3: continue
        a, b = (pts[i] * 2).astype(int), (pts[i + 1] * 2).astype(int)
        cv2.line(m, tuple(a), tuple(b), 255, max(1, int(round(w * 2))), cv2.LINE_AA)
    return cv2.resize(m.astype(np.float32) / 255.0, (W, H), interpolation=cv2.INTER_AREA)
for side in (-1, 1):
    cx = 946
    p0 = (cx + side * 150, 1102); p1 = (cx + side * 141, 1144); p2 = (cx + side * 114, 1172)
    pts = bez(p0, p1, p2)
    ridge = stroke(bez((p0[0] - side * 5, p0[1] + 2), (p1[0] - side * 6, p1[1]), (p2[0] - side * 5, p2[1])), 3.0, gaps=())
    shade = stroke(bez((p0[0] + side * 6, p0[1]), (p1[0] + side * 7, p1[1]), (p2[0] + side * 6, p2[1])), 5.0, gaps=())
    sk_b = belly_sk * (skin_now(OUT) > 0)
    OUT = OUT + (gblur(ridge, 2.0) * 0.38 * sk_b)[..., None] * (hexc('#fbe8dc') - OUT)
    mult(gblur(shade, 4.0) * sk_b, hexc('#dc9888'), 0.55)
    ln = stroke(pts, 1.5, segs=((0.10, 0.42), (0.52, 0.90))) * sk_b
    OUT = OUT + (ln * 0.40)[..., None] * (hexc('#4a2624') - OUT)
# warm shade band under the tee hem (as in ref1), soft-edged
tee_above = objects & box(700, 1000, 1220, 1080)
dhem = cv2.distanceTransform((~tee_above).astype(np.uint8), cv2.DIST_L2, 5)
hem = np.clip(1 - dhem / 11.0, 0, 1) ** 1.5 * belly_sk * (skin_now(OUT) > 0) * (YY < 1085)
mult(gblur(hem, 1.5), hexc('#ecbfae'), 0.55)
# crescent highlight under the navel (below the ring) + 3 tiny cream glints
cres = np.clip(disc(946, 1150, 22, 7, 0.7) - disc(946, 1146, 20, 6, 0.7), 0, 1) * belly_sk
OUT = OUT + (cres * 0.35)[..., None] * (hexc('#fcf0ce') - OUT)
for (x, y, rx, ry, ang) in [(1036, 1146, 4.5, 1.5, -15), (1043, 1144, 1.0, 1.0, 0), (1047, 1142.5, 0.8, 0.8, 0),
                            (420, 1040, 4, 1.4, -50)]:
    g = disc(x, y, rx, ry, 0.8, ang) * (BELLY | ARM_L) * (skin_now(OUT) > 0)
    OUT = OUT + (g * 0.32)[..., None] * (hexc('#f9e2c8') - OUT)

# ---------------- 7. hard protections ----------------
allowed = (REG | FACE | (cv2.dilate(FACE.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0)).astype(np.float32)
OUT = T + allowed[..., None] * (OUT - T)
OUT[EYES] = T[EYES]
# metal edges: carry the surrounding skin change into anti-aliased edge pixels by their skin fraction
band = cv2.dilate(metal.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
outside = (~band & BELLY).astype(np.float32)
dsm = np.stack([gblur((OUT[..., c] - T[..., c]) * outside, 3) for c in range(3)], -1) / np.maximum(gblur(outside, 3), 1e-4)[..., None]
fsk = np.clip(((R - B) - 12) / 26.0, 0, 1)[..., None]
OUT = np.where(band[..., None], T + fsk * dsm, OUT)
OUT[objects] = T[objects]
OUT[outline] = T[outline]
OUT[tattoo] = T[tattoo]
bgpx = (np.abs(R - B) < 6) & (Ti.max(2) < 32)
OUT[bgpx] = T[bgpx]
OUT = np.clip(np.round(OUT), 0, 255).astype(np.uint8)

np.save(os.path.join(WORK, 'face_frk_mask.npy'), face_frk_mask)
np.save(os.path.join(WORK, 'flush_mask.npy'), flush > 0.01)
np.save(os.path.join(WORK, 'EYES.npy'), EYES)
Image.fromarray(OUT).save(os.path.join(DET, 'cand_A.png'), optimize=True)   # PIL writes no text/exif chunks
print('wrote cand_A.png', OUT.shape)
