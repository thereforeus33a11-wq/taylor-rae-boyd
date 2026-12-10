"""seg2.py: hard label map of his dressed front (one label per pixel).

usage: python3 seg2.py --flat body_flat.png --jpg body.jpg --masks DIR --boxes boxes.json --out WORKDIR

Mask decisions are made on the flat picture (the same art before JPEG, so 8 x 8 ringing does not confuse the colour
rules); the values the layers carry come from the decoded body.jpg (split.py). DIR holds the rig masks hair_white.png,
hair_black.png, hair_crimson.png (body.jpg frame). Writes WORKDIR/labels.npy (uint8), label_ids.json,
seg_overlay.png (1/2 size) and seg_counts.json.
"""
import argparse, json, os
import numpy as np, cv2
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument('--flat', required=True)
ap.add_argument('--jpg', required=True)
ap.add_argument('--masks', required=True)
ap.add_argument('--boxes', required=True)
ap.add_argument('--out', required=True)
args = ap.parse_args()
os.makedirs(args.out, exist_ok=True)
BX = json.load(open(args.boxes))

L = dict(BG=0, HAIR_BACK=1, SKIN=2, JEANS=4, TEE=5, PRINT=6, CHOKER=7, GLOVES_R=8, GLOVES_L=9, NAILS_R=10, NAILS_L=11,
         BOOTS_R=12, BOOTS_L=13, HAIR_FRONT=14, HAIR_STRAND=15,
         P_SEPTUM=20, P_BROW=21, P_VAMP_R=22, P_VAMP_L=23, P_HELIX_L=24, P_MIDHOOP_L=25, P_LOBE_L=26, P_RIM_R=27,
         P_LOBE_R=28, P_NAVEL=29)
UNL = 255

im = np.asarray(Image.open(args.flat).convert('RGB')).astype(np.float32)
H, W, _ = im.shape
R, G, B = im[..., 0], im[..., 1], im[..., 2]
val = im.mean(2)
chroma = im.max(2) - im.min(2)
yy, xx = np.mgrid[0:H, 0:W]
K3 = np.ones((3, 3), np.uint8)


def u8(m):
    return m.astype(np.uint8)


def poly(pts):
    m = np.zeros((H, W), np.uint8)
    cv2.fillPoly(m, [np.array(pts, np.int32)], 1)
    return m.astype(bool)


def ell(cx, cy, rx, ry, ang=0):
    m = np.zeros((H, W), np.uint8)
    cv2.ellipse(m, (int(round(cx)), int(round(cy))), (int(round(rx)), int(round(ry))), ang, 0, 360, 1, -1)
    return m.astype(bool)


def box(b):
    m = np.zeros((H, W), bool)
    m[b[1]:b[3], b[0]:b[2]] = True
    return m


def largest(m, n=1, conn=8):
    k, lab, st, _ = cv2.connectedComponentsWithStats(u8(m), connectivity=conn)
    if k <= 1:
        return np.zeros_like(m)
    order = np.argsort(-st[1:, 4])[:n] + 1
    return np.isin(lab, order)


def dil(m, r):
    if r <= 0:
        return m.copy()
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    return cv2.dilate(u8(m), k) > 0


def fill_enclosed(part, zone, max_px, skin_max, min_part=0.9):
    """add to part the small components of zone & ~part whose figure border is (almost) all part"""
    inv = (~part) & zone
    ni, li, si, _ = cv2.connectedComponentsWithStats(u8(inv), connectivity=4)
    out = part.copy()
    for i in range(1, ni):
        if si[i, 4] >= max_px:
            continue
        x, y, w, h = si[i, :4]
        x0, y0, x1, y1 = max(x - 2, 0), max(y - 2, 0), min(x + w + 2, W), min(y + h + 2, H)
        mm = li[y0:y1, x0:x1] == i
        ring = dil(mm, 1) & ~mm & fig[y0:y1, x0:x1]
        if ring.sum() == 0 or part[y0:y1, x0:x1][ring].mean() < min_part:
            continue
        if skinlike[y0:y1, x0:x1][mm].mean() >= skin_max:
            continue
        out[y0:y1, x0:x1] |= mm
    return out


def shape(e):
    m = np.zeros((H, W), bool)
    for el in e.get('ell', []):
        m |= ell(*el)
    if 'poly' in e:
        m |= poly(e['poly'])
    if 'poly2' in e:
        m |= poly(e['poly2'])
    return m


lab = np.full((H, W), UNL, np.uint8)

# ------------------------------------------------------------------------------------------ 1. background
bgc = np.array(BX['bg_colour']['flat'], np.float32)
cand = np.abs(im - bgc).max(2) <= 1
n, cl, st, _ = cv2.connectedComponentsWithStats(u8(cand), connectivity=4)
border = set(np.unique(np.concatenate([cl[0], cl[-1], cl[:, 0], cl[:, -1]]))) - {0}
keep = np.zeros(n, bool)
for i in range(1, n):
    keep[i] = (i in border) or st[i, 4] >= 30
bg = keep[cl]
fig = ~bg
lab[bg] = L['BG']

# colour classes
skinlike = (R - B > 26) & (R >= G) & (chroma > 28)
dark = val < 70
greyish = chroma < 32
maroon = ((R - G) > 14) & (val < 150)
crimson = (R / np.maximum(G, 1) > 2.3) & (R > 70) & (val < 150)

# ------------------------------------------------------------------------------------------ 2. piercings
strand_poly = poly(BX['strand']['poly'])
pshapes = {k: shape(v) for k, v in BX['pierce'].items() if not k.startswith('_')}
for k, m in pshapes.items():
    hoop = k in BX['hoops']
    sel = m & fig & (dark | greyish | ~skinlike)
    if hoop or k in BX.get('no_maroon', []):
        sel &= ~maroon
    if k == 'P_LOBE_L':
        sel &= ~strand_poly | dark          # the white strand passes just inside the hoop
    sel = cv2.morphologyEx(u8(sel), cv2.MORPH_CLOSE, np.ones((2, 2), np.uint8)).astype(bool) & m & fig
    sel = largest(sel, BX['pierce'][k].get('keep', 1))
    inv = (~sel) & m & fig
    ni, li, si, _ = cv2.connectedComponentsWithStats(u8(inv), connectivity=4)
    for i in range(1, ni):
        mm = li == i
        if si[i, 4] < 40 and skinlike[mm].mean() < 0.5:
            sel |= mm
    lab[sel & (lab == UNL)] = L[k]

# ------------------------------------------------------------------------------------------ 3. choker
cz = poly(BX['choker_zone']['poly'])
ch = cz & fig & (val < 95) & (lab == UNL)
ch = cv2.morphologyEx(u8(ch), cv2.MORPH_OPEN, K3).astype(bool)
ch = largest(ch)
# its anti-aliased rim: darker than the skin around, touching the band
rim = dil(ch, 1) & cz & fig & (lab == UNL) & (val < 150) & ~ch
lab[(ch | rim) & (lab == UNL)] = L['CHOKER']

# ------------------------------------------------------------------------------------------ 4. hair
MK = args.masks
hw = np.asarray(Image.open(MK + '/hair_white.png')) > 127
hb = np.asarray(Image.open(MK + '/hair_black.png')) > 127
hc = np.asarray(Image.open(MK + '/hair_crimson.png')) > 127
rig_hair = hw | hb | hc
eyes = poly(BX['eye_R']['poly']) | poly(BX['eye_L']['poly'])
brows = poly(BX['brow_R']['poly']) | poly(BX['brow_L']['poly'])
head = yy < BX['head_zone']['y_max']
# inside the rig mask: hair unless it is clearly lit skin or a face feature
bright_skin = skinlike & (val > 140) & ((R - B) > 30) & ~crimson
hair = rig_hair & fig & (lab == UNL) & ~bright_skin & ~eyes
# brows are brown-black (R-G > 6); the black panel is neutral
hair &= ~(brows & (val < 110) & ((R - G) > 6))
# just outside the rig mask: hair-coloured pixels only (white neutral, black neutral, crimson)
ring = dil(rig_hair, 3) & ~rig_hair & fig & (lab == UNL) & ~eyes
hair_col = ((chroma < 26) & (val > 120) & ~skinlike) | ((val < 60) & ((R - G) < 8)) | crimson
hair |= ring & hair_col & (yy < 640)
hair = cv2.morphologyEx(u8(hair), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)).astype(bool)
nh, lh, sh, _ = cv2.connectedComponentsWithStats(u8(hair), connectivity=8)
ok = np.zeros(nh, bool)
ok[1:] = sh[1:, 4] > 40
hair = ok[lh]
# pinholes inside the hair (shine ticks, gloss lines) that are not skin
inv = (~hair) & fig & (lab == UNL) & dil(hair, 2) & (yy < 640)
ni, li, si, _ = cv2.connectedComponentsWithStats(u8(inv), connectivity=4)
for i in range(1, ni):
    if si[i, 4] < 40:
        mm = li == i
        if skinlike[mm].mean() < 0.5 and not (mm & eyes).any():
            hair |= mm
strand = hair & strand_poly
hback = hair & shape(BX['hair_back_zone']) & ~strand_poly
lab[strand & (lab == UNL)] = L['HAIR_STRAND']
lab[hback & (lab == UNL)] = L['HAIR_BACK']
lab[hair & (lab == UNL)] = L['HAIR_FRONT']

# ------------------------------------------------------------------------------------------ 5. tee and print
tz = poly(BX['tee_zone']['poly'])
tee = tz & fig & (lab == UNL) & (val < 120) & ((R - G) < 16)
tee = cv2.morphologyEx(u8(tee), cv2.MORPH_CLOSE, K3).astype(bool) & tz & fig & (lab == UNL)
tee = largest(tee)
tee = fill_enclosed(tee, tz & fig & (lab == UNL), 4000, 0.35)
# anti-aliased rim against skin: neither skin-bright nor tee-dark, touching the tee
rim = dil(tee, 1) & tz & fig & (lab == UNL) & ~tee & (val < 110) & ((R - G) < 22)
tee |= rim
lab[tee & (lab == UNL)] = L['TEE']
pb = BX.get('print_box', [715, 640, 985, 805])
strokes = tee & box(pb) & (val >= 70) & (val <= 140) & (B >= R - 4)
strokes = cv2.morphologyEx(u8(strokes), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)).astype(bool)
ns, ls, ss, _ = cv2.connectedComponentsWithStats(u8(strokes), connectivity=8)
okk = np.zeros(ns, bool)
okk[1:] = ss[1:, 4] >= 25
strokes = okk[ls]
prn = dil(strokes, 2) & tee & box(pb)
lab[prn] = L['PRINT']

# ------------------------------------------------------------------------------------------ 6. gloves and nails
for side in ('R', 'L'):
    hz = box(BX['hand_' + side])
    d = hz & fig & (lab == UNL) & (val < 75) & ((R - G) < 12)
    d = cv2.morphologyEx(u8(d), cv2.MORPH_CLOSE, K3).astype(bool) & hz & fig & (lab == UNL)
    glove = largest(d)
    glove = fill_enclosed(glove, hz & fig & (lab == UNL), 600, 0.3)
    rim = dil(glove, 1) & hz & fig & (lab == UNL) & ~glove & (val < 100) & ((R - G) < 16)
    glove |= rim
    lab[glove & (lab == UNL)] = L['GLOVES_' + side]
    core = hz & fig & (lab == UNL) & (val < 58) & ((R - G) < 16)
    nn, ln, sn, _ = cv2.connectedComponentsWithStats(u8(core), connectivity=8)
    nails = np.zeros((H, W), bool)
    for i in range(1, nn):
        if 6 <= sn[i, 4] <= 700:
            nails |= ln == i
    grow = dil(nails, 1) & (val < 90) & (lab == UNL) & hz
    lab[(nails | grow) & (lab == UNL)] = L['NAILS_' + side]

# ------------------------------------------------------------------------------------------ 7. boots
wdk = (fig & (val < 120)).astype(np.float32)          # blur only dark figure pixels: the grey bg is bluish too
dbg0 = cv2.distanceTransform(u8(~bg), cv2.DIST_L2, 5)
bm = cv2.GaussianBlur((B - R) * wdk, (0, 0), 2.5) / np.maximum(cv2.GaussianBlur(wdk, (0, 0), 2.5), 1e-3)
for side in ('R', 'L'):
    bz = poly(BX['boot_' + side]['poly']) & fig & (lab == UNL)
    band = bz & (yy < BX['collar_band_ymax'])
    jin = band & (bm > 1.2) & (val < 75)
    # the shaft's lit outer rim is bluish too: below the collar rim, pixels at the silhouette are boot
    jin &= ~((dbg0 <= 9) & (yy > BX['boot_' + side]['collar_rim_y']))
    # keep only the violet part that is connected to the jeans above the boot
    above = fig & (yy < BX['collar_band_ymax']) & (lab == UNL) & ~(bz & ~jin)
    k, lj, sj, _ = cv2.connectedComponentsWithStats(u8(above), connectivity=4)
    top_ids = set(np.unique(lj[1980, :])) - {0}
    jin &= np.isin(lj, list(top_ids))
    boot = bz & ~jin & ~(skinlike & (val > 120))
    lab[boot] = L['BOOTS_' + side]

# ------------------------------------------------------------------------------------------ 8. jeans
# everything in the legs zone that is not lit skin; below the pockets that includes the red-brown cut edges and the
# threads across the rips. Above it, maroon skin line art (the waist contours) stays skin. Small compact reddish
# specks inside a skin window are freckles (skin).
lz = poly(BX['legs_zone']['poly']) & ~box(BX['hand_R']) & ~box(BX['hand_L'])
lit_skin = (skinlike & (val > 118)) | (((R - B) >= 12) & (R > G + 6) & (val > 140))
rip_y = BX.get('rip_zone_ymin', 1150)
cand = lz & fig & (lab == UNL) & ~lit_skin & ~(maroon & (yy < rip_y))
nj, lj, sj, _ = cv2.connectedComponentsWithStats(u8(cand), connectivity=8)
jeans = np.zeros((H, W), bool)
for i in range(1, nj):
    x, y, w, h, a_ = sj[i]
    if a_ > 300:
        jeans |= lj == i
        continue
    mm = lj == i
    reddish = ((R - G)[mm] > 30).mean() > 0.6
    compact = a_ <= 40 and max(w, h) <= 9
    if not (reddish and compact):
        jeans |= mm
# lit islands above the rips that the jeans surround (brass button, the bronze loop tab, sheen) are jeans
jeans = fill_enclosed(jeans, lz & fig & (lab == UNL) & (yy < rip_y), 3000, 1.01, min_part=0.85)
lab[jeans & (lab == UNL)] = L['JEANS']

# ------------------------------------------------------------------------------------------ 9. skin
lab[lab == UNL] = L['SKIN']

# ------------------------------------------------------------------------------------------ 10. halo and loose specks
# pale or neutral pixels at the figure's edge that were left as skin belong to the part they surround
dbg = cv2.distanceTransform(u8(~bg), cv2.DIST_L2, 5)
skin_ok = skinlike | maroon | ((R - B) > 12)
halo = (lab == L['SKIN']) & (dbg <= BX.get('halo_dist', 8)) & ~skin_ok
# small skin islands that are mostly not skin-coloured (rim highlights cut off from the part they edge)
ni, li, si, _ = cv2.connectedComponentsWithStats(u8(lab == L['SKIN']), connectivity=8)
for i in range(1, ni):
    if si[i, 4] > 60:
        continue
    x, y, w, h = si[i, :4]
    mm = li[y:y + h, x:x + w] == i
    if skin_ok[y:y + h, x:x + w][mm].mean() < 0.3:
        halo[y:y + h, x:x + w] |= mm
core = fig & ~halo
dist, idx = cv2.distanceTransformWithLabels(u8(~core), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
ys, xs = np.nonzero(core)
lut = np.zeros(idx.max() + 1, np.int64)
lut[idx[ys, xs]] = lab[ys, xs]
near = lut[idx]
hy, hx = np.nonzero(halo)
lab[hy, hx] = near[hy, hx]
# halo pixels within 6 levels of the background colour are background (off the flat colour by anti-aliasing)
bgnear = (np.abs(im - bgc).max(2) <= 6) & (chroma <= 8)
lab[halo & bgnear] = L['BG']
# skin islands left after that (cut off once their rim went to the part around them) that are not skin-coloured: grey
# ones near the background colour are the tips of background gaps (armpit wedges between sleeve and torso) and become
# background; others go to the part around them
k3 = np.ones((3, 3), np.uint8)
ni, li, si, _ = cv2.connectedComponentsWithStats(u8(lab == L['SKIN']), connectivity=8)
for i in range(1, ni):
    if si[i, 4] > 60:
        continue
    x, y, w, h = si[i, :4]
    x0, y0, x1, y1 = max(x - 1, 0), max(y - 1, 0), min(x + w + 1, W), min(y + h + 1, H)
    mm = li[y0:y1, x0:x1] == i
    if skin_ok[y0:y1, x0:x1][mm].mean() >= 0.3:
        continue
    ring = (cv2.dilate(u8(mm), k3) > 0) & ~mm
    rl = lab[y0:y1, x0:x1][ring]
    vals, cnt = np.unique(rl, return_counts=True)
    maj = vals[np.argmax(cnt)]
    greyish = chroma[y0:y1, x0:x1][mm].mean() < 10 and abs(val[y0:y1, x0:x1][mm].mean() - bgc.mean()) < 30
    sub = lab[y0:y1, x0:x1]
    if maj == L['BG']:
        continue
    sub[mm] = L['BG'] if greyish else maj

np.save(args.out + '/labels.npy', lab)
json.dump(L, open(args.out + '/label_ids.json', 'w'), indent=1)
counts = {k: int((lab == v).sum()) for k, v in L.items()}
json.dump(counts, open(args.out + '/seg_counts.json', 'w'), indent=1)

pal = np.zeros((256, 3), np.uint8)
cols = {0: (60, 60, 60), 1: (120, 90, 200), 2: (240, 190, 170), 4: (40, 60, 160), 5: (30, 140, 60), 6: (120, 255, 120),
        7: (255, 140, 0), 8: (0, 200, 200), 9: (0, 160, 230), 10: (255, 0, 0), 11: (255, 60, 120), 12: (140, 70, 20),
        13: (190, 110, 40), 14: (250, 250, 120), 15: (255, 80, 160)}
for k, c in cols.items():
    pal[k] = c
for k in range(20, 30):
    pal[k] = (0, 255, 0)
Image.fromarray(pal[lab]).resize((W // 2, H // 2), Image.NEAREST).save(args.out + '/seg_overlay.png')
np.save(args.out + '/seg_pal.npy', pal)
print(json.dumps(counts))
