"""Masks of HIS body for the deformation weight map (adapted from the old post_rig.py hair test, which was tuned for
the old character's colours and does not fit him).

python3 body_masks.py <body.png> <outdir>

Writes into <outdir>/masks/ (all full size, 1664x2496, 8-bit L, 255 = in):
  figure.png       everything that is not the flat grey background
  hair.png         all hair: warm off-white + jet-black panel + crimson (his silhouette, incl. the long strand
                   and the shadowed nape tips)
  hair_white.png / hair_black.png / hair_crimson.png   the three parts
  skin.png         all bare skin (face, ears, neck, shoulders, arms, fingers, midriff, skin through the rips)
  head.png         head silhouette: hair + face + ears, down to the top of the choker
  neck.png         neck strip + choker, chin to the choker's cast shadow
  chest.png        torso column from the collarbones to the shirt hem, arms cut off at the armpits
  column.png       head | neck | chest (the head/neck/chest column)
  column_rgb.png   R head, G neck, B chest (for eyeballing)
Thresholds are explained in NOTES.md. Coordinates are canon pixels (his right = image-left).
"""
import sys, os
import numpy as np, cv2
from PIL import Image, ImageDraw

SRC, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT + '/masks', exist_ok=True)
img = np.asarray(Image.open(SRC).convert('RGB')).astype(np.float32)
H, W = img.shape[:2]
R, G, B = img[..., 0], img[..., 1], img[..., 2]
Y = 0.3 * R + 0.59 * G + 0.11 * B
mx, mn = img.max(2), img.min(2)
yy, xx = np.mgrid[0:H, 0:W]
K = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))
u8 = lambda m: m.astype(np.uint8)


def save(name, m):
    Image.fromarray((np.clip(m, 0, 1) * 255).astype(np.uint8) if m.dtype != np.uint8 else m).save(f'{OUT}/masks/{name}.png')


def keep_big(m, min_px):
    n, lab, st, _ = cv2.connectedComponentsWithStats(u8(m), connectivity=8)
    keep = np.zeros(n, bool); keep[1:] = st[1:, 4] >= min_px
    return keep[lab]


def fill_holes(m, max_hole=None):
    m8 = u8(m)
    inv = 1 - m8
    n, lab, st, _ = cv2.connectedComponentsWithStats(inv, connectivity=4)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])))
    out = m.copy()
    for i in range(1, n):
        if i in border:
            continue
        if max_hole is None or st[i, 4] <= max_hole:
            out[lab == i] = True
    return out


# ---- background: flat warm-neutral grey (#B2AFAF, a little darker toward the bottom) connected to the border ----
# neutral (|R-G|, |G-B| < 9) and mid-light (Y 140-205). The hair's lit and shaded greys are all pink-tinted
# (R-G 14-17), so they never pass the neutral test; the flood fill stops at the line art.
bgish = (np.abs(R - G) < 9) & (np.abs(G - B) < 9) & (Y > 140) & (Y < 205)
n, lab, st, _ = cv2.connectedComponentsWithStats(u8(bgish), connectivity=4)
border = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
bg = np.isin(lab, border[border > 0])
bg = cv2.morphologyEx(u8(bg), cv2.MORPH_OPEN, K(3)) > 0
figure = ~bg
figure = cv2.morphologyEx(u8(figure), cv2.MORPH_OPEN, K(3)) > 0       # drop the pale halo specks
figure = keep_big(figure, 5000)
figure = fill_holes(figure, max_hole=4000)                              # leaves the big gaps (arm/torso, legs)

# ---- skin ---------------------------------------------------------------------------------------------------
# pink-toned skin: red clearly above green (R-G >= 24) but green not crushed (G/R >= 0.45), and not dark.
# R-G >= 24 keeps the pink-tinted white hair (R-G about 16) and the grey background out; G/R >= 0.45 keeps the
# crimson hair (G/R about 0.25) out; Y >= 70 drops dark maroon line art. Freckles (G/R 0.58), blush (0.67),
# lips (0.59) and deep shadow (#8E615A, 0.68) all pass.
skin = (R - G >= 24) & (G >= 0.45 * R) & (Y >= 70) & figure
skin = cv2.morphologyEx(u8(skin), cv2.MORPH_OPEN, K(3)) > 0
skin = keep_big(skin, 150)                                             # the brass button (14 px) goes
skin = fill_holes(skin, max_hole=260)                                  # moles, freckle cores, piercing studs

# ---- hair ---------------------------------------------------------------------------------------------------
# the hair lives in the head zone: above y 620 and inside x 590-1100 (his top spike reaches y 72; the long strand
# ends at (968, 598); the nape tips at y about 517)
zone = (yy < 625) & (xx > 590) & (xx < 1100)
# white: light/mid grey with at most a pink tint: R-G 0..32, |B-G| <= 14, Y >= 80. The lit long strand is almost
# neutral (#F5F0F1, R-G about 5); the shade #9E8D91 and the nape tips in shadow (#79696F, Y about 110) are
# pink-grey. The background (#B2AFAF) passes this colour test too, so it is removed by the flood-fill `figure`.
white = zone & figure & (R - G >= 0) & (R - G <= 32) & (np.abs(B - G) <= 14) & (Y >= 80)
# crimson: deep red, green crushed (G/R < 0.42), R 85-200 (temple lock #761D21, strand tip #8E2025)
crimson = zone & figure & (R >= 85) & (R <= 200) & (G < 0.42 * R) & (B < 0.5 * R)
# black panel: near-black and neutral (#141313; Y < 48, max-min < 14)
black = zone & figure & (Y < 48) & (mx - mn < 14)

# eye openings (sclera + iris), dilated to take the liner and lashes: never hair
# (x limited to 735-936: the eye corners are at x 738 and 933; the near-neutral lit long strand just outside his
# left eye, x about 949-958, would otherwise pass the sclera test)
sclera = (Y > 175) & (B - G >= 3) & (R - G >= 5) & (R - G <= 22) & (yy > 330) & (yy < 410) & (xx > 735) & (xx < 937)
iris = (B > G + 12) & (R > G + 12) & (Y < 120) & (yy > 330) & (yy < 410) & (xx > 735) & (xx < 937)
eyes = keep_big(sclera | iris, 40)
eyes = cv2.dilate(u8(eyes), K(9)) > 0
# the hair's mauve-brown line art (#7C605F) passes the skin test, so only the big skin pieces (face, neck,
# shoulders) are held out of the hair here; the skin mask is cleaned against the hair afterwards
skin_big = keep_big(skin, 2000)
white &= ~eyes & ~skin_big
black &= ~eyes
# components: the black panel is one big piece (>= 1500 px; brows, liner, studs, hoops and moles are all far
# smaller, the choker is cut by the neck band rule); white pieces >= 400 px (drops the nose glint, the chrome
# glints and the two shoulder gloss spots); crimson pieces >= 60 px
black = keep_big(black & ~((yy > 498) & (xx > 780) & (xx < 925)) & (yy < 545), 1500)
white = keep_big(white, 400)
crimson = keep_big(crimson, 60)
hair = white | black | crimson
# close the 1-3 px mauve/black line art between strands and parts, then fill small holes
hair = cv2.morphologyEx(u8(hair), cv2.MORPH_CLOSE, K(5)) > 0
hair &= zone & figure & ~eyes
hair = fill_holes(hair, max_hole=400)
hair = keep_big(hair, 200)
skin = keep_big(skin & ~hair, 150)
hair_white = hair & white
hair_crimson = hair & crimson
hair_black = hair & ~hair_white & ~hair_crimson   # the panel plus the closed line art between parts

# ---- head, neck, chest ------------------------------------------------------------------------------------------
# head: hair + skin + everything figure-ish above the choker top (y 507 at the centre, the jaw shadow included),
# limited to the head zone, holes filled (eyes, brows, mouth, piercings)
CHOKER_TOP = 505
head = (hair | (figure & (yy < CHOKER_TOP) & zone))
head = fill_holes(head)
head = cv2.morphologyEx(u8(head), cv2.MORPH_CLOSE, K(7)) > 0
head &= figure
# the long strand and the nape tips that hang below the choker top still belong to the head (they move with it)
head |= hair
# neck: choker + the shadowed neck strip down to the choker's cast shadow (y about 560), x 790-912
neck = figure & ~hair & (yy >= CHOKER_TOP - 14) & (yy < 562) & (xx > 786) & (xx < 914)
neck &= ~head | (yy >= CHOKER_TOP)
# chest: the torso below the neck down to the shirt hem. Arms are cut off along two straight lines from the top of
# each shoulder (acromion) to the armpit, measured on the figure mask: his right (665,548) -> (698,795), his left
# (1020,548) -> (990,790); below the armpits the torso edges follow the figure (arms are separate there).
# The bottom is the shirt hem, found per column as the lowest shirt pixel (dark, Y < 60) in y 800-900 (centre
# about y 835, his right corner 861, his left pointed corner 886).
cp = Image.new('L', (W, H), 0)
ImageDraw.Draw(cp).polygon([(665, 548), (790, 536), (914, 536), (1020, 548), (990, 790), (975, 900), (700, 900),
                            (698, 795)], fill=255)
torso = figure & (np.asarray(cp) > 0)
hem = np.full(W, 900)                       # columns with no shirt in y 800-900 (outside the waist) are not cut
shirt_dark = (Y < 60) & figure
for x in range(640, 1040):
    ys = np.where(shirt_dark[800:900, x])[0]
    if len(ys):
        hem[x] = 800 + ys.max()
hem = np.maximum(hem, np.convolve(np.pad(hem, 3, mode='edge'), np.ones(7) / 7, 'valid').astype(int))  # close 1-px gaps
chest = torso & (yy <= hem[None, :]) & ~head & ~neck
chest = keep_big(chest, 2000)
column = head | neck | chest

for name, m in (('figure', figure), ('skin', skin), ('hair', hair), ('hair_white', hair_white),
                ('hair_black', hair_black), ('hair_crimson', hair_crimson), ('head', head), ('neck', neck),
                ('chest', chest), ('column', column)):
    save(name, m.astype(np.float32))
rgb = np.dstack([head, neck, chest]).astype(np.uint8) * 255
Image.fromarray(rgb).save(f'{OUT}/masks/column_rgb.png')
for name, m in (('figure', figure), ('skin', skin), ('hair', hair), ('head', head), ('neck', neck), ('chest', chest)):
    ys, xs = np.where(m)
    print(f'{name:8s} px {int(m.sum()):8d}  bbox x {xs.min()}-{xs.max()}  y {ys.min()}-{ys.max()}')
