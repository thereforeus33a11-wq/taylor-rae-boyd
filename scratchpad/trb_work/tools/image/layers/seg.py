"""Hard label map for the v2 clothed front (route A: 2D layers).
Writes work/labels.npy (uint8, 1664x2496) and work/seg_overlay_small.png.
Every pixel gets exactly one label. Soft edges are added later in build_layers.py.
"""
import numpy as np, cv2, json
from PIL import Image, ImageDraw

import os, sys
A = os.environ.get('TAYLOR_LAYERS_WORK') or sys.exit('set TAYLOR_LAYERS_WORK to the layers work folder (src/clothed_front_v2.png, work/, layers/)')
SRC = A + '/src/clothed_front_v2.png'

L = dict(BG=0, HAIR_BACK=1, SKIN=2, FACE=3, JEANS=4, TEE=5, CHOKER=6, GLOVES=7, NAILS=8, BOOTS=9,
         HAIR_FRONT=10, HAIR_STRAND=11,
         P_SEPTUM=20, P_BROWBAR=21, P_VAMP_R=22, P_VAMP_L=23, P_HELIXBALL_L=24, P_MIDHOOP_L=25,
         P_LOBE_L=26, P_RIM_R=27, P_LOBE_R=28, P_NAVEL=29)

im8 = np.asarray(Image.open(SRC).convert('RGB'))
im = im8.astype(np.float32)
H, W, _ = im.shape
R, G, B = im[..., 0], im[..., 1], im[..., 2]
val = im.mean(2)
chroma = im.max(2) - im.min(2)
yy, xx = np.mgrid[0:H, 0:W]


def poly(pts):
    m = np.zeros((H, W), np.uint8)
    cv2.fillPoly(m, [np.array(pts, np.int32)], 1)
    return m.astype(bool)


def ell(cx, cy, rx, ry, ang=0):
    m = np.zeros((H, W), np.uint8)
    cv2.ellipse(m, (int(round(cx)), int(round(cy))), (int(rx), int(ry)), ang, 0, 360, 1, -1)
    return m.astype(bool)


def box(x0, y0, x1, y1):
    m = np.zeros((H, W), bool)
    m[y0:y1, x0:x1] = True
    return m


# ---------------------------------------------------------------- 1. background
cand = (chroma < 14) & (val > 150) & (val < 240)
n, lab = cv2.connectedComponents(cand.astype(np.uint8), connectivity=4)
border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
bg = np.isin(lab, list(border))
# enclosed background pockets (between the long strand and the neck)
n2, lab2, st2, _ = cv2.connectedComponentsWithStats(cand.astype(np.uint8), connectivity=4)
for i in range(1, n2):
    if i in border or st2[i, 4] < 120:
        continue
    m = lab2 == i
    mc = im[m].mean(0)
    if 160 < mc.mean() < 190 and (mc.max() - mc.min()) < 10:
        bg |= m
fig = ~bg
# keep only the main figure component, fill small holes that are not bg-coloured
n3, lab3, st3, _ = cv2.connectedComponentsWithStats(fig.astype(np.uint8), connectivity=8)
main = 1 + np.argmax(st3[1:, 4])
fig = lab3 == main
bg = ~fig

lab_out = np.full((H, W), 255, np.uint8)
lab_out[bg] = L['BG']

# ---------------------------------------------------------------- 2. piercings (small, hand ellipses + colour)
skinlike = (R - B > 26) & (R >= G) & (chroma > 28)
dark = val < 70
greyish = chroma < 32
pierce_shapes = {
    'P_SEPTUM': ell(838.5, 431.5, 16, 12),
    'P_BROWBAR': ell(919.5, 316, 5, 4) | ell(919.5, 330.5, 5, 3),
    'P_VAMP_R': ell(821.5, 470, 6, 6),
    'P_VAMP_L': ell(858.5, 466.5, 6, 6),
    'P_HELIXBALL_L': ell(999.5, 355.5, 7, 7),
    'P_MIDHOOP_L': ell(993.5, 383.5, 11, 8, 35),
    'P_LOBE_L': ell(959.5, 421, 9, 15),
    'P_RIM_R': ell(694, 411, 11, 9, -30),
    'P_LOBE_R': ell(736.5, 443.5, 10, 13),
    'P_NAVEL': poly([(800, 975), (820, 970), (828, 962), (850, 962), (858, 972), (878, 976), (878, 994),
                     (858, 994), (852, 1004), (826, 1004), (820, 994), (800, 994)]),
}
strand_poly0 = poly([(939, 322), (951, 322), (951, 470), (936, 470), (937, 400)])
maroon = ((R - G) > 14) & (val < 150)   # skin line art (ear outlines), never metal
NKEEP = {'P_BROWBAR': 2}
for k, m in pierce_shapes.items():
    hoop = k in ('P_MIDHOOP_L', 'P_LOBE_L', 'P_RIM_R', 'P_LOBE_R')
    sel = m & fig & (dark | greyish | ~skinlike) & ~(maroon if hoop else np.zeros_like(maroon)) & ~strand_poly0
    sel = cv2.morphologyEx(sel.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((2, 2), np.uint8)).astype(bool) & m & fig & ~strand_poly0
    nk, labk, stk, _ = cv2.connectedComponentsWithStats(sel.astype(np.uint8), connectivity=8)
    if nk > 1:
        order = np.argsort(-stk[1:, 4])[:NKEEP.get(k, 1)] + 1
        sel = np.isin(labk, order)
    # fill enclosed holes (glints, ring interiors that are metal-coloured)
    inv = (~sel) & m
    ni, labi, sti, _ = cv2.connectedComponentsWithStats(inv.astype(np.uint8), connectivity=4)
    for i in range(1, ni):
        if sti[i, 4] < 30 and not skinlike[labi == i].mean() > 0.5 and not (bg[labi == i].mean() > 0.5):
            sel |= labi == i
    lab_out[sel & (lab_out == 255)] = L[k]

# ---------------------------------------------------------------- 3. zones
head_zone = (yy < 535) | (poly([(640, 500), (1080, 500), (1080, 610), (640, 610)]) & False)
neck_zone = box(760, 470, 960, 600)
choker_zone = poly([(795, 520), (905, 505), (912, 520), (905, 568), (850, 572), (795, 560)])
tee_zone = poly([(560, 560), (1130, 560), (1130, 900), (560, 900)])
hand_R = box(200, 1040, 500, 1310)
hand_L = box(1170, 1040, 1470, 1310)
legs_zone = box(440, 980, 1240, 2496)

crimson = (R / np.maximum(G, 1) > 2.3) & (R > 80) & (val < 140)
hairwhite = (~skinlike) & (val > 95) & (chroma < 40)

# ---------------------------------------------------------------- 4. choker
ch = choker_zone & fig & (val < 95) & (lab_out == 255)
ch = cv2.morphologyEx(ch.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)).astype(bool)
nC, labC, stC, _ = cv2.connectedComponentsWithStats(ch.astype(np.uint8), connectivity=8)
if nC > 1:
    ch = labC == (1 + np.argmax(stC[1:, 4]))
lab_out[ch] = L['CHOKER']

# ---------------------------------------------------------------- 5. head: hair, face features, skin
# face feature polygons (eyes with liner and wing, brows, mouth), hand-placed on the v2 front
eyeR = poly([(733, 370), (745, 362), (765, 360), (785, 361), (798, 366), (806, 376), (804, 392),
             (790, 398), (765, 399), (748, 395), (738, 388)])
eyeL = poly([(862, 367), (872, 356), (890, 349), (915, 345), (940, 344), (958, 338), (968, 336),
             (962, 348), (944, 360), (938, 374), (925, 381), (900, 383), (880, 381), (866, 377)])
browR = poly([(748, 330), (792, 330), (792, 349), (748, 349)])
browL = poly([(852, 330), (870, 322), (900, 314), (930, 313), (945, 316), (943, 326), (915, 333),
              (890, 338), (870, 346), (855, 348)])
mouth = poly([(811, 456), (822, 446), (842, 444), (862, 446), (871, 455), (862, 465), (842, 468), (822, 465)])
# black fringe strands that cross his right eye (kept as hair)
fringe_over_eyeR = poly([(794, 300), (812, 300), (811, 392), (803, 393)]) | poly([(718, 330), (738, 330), (740, 372), (732, 380), (718, 380)])

feat_any = eyeR | eyeL | browR | browL | mouth
lipcol = (R - G > 45) & (val < 205) & (val > 110)
face_feat = np.zeros((H, W), bool)
# eyes: everything inside the eye polygon except plain skin (eyeshadow stays on the skin layer)
for m in (eyeR, eyeL):
    e = m & fig & (lab_out == 255) & (dark | (chroma < 34) | ((B > G + 4) & (val < 200)))
    face_feat |= e
for m in (browR, browL):
    # brows are brown-black (#1F1110, R-G ~14); the hair panel is neutral black (#141313)
    br = m & fig & (lab_out == 255) & (val < 110) & ((R - G) > 6)
    br = cv2.morphologyEx(br.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)).astype(bool)
    face_feat |= br
face_feat |= mouth & fig & (lab_out == 255) & (lipcol | (val < 120))
face_feat &= ~fringe_over_eyeR
face_feat = cv2.morphologyEx(face_feat.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)).astype(bool) & feat_any & ~fringe_over_eyeR & fig
face_feat &= ~((browR | browL) & ~(eyeR | eyeL) & ((R - G) <= 6) & (val < 40))
lab_out[face_feat & (lab_out == 255)] = L['FACE']

# hair: head zone, not skin-like, not yet labelled
head_unl = head_zone & fig & (lab_out == 255)
hair_px = head_unl & (crimson | hairwhite | (dark & ~((R - G) > 14)))
# black panel pixels are dark & neutral; skin line art is dark & reddish
hair_px = cv2.morphologyEx(hair_px.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)).astype(bool)
# remove isolated speckles inside the face (freckles/moles are dark & reddish anyway)
nh, labh, sth, _ = cv2.connectedComponentsWithStats(hair_px.astype(np.uint8), connectivity=8)
keep = np.zeros(nh, bool)
keep[1:] = sth[1:, 4] > 60
hair_px = keep[labh]
# fill pinholes in hair (hair shine, gloss lines)
inv = (~hair_px) & head_zone & fig & (lab_out == 255)
ni, labi, sti, _ = cv2.connectedComponentsWithStats(inv.astype(np.uint8), connectivity=4)
small = np.zeros(ni, bool)
small[1:] = sti[1:, 4] < 40
holes = small[labi]
# only fill holes whose surroundings are hair (not skin freckles)
hair_px |= holes & (cv2.dilate(hair_px.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0) & ~skinlike

strand_poly = poly([(939, 322), (958, 322), (957, 470), (955, 515), (964, 560), (978, 600), (962, 604),
                    (944, 575), (930, 535), (934, 470), (937, 400)])
hair_back_zone = poly([(640, 452), (745, 452), (775, 462), (805, 500), (805, 545), (640, 545)]) | \
    poly([(968, 333), (1085, 300), (1085, 540), (960, 540), (965, 440)])
strand = hair_px & strand_poly | (strand_poly & fig & (lab_out == 255) & crimson)
lab_out[strand & (lab_out == 255)] = L['HAIR_STRAND']
hb = hair_px & hair_back_zone & ~strand_poly
lab_out[hb & (lab_out == 255)] = L['HAIR_BACK']
lab_out[hair_px & (lab_out == 255)] = L['HAIR_FRONT']

# ---------------------------------------------------------------- 6. body clothing
reddish_dark = dark & ((R - G) > 12)
clothing_dark = (val < 105) & ~((R - G) > 14) | (val < 40)
# tee: dark/print pixels in the tee zone connected to the main tee blob
tee = tee_zone & fig & (lab_out == 255) & ((val < 120) & ((R - G) < 16)) & (yy > 560)
tee = cv2.morphologyEx(tee.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)).astype(bool) & tee_zone & fig & (lab_out == 255)
nt, labt, stt, _ = cv2.connectedComponentsWithStats(tee.astype(np.uint8), connectivity=8)
tee = labt == (1 + np.argmax(stt[1:, 4]))
# fill the print and small holes inside the tee (holes that are not skin)
inv = (~tee) & tee_zone & fig & (lab_out == 255)
ni, labi, sti, _ = cv2.connectedComponentsWithStats(inv.astype(np.uint8), connectivity=4)
for i in range(1, ni):
    if sti[i, 4] < 4000:
        m = labi == i
        if skinlike[m].mean() < 0.35:
            tee |= m
lab_out[tee & (lab_out == 255)] = L['TEE']

# gloves and nails
for hz in (hand_R, hand_L):
    d = hz & fig & (lab_out == 255) & (val < 75) & ((R - G) < 12)
    d = cv2.morphologyEx(d.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)).astype(bool) & hz & fig & (lab_out == 255)
    nd, labd, std, _ = cv2.connectedComponentsWithStats(d.astype(np.uint8), connectivity=8)
    gi = 1 + np.argmax(std[1:, 4])
    glove = labd == gi
    # fill holes in glove
    inv = (~glove) & hz & fig & (lab_out == 255)
    ni, labi, sti, _ = cv2.connectedComponentsWithStats(inv.astype(np.uint8), connectivity=4)
    for i in range(1, ni):
        if sti[i, 4] < 600:
            m = labi == i
            if skinlike[m].mean() < 0.3:
                glove |= m
    lab_out[glove & (lab_out == 255)] = L['GLOVES']
    # nails: near-black with little red (#130A0A); finger outlines are maroon (R-G > 15)
    core = hz & fig & (lab_out == 255) & (val < 48) & ((R - G) < 15) & ~glove
    core = cv2.morphologyEx(core.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)).astype(bool)
    nn, labn, stn, _ = cv2.connectedComponentsWithStats(core.astype(np.uint8), connectivity=8)
    nails = np.zeros_like(core)
    for i in range(1, nn):
        if 12 <= stn[i, 4] <= 700:
            nails |= labn == i
    # grow 1 px into the dark anti-aliased rim
    grow = (cv2.dilate(nails.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0) & (val < 90) & (lab_out == 255) & hz
    lab_out[(nails | grow) & (lab_out == 255)] = L['NAILS']

# boots: below the collar curve; jeans above. Collar top rows read off the crops (y ~2000-2010)
boot_R = poly([(540, 2006), (560, 2000), (600, 2008), (640, 2010), (705, 2004), (712, 2010), (712, 2470), (460, 2470), (470, 2200)])
boot_L = poly([(955, 2004), (975, 1998), (1030, 2008), (1070, 2006), (1112, 1998), (1125, 2004), (1205, 2200), (1200, 2470), (955, 2470)])
# refine the collar: inside the collar band, violet-tinted dark pixels connected to the jeans stay jeans
bootz = (boot_R | boot_L) & fig & (lab_out == 255)
bm = cv2.GaussianBlur((B - R), (0, 0), 2.5)
collar_band = bootz & (yy < 2040)
jeans_in_collar = collar_band & (bm > 1.2) & (val < 70)
boots = bootz & ~skinlike
boots &= ~jeans_in_collar
lab_out[boots & (lab_out == 255)] = L['BOOTS']

# jeans: everything dark/greyish in the legs zone (incl. hardware, fray), skin stays skin
legs_unl = legs_zone & fig & (lab_out == 255)
jeans = legs_unl & (~skinlike | (val < 60)) & ~reddish_dark
jeans |= legs_unl & (val < 60) & ((R - G) <= 12)
jeans = cv2.morphologyEx(jeans.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)).astype(bool)
nj, labj, stj, _ = cv2.connectedComponentsWithStats(jeans.astype(np.uint8), connectivity=8)
keep = np.zeros(nj, bool)
keep[1:] = stj[1:, 4] > 300
jeans = keep[labj]
lab_out[jeans & (lab_out == 255)] = L['JEANS']

# everything else in the figure is skin (incl. skin line art, freckles, blush, moles, body hair, ears, neck)
lab_out[(lab_out == 255)] = L['SKIN']

np.save(A + '/work/labels.npy', lab_out)
json.dump(L, open(A + '/work/label_ids.json', 'w'), indent=1)

# overlay
pal = np.zeros((256, 3), np.uint8)
cols = {0: (60, 60, 60), 1: (120, 90, 200), 2: (240, 190, 170), 3: (255, 0, 255), 4: (40, 60, 160), 5: (30, 140, 60),
        6: (255, 140, 0), 7: (0, 200, 200), 8: (255, 0, 0), 9: (140, 70, 20), 10: (250, 250, 120), 11: (255, 80, 160)}
for k, c in cols.items():
    pal[k] = c
for k in range(20, 30):
    pal[k] = (0, 255, 0)
ov = pal[lab_out]
Image.fromarray(ov).resize((W // 4, H // 4), Image.NEAREST).save(A + '/work/seg_overlay_small.png')
np.save(A + '/work/seg_pal.npy', pal)
for k, v in L.items():
    print(k, int((lab_out == v).sum()))
