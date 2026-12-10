"""Drive JPEGs for the bulge/arm-matched set: the sheet, the two changed views and two before/after crop pairs.
Quality 90, longest side <= 2000 px. python3 -I make_drive.py <scratchpad>"""
import os, sys
from PIL import Image, ImageDraw, ImageFont
S = sys.argv[1]; B = S + '/bulge_match'; FC = S + '/fly_closed/final'; OUT = B + '/drive'
FONT_B = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
FONT_R = '/usr/share/fonts/opentype/inter/Inter-Medium.otf'
BG = (178, 176, 174); INK = (34, 34, 40)
os.makedirs(OUT, exist_ok=True)


def save_jpg(im, path, Q=90, MAXS=2000):
    im = im.convert('RGB'); w, h = im.size
    s = min(1.0, MAXS / max(w, h))
    if s < 1.0:
        im = im.resize((round(w * s), round(h * s)), Image.LANCZOS)
    im.save(path, quality=Q, optimize=True)
    return im.size


def pair(title, cols, note, path, sc):
    """cols: list of (label, PIL crop)."""
    cw, ch = round(cols[0][1].width * sc), round(cols[0][1].height * sc)
    PADX, GAP, TITLE_H, COLH_H = 40, 24, 96, 60
    FOOT_H = 20 + 28 * len(note)
    W = PADX * 2 + cw * len(cols) + GAP * (len(cols) - 1); H = TITLE_H + COLH_H + ch + FOOT_H
    cv = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(cv)
    d.text((PADX, 30), title, font=ImageFont.truetype(FONT_B, 44), fill=INK)
    fc = ImageFont.truetype(FONT_B, 32)
    for i, (lab, im) in enumerate(cols):
        x = PADX + i * (cw + GAP)
        tb = d.textbbox((0, 0), lab, font=fc)
        d.text((x + (cw - (tb[2] - tb[0])) // 2, TITLE_H + 10), lab, font=fc, fill=INK)
        cv.paste(im.resize((cw, ch), Image.LANCZOS), (x, TITLE_H + COLH_H))
    fn = ImageFont.truetype(FONT_R, 22)
    for j, line in enumerate(note):
        d.text((PADX, H - FOOT_H + 12 + j * 28), line, font=fn, fill=(70, 70, 80))
    return save_jpg(cv, path)


rep = {}
rep['SHEET_clothed.jpg'] = save_jpg(Image.open(B + '/sheet/SHEET_clothed.png'), OUT + '/SHEET_clothed.jpg')
for v in ['hisleft', 'hisright']:
    rep[f'clothed_{v}.jpg'] = save_jpg(Image.open(f'{B}/final/clothed_{v}.png'), f'{OUT}/clothed_{v}.jpg')

# bulge: his-left before / after, and his-right flipped (the reference it was matched to), same crop
bx = (560, 1080, 840, 1380)
hl0 = Image.open(FC + '/clothed_hisleft.png').convert('RGB').crop(bx)
hl1 = Image.open(B + '/final/clothed_hisleft.png').convert('RGB').crop(bx)
hrm = Image.open(B + '/final/clothed_hisright.png').convert('RGB').transpose(Image.FLIP_LEFT_RIGHT).crop((bx[0] + 5, bx[1], bx[2] + 5, bx[3]))
rep['bulge_before_after.jpg'] = pair('Taylor Rae Boyd — his left view, jeans at the crotch',
    [('BEFORE', hl0), ('AFTER', hl1), ('HIS RIGHT, flipped (the match)', hrm)],
    ['Same crop in all three (x 560-840, y 1080-1380; his right flipped and shifted 5 px). Only the front of the jeans at the '
     'crotch changed (x 664-708, y 1182-1300).', 'Moderate, clothed, fly closed: same size and shape as his right view.'],
    OUT + '/bulge_before_after.jpg', 2.0)

# arm: his-right before / after, and his-left flipped (the reference), same crop
ax = (640, 800, 940, 1500)
hr0 = Image.open(FC + '/clothed_hisright.png').convert('RGB').crop(ax)
hr1 = Image.open(B + '/final/clothed_hisright.png').convert('RGB').crop(ax)
W0 = hr0.width
hlm = Image.open(B + '/final/clothed_hisleft.png').convert('RGB')
# his-left content at mirrored column x_m - 3 matches his-right's x = 1663 - x_m
xm0, xm1 = 1663 - ax[2] + 1, 1663 - ax[0] + 1
hlf = hlm.crop((xm0 - 3, ax[1], xm1 - 3, ax[3])).transpose(Image.FLIP_LEFT_RIGHT)
rep['arm_before_after.jpg'] = pair('Taylor Rae Boyd — his right view, right arm and hand',
    [('BEFORE', hr0), ('AFTER', hr1), ('HIS LEFT, flipped (the match)', hlf)],
    ['Same crop in all three (x 640-940, y 800-1500; his left flipped and shifted 3 px).',
     'Forearm, glove and hand now match his left arm. Freckles, elbow blush, waistband, back tab, pocket and rips',
     'are his right view\'s own. Shoulder, sleeve, upper arm, face and pose unchanged.'],
    OUT + '/arm_before_after.jpg', 1.4)
for k, sz in rep.items():
    print(k, sz, os.path.getsize(f'{OUT}/{k}'))
