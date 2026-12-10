"""Candidate B build: model-first (seedream edit of T5), composited back onto T5 with code passes.
Run from new_body/detail/B. Writes work/cand_B_raw.png and work/masks.npz."""
import numpy as np, cv2, json
from PIL import Image
import scipy.ndimage as nd

rng = np.random.default_rng(7)
T = np.array(Image.open('../../tall5/T5.png').convert('RGB')).astype(np.float32)
S = np.array(Image.open('work/reg_seedream-v5-5-edit.png').convert('RGB')).astype(np.float32)
H, W = T.shape[:2]
yy, xx = np.mgrid[0:H, 0:W]

def skinmask(A):
    R, G, B = A[..., 0], A[..., 1], A[..., 2]
    return (R > 150) & (R - B > 12) & (R >= G)

def hexc(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32)

def disc(cx, cy, rx, ry, feather):
    """soft ellipse alpha in [0,1]; feather = fraction of radius used for the soft edge"""
    d = np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)
    return np.clip((1 - d) / max(feather, 1e-3), 0, 1)

def blend(C, col, a):
    a = a[..., None]
    return C * (1 - a) + col * a

def to_lab(A):
    return cv2.cvtColor(np.clip(A, 0, 255).astype(np.uint8), cv2.COLOR_RGB2LAB).astype(np.float32)

def from_lab(L):
    return cv2.cvtColor(np.clip(L, 0, 255).astype(np.uint8), cv2.COLOR_LAB2RGB).astype(np.float32)

skT = skinmask(T)
# ---------------- 1. body skin mask (below the choker) ----------------
NECK_Y = 541  # below choker bottom edge
k9 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
Ms = cv2.morphologyEx(skT.astype(np.uint8), cv2.MORPH_CLOSE, k9).astype(bool)
Ms &= yy >= NECK_Y
# drop tiny specks
lab, n = nd.label(Ms); sizes = nd.sum(Ms, lab, range(1, n + 1))
Ms = np.isin(lab, 1 + np.where(sizes > 400)[0])
# protect: navel ring (non-skin pixels in its box), hip tattoos, nails, cuffs (all non-skin T5 pixels inside closing)
nonskin = ~skT
ringbox = (xx >= 912) & (xx <= 982) & (yy >= 1062) & (yy <= 1146)
rgeo = (disc(944, 1075, 9.5, 9.5, 0.01) > 0) | (disc(945, 1097, 10, 10, 0.01) > 0)
rr = np.sqrt((xx - 945) ** 2 + (yy - 1121) ** 2); rgeo |= (rr > 11) & (rr < 26.5)
Lt = T.mean(-1)
dev = (np.abs(Lt - 213) > 9) | ((T[..., 0] - T[..., 2]) < 40)
ring = rgeo & dev & ringbox
ring = cv2.morphologyEx(ring.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)).astype(bool)
hl_, nh_ = nd.label(~ring & ringbox)
for i in range(1, nh_ + 1):
    if (hl_ == i).sum() < 40: ring |= hl_ == i
ring = cv2.dilate(ring.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & ringbox & (rgeo | cv2.dilate(rgeo.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool))
tatbox = (((xx >= 735) & (xx <= 825)) | ((xx >= 1065) & (xx <= 1165))) & (yy >= 1120) & (yy <= 1190)
tattoo = tatbox & (T.mean(-1) > 50) & (T.mean(-1) < 200) & ((T[..., 0] - T[..., 2]) < 42)
tattoo = cv2.morphologyEx(tattoo.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)).astype(bool)
tattoo = cv2.dilate(tattoo.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & tatbox
# anything T5 has that is very dark and wide inside Ms (nails, cuff edges) stays T5
dark = T.mean(-1) < 70
dt = nd.distance_transform_edt(dark)
lab, n = nd.label(dark)
wide = np.zeros(n + 1, bool)
if n:
    mx = nd.maximum(dt, lab, range(1, n + 1)); wide[1:] = np.array(mx) > 3.6
widedark = wide[lab] & dark
widedarkP = cv2.dilate(widedark.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
protect = ring | tattoo | widedarkP
Mb = Ms & ~widedarkP
# soft edge 1 px
Mbf = cv2.GaussianBlur(Mb.astype(np.float32), (0, 0), 0.8) * Ms
Mbf[widedarkP] = 0
# keep his base value: per-region global Lab shift of the model's skin toward T5's lit skin
# (full L shift, 60% of the a*/b* shift, so the model's warmer shadows stay warmer than T5's)
LabS = to_lab(S); LabT = to_lab(T)
regions = {'neck': yy < 640, 'armL': (xx < 760) & (yy >= 640) & (yy < 1160), 'armR': (xx > 1180) & (yy >= 640) & (yy < 1160),
           'handL': (xx < 520) & (yy >= 1160), 'handR': (xx > 1380) & (yy >= 1160),
           'belly': (xx >= 690) & (xx <= 1200) & (yy >= 1040) & (yy < 1200)}
skS = skinmask(S)
match = {}
for nm, rg in regions.items():
    sel = rg & Mb & skT & skS
    if sel.sum() < 200: continue
    lit = sel & (LabT[..., 0] > np.percentile(LabT[..., 0][sel], 40))
    d = np.median(LabT[lit] - LabS[lit], 0)
    d[1:] *= 0.6
    LabS[rg & Ms] += d
    match[nm] = np.round(d, 1).tolist()
S = from_lab(LabS)
C = T * (1 - Mbf[..., None]) + S * Mbf[..., None]
objs = ring | tattoo
navel_zone = (disc(944, 1088, 22, 21, 0.01) > 0)
wipe = (cv2.dilate(objs.astype(np.uint8), np.ones((11, 11), np.uint8)).astype(bool) | navel_zone) & Ms
C = cv2.inpaint(np.clip(C, 0, 255).astype(np.uint8), wipe.astype(np.uint8), 7, cv2.INPAINT_TELEA).astype(np.float32)
C[~Ms] = T[~Ms]

# ---------------- 2. calm the model's extras on skin ----------------
Lab = to_lab(C)
def calm(region, keep_a=0.45, keep_L=0.5, sigma=10):
    """pull local a*/L* bumps toward a blurred base (turns hard blotches into faint flush)"""
    global Lab
    w = (region & Ms).astype(np.float32)
    for ch, keep in ((1, keep_a), (0, keep_L)):
        X = Lab[..., ch]
        num = cv2.GaussianBlur(X * w, (0, 0), sigma); den = cv2.GaussianBlur(w, (0, 0), sigma) + 1e-4
        base = num / den
        ex = X - base
        sel = (ex > 0) if ch == 1 else (ex < 0)
        Lab[..., ch] = np.where(sel & (w > 0), base + keep * ex, X)
hands = ((xx < 480) | (xx > 1440)) & (yy > 1160) & (yy < 1460)
calm(hands, keep_a=0.2, keep_L=0.3, sigma=9)
calm((yy < 640), keep_a=0.55, keep_L=0.45, sigma=4)  # neck/collarbone: soften the model's scratchy strokes
# belly: remove most of the wet-looking sheen streaks (L* bumps above base, low chroma)
belly = (xx > 690) & (xx < 1200) & (yy > 1055) & (yy < 1185)
w = (belly & Ms & ~protect).astype(np.float32)
X = Lab[..., 0]
base = cv2.GaussianBlur(X * w, (0, 0), 5) / (cv2.GaussianBlur(w, (0, 0), 5) + 1e-4)
ex = X - base
Lab[..., 0] = np.where((w > 0) & (ex > 3), base + 0.2 * ex, X)
C = from_lab(Lab) * Ms[..., None] + C * (~Ms[..., None])
C[widedarkP] = T[widedarkP]

# ---------------- 3. belly depth (section 5) ----------------
skC = Ms & ~widedarkP
# hem shadow band and belt-top shade per column
hem = np.full(W, -1); belt = np.full(W, -1)
for x in range(690, 1200):
    ys = np.where(skC[1040:1200, x])[0]
    if len(ys): hem[x] = ys.min() + 1040; belt[x] = ys.max() + 1040
shade = hexc('#e3ab9a'); deep = hexc('#dc9888')
a = np.zeros((H, W), np.float32)
for x in range(690, 1200):
    if hem[x] > 0:
        d = yy[hem[x]:hem[x] + 16, x] - hem[x]
        a[hem[x]:hem[x] + 16, x] = 0.42 * (1 - d / 16.0) ** 1.6
a = cv2.GaussianBlur(a, (0, 0), 1.5) * skC
C = blend(C, shade, a)
# linea alba: short soft groove from hem to navel top (navel ~ y 1078 at x 944)
g = disc(945, 1067, 3.2, 11, 0.7) * 0.30
C = blend(C, deep, g * skC)
# lower belly roundness: faint crescent highlight under the ring and soft side shade
C = blend(C, hexc('#fbe6d8'), (disc(944, 1150, 46, 12, 1.0) * 0.18) * (yy > 1145) * skC)
# iliac / V lines: thin broken warm strokes, gentle, under the tattoos (tattoos are re-pasted later)
ink = hexc('#502726')
def stroke(pts, w0, op, n=200, breaks=()):
    pts = np.array(pts, np.float32); t = np.linspace(0, 1, n)
    # quadratic bezier
    P = ((1 - t) ** 2)[:, None] * pts[0] + (2 * (1 - t) * t)[:, None] * pts[1] + (t ** 2)[:, None] * pts[2]
    acc = np.zeros((H, W), np.float32)
    x0, y0 = P.min(0).astype(int) - 6; x1, y1 = P.max(0).astype(int) + 6
    sub_y, sub_x = np.mgrid[y0:y1, x0:x1]
    for i, (px, py) in enumerate(P):
        ti = t[i]
        if any(b0 <= ti <= b1 for b0, b1 in breaks):
            continue
        taper = np.sin(np.pi * ti) ** 0.7
        r = max(0.35, w0 / 2 * taper)
        d = np.sqrt((sub_x - px) ** 2 + (sub_y - py) ** 2)
        acc[y0:y1, x0:x1] = np.maximum(acc[y0:y1, x0:x1], np.clip(r + 0.5 - d, 0, 1) * (0.35 + 0.65 * taper))
    return acc * op
# lit flank rim (image-right flank), cool pale, inside the contour
rim = np.zeros((H, W), np.float32)
for y in range(1060, 1180):
    xs_ = np.where(skC[y, 1000:1200])[0]
    if len(xs_):
        xr = xs_.max() + 1000
        rim[y, xr - 6:xr - 2] = 0.30
rim = cv2.GaussianBlur(rim, (0, 0), 1.0) * skC
C = blend(C, hexc('#e6eef2'), rim)

# ---------------- 4. code freckles/flush on the face (T5 face pixels, eyes excluded) ----------------
eyes = np.zeros((H, W), bool)
eyes[312:362, 962:1064] = True   # his left eye (image right) incl. lashes and wing
eyes[322:370, 864:934] = True    # his right eye (image left)
brow_stud = disc(1034, 284, 9, 9, 0.01) > 0
nose_stud = np.zeros((H, W), bool); nose_stud[383:410, 918:940] = True
face_box = (xx > 840) & (xx < 1100) & (yy > 225) & (yy < 500)
skF = skT & face_box
skF_er = cv2.erode(skF.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
clear = cv2.dilate((eyes | brow_stud | nose_stud).astype(np.uint8), np.ones((7, 7), np.uint8)).astype(bool)
flush_col = hexc('#f08a80')
fa = np.zeros((H, W), np.float32)
for (cx, cy, rx, ry, op) in [(1000, 386, 36, 15, 0.24), (899, 392, 24, 14, 0.24), (941, 375, 16, 8, 0.20),
                              (932, 394, 9, 6, 0.20), (1073, 352, 10, 24, 0.20), (1062, 396, 7, 6, 0.18),
                              (852, 418, 6, 6, 0.15)]:
    fa = np.maximum(fa, disc(cx, cy, rx * 1.25, ry * 1.4, 0.75) * op)
fa *= skF & ~eyes
paintF = fa.copy()
C = blend(C, flush_col, fa)

def freckles(pts, cmask, clearmask):
    acc_a = np.zeros((H, W), np.float32); acc_c = np.zeros((H, W, 3), np.float32)
    cols = [hexc('#f0a08c'), hexc('#de877d'), hexc('#bd6763')]
    for (x, y, d, tone, op) in pts:
        if clearmask[int(round(y)), int(round(x))]:
            continue
        r = d / 2
        rx, ry = r * rng.uniform(0.85, 1.15), r * rng.uniform(0.8, 1.1)
        al = np.clip((1 - np.sqrt(((xx[int(y)-6:int(y)+7, int(x)-6:int(x)+7] - x) / rx) ** 2 +
                                  ((yy[int(y)-6:int(y)+7, int(x)-6:int(x)+7] - y) / ry) ** 2)) / 0.45, 0, 1) * op
        sl = (slice(int(y) - 6, int(y) + 7), slice(int(x) - 6, int(x) + 7))
        upd = al > acc_a[sl]
        acc_a[sl] = np.where(upd, al, acc_a[sl]); acc_c[sl] = np.where(upd[..., None], cols[tone], acc_c[sl])
    acc_a *= cmask
    return acc_a, acc_c

def sample(n, fn_w, box, min_d):
    x0, y0, x1, y1 = box; pts = []
    tries = 0
    while len(pts) < n and tries < 20000:
        tries += 1
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        if rng.uniform() > fn_w(x, y):
            continue
        if any((x - p[0]) ** 2 + (y - p[1]) ** 2 < min_d ** 2 for p in pts):
            continue
        pts.append((x, y))
    return pts

def face_w(x, y):
    # band under the eyes across the bridge, densest at bridge / inner cheeks
    by = np.exp(-((y - 380) / 11) ** 2)
    bx = np.exp(-((x - 948) / 62) ** 2)
    return by * (0.25 + 0.75 * bx)
fp = sample(34, face_w, (925, 364, 1050, 408), 7) + sample(22, lambda x, y: 0.9, (872, 374, 930, 410), 5.5)
pts = []
for (x, y) in fp:
    w = face_w(x, y)
    d = rng.choice([2.6, 3, 3.5, 4, 4.5, 5, 6, 8], p=[.08, .17, .2, .2, .15, .1, .06, .04])
    d = d * (0.65 + 0.35 * w)  # smaller and lighter at the edges
    tone = 0 if w < 0.35 else (2 if rng.uniform() < 0.08 else 1)
    op = 0.5 + 0.3 * w
    if x < 930:  # his right cheek sits in shadow: normal/dark tones so they read at the same strength
        tone = 2 if rng.uniform() < 0.25 else 1; op = 0.75; d = max(d, 3.0)
    pts.append((x, y, d, tone, op))
fr_a, fr_c = freckles(pts, skF_er & ~clear, clear)
C = C * (1 - fr_a[..., None]) + fr_c * fr_a[..., None]
paintF = np.maximum(paintF, fr_a)
nface = int(((fr_a > 0.2) & face_box).sum())

# ---------------- 5. body freckles (neck, notch, upper arms, hands) ----------------
skB = Ms & ~protect
skB_er = cv2.erode(skB.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
bpts = []
def add_cluster(box, n, wfn, dmin, light=True):
    for (x, y) in sample(n, wfn, box, dmin):
        w = wfn(x, y)
        d = rng.choice([2.5, 3, 3.5, 4, 5], p=[.2, .3, .25, .15, .1]) * (0.7 + 0.3 * w)
        bpts.append((x, y, d, 0 if (light or w < 0.5) else 1, 0.45 + 0.3 * w))
add_cluster((880, 545, 1010, 575), 5, lambda x, y: 0.8 * np.exp(-((abs(x - 945) - 45) / 18) ** 2), 9)  # neck sides
add_cluster((925, 575, 965, 600), 3, lambda x, y: 0.45, 8)  # sternum notch above collar
# upper arms below the sleeve hem: densest at the hem, fading by mid forearm
def arm_hem_rows(x0, x1):
    rows = []
    for x in range(x0, x1, 4):
        ys = np.where(skB[600:1000, x])[0]
        if len(ys): rows.append((x, ys.min() + 600))
    return rows
for (x0, x1) in ((540, 700), (1190, 1340)):
    rows = arm_hem_rows(x0, x1)
    if not rows:
        continue
    hy = np.median([r[1] for r in rows])
    add_cluster((x0, hy, x1, hy + 260), 9, lambda x, y, hy=hy: np.exp(-((y - hy) / 110) ** 2), 14, light=False)
# backs of hands: 2 tiny light dots each
add_cluster((260, 1250, 380, 1320), 2, lambda x, y: 0.7, 15)
add_cluster((1520, 1240, 1640, 1300), 2, lambda x, y: 0.7, 15)
br_a, br_c = freckles(bpts, skB_er, np.zeros((H, W), bool))
C = C * (1 - br_a[..., None]) + br_c * br_a[..., None]
# body flush: elbows, wrists below cuffs, knuckles/fingertips (faint), lower-belly fold, hip points
bfa = np.zeros((H, W), np.float32)
for (cx, cy, rx, ry, op) in [(944, 1168, 120, 10, 0.12), (790, 1160, 22, 12, 0.14), (1098, 1160, 22, 12, 0.14),
                              (944, 1100, 26, 24, 0.10)]:
    bfa = np.maximum(bfa, disc(cx, cy, rx, ry, 0.4) * op)
C = blend(C, flush_col, bfa * skB)

# ---------------- 6. line evening on the body (bring body lines to the head's weight/colour) ----------------
Lc = C.mean(-1)
region = cv2.dilate(Ms.astype(np.uint8), np.ones((15, 15), np.uint8)).astype(bool) & (yy >= NECK_Y + 4)
core = (Lc < 120) & region & ~widedark & ~cv2.dilate(protect.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
dtc = nd.distance_transform_edt(core)
lab, n = nd.label(core)
thin = np.zeros(n + 1, bool)
if n:
    thin[1:] = np.array(nd.maximum(dtc, lab, range(1, n + 1))) <= 3.4
lines = thin[lab] & core
inkm = cv2.dilate(lines.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool) & region & ~protect & ~widedark
paper = cv2.inpaint(np.clip(C, 0, 255).astype(np.uint8), (inkm & (Lc < 200)).astype(np.uint8), 4, cv2.INPAINT_TELEA).astype(np.float32)
Lp = paper.mean(-1)
alpha = np.clip((Lp - Lc) / np.maximum(Lp - 42, 20), 0, 1)
s0, s1 = 0.30, 0.92
a2 = np.clip((alpha - s0) / (s1 - s0), 0, 1); a2 = a2 * a2 * (3 - 2 * a2)
a2 = np.where(inkm, a2, 0)
# contour lines (next to the grey sticker outline) at full strength; interior form lines at ~80%, neck strokes lighter
gT = T.astype(np.float32)
grey_out = (np.abs(gT[..., 0] - gT[..., 1]) < 10) & (np.abs(gT[..., 1] - gT[..., 2]) < 10) & (gT.mean(-1) > 135) & (gT.mean(-1) < 205)
near_out = cv2.dilate(grey_out.astype(np.uint8), np.ones((11, 11), np.uint8)).astype(bool)
a2 = np.where(near_out, a2, 0.8 * a2)
a2 = np.where((yy < 640) & ~near_out, 0.55 * a2, a2)
headink = hexc('#4e2725')
newC = paper * (1 - a2[..., None]) + headink * a2[..., None]
C = np.where(inkm[..., None], newC, C)

# ---------------- 7. canon re-paste: everything T5 outside the body skin, eyes, ring, tattoos ----------------
keepT = ~cv2.dilate(Ms.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool) & ~face_box
keepT |= widedarkP | eyes
keepT &= ~(inkm)  # evened contour lines may sit on the 2 px band next to Ms
keepT |= widedarkP | eyes  # never touch these
# face box: T5 everywhere except where flush/freckles were painted
facekeep = face_box & (paintF <= 0.002)
keepT |= facekeep | eyes
C[keepT] = T[keepT]
objD = cv2.dilate(objs.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
Tinp = cv2.inpaint(T.astype(np.uint8), objD.astype(np.uint8), 5, cv2.INPAINT_TELEA).astype(np.float32)
# ring + tattoos back from T5 as solid shapes (1 px feather); the base skin already matches T5's value
ring_solid = (disc(944, 1075, 10.5, 10.5, 0.01) > 0) | (disc(945, 1097, 11, 11, 0.01) > 0) | ((rr > 11.5) & (rr < 27))
ring_solid &= ringbox
tat_solid = cv2.morphologyEx(tattoo.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
tat_solid = nd.binary_fill_holes(tat_solid)
beltT = cv2.dilate(((T.mean(-1) < 60) & tatbox).astype(np.uint8), np.ones((5, 3), np.uint8)).astype(bool)
tat_solid = (tat_solid & ~beltT) | (tat_solid & (T.mean(-1) < 60))
tat_solid = cv2.morphologyEx(tat_solid.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)).astype(bool)
solid = (ring_solid | tat_solid) & Ms
oa = cv2.GaussianBlur(solid.astype(np.float32), (0, 0), 0.7)
oa = np.where(cv2.dilate(solid.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool), oa, 0)
oa = np.maximum(oa, cv2.erode(solid.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32))
C = C * (1 - oa[..., None]) + T * oa[..., None]
# soft hand-over band: new skin eases into T5's skin over ~6 px around the pasted solids (no crisp pale rim)
band = np.clip(cv2.GaussianBlur(solid.astype(np.float32), (0, 0), 3.0) * 1.6, 0, 1) * (Ms & ~widedarkP) * ~solid
C = C * (1 - band[..., None]) + T * band[..., None]
# navel depth + ring shadows go on skin-coloured pixels only (fade out on the metal)
zone = (cv2.dilate(ring_solid.astype(np.uint8), np.ones((15, 15), np.uint8)).astype(bool) & ~ring_solid & skT)
Tref = np.median(T[zone], 0)
dv = np.abs(T - Tref).max(-1)
skW = np.where(ring_solid, 0.0, 1.0) * (Ms & ~widedarkP)
skSoft = np.where(ring_solid, np.clip(1 - (dv - 10) / 25.0, 0, 1), 1.0) * (Ms & ~widedarkP)
# navel: deep vertical oval mostly behind the hoop's ball, warm halo, shadow under the upper lip
C = blend(C, deep, disc(945, 1094, 15, 20, 0.95) * 0.30 * skSoft)
C = blend(C, hexc('#b86a60'), disc(945, 1092, 9, 12.5, 0.5) * 0.65 * skW)
C = blend(C, hexc('#3a1716'), disc(945, 1092, 6, 9, 0.45) * 0.92 * skW)
C = blend(C, hexc('#f3c7b4'), disc(945, 1108, 7, 2.2, 0.8) * 0.55 * skW)   # lighter lower rim
C = blend(C, hexc('#7a3a36'), disc(945, 1084.5, 8, 2.2, 0.7) * 0.55 * skW)  # overhang of the upper lip
ringM = ring.astype(np.float32)  # T5 metal
drop = nd.shift(cv2.GaussianBlur(ringM.astype(np.float32), (0, 0), 1.6), (3, 1), order=1)
C = blend(C, hexc('#a8605a'), np.clip(drop * 0.42, 0, 0.42) * skSoft * (1 - ringM))
C = blend(C, hexc('#8a4a46'), disc(944, 1085, 7, 2.6, 0.8) * 0.35 * skW)  # contact shadow under the top ball

out = np.clip(np.round(C), 0, 255).astype(np.uint8)
Image.fromarray(out).save('work/cand_B_raw.png')
np.savez_compressed('work/masks.npz', oa=oa, objs=objs, Ms=Ms, protect=protect, eyes=eyes, paintF=paintF, inkm=inkm, face_box=face_box, a2=a2)
json.dump({'face_freckles_left_of_930': int(sum(1 for p in pts if p[0] < 930)), 'skin_match_lab_shift': match, 'face_freckle_px': nface, 'n_face_freckles_placed': len(pts), 'n_body_freckles_placed': len(bpts)}, open('work/build_stats.json', 'w'))
print('ok', len(pts), len(bpts))
