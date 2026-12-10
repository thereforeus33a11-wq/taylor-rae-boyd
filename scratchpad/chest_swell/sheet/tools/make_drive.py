"""(copied from chest_flat/sheet/tools, pointed at chest_swell) Write the drive/ JPEGs: the sheet, the 4 views and chest_before_after.jpg.
JPEG quality 88, longest side <= 2000 px."""
import os
from PIL import Image, ImageDraw, ImageFont

S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
CF = S + '/chest_swell'
CANON = S + '/venice_help/turnaround/final'
OUT = CF + '/drive'
FONT_B = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
FONT_R = '/usr/share/fonts/opentype/inter/Inter-Medium.otf'
BG = (178, 176, 174)   # the sheet's canvas grey (median background of the views)
INK = (34, 34, 40)
Q = 88
MAXS = 2000

os.makedirs(OUT, exist_ok=True)


def save_jpg(im, path):
    w, h = im.size
    s = min(1.0, MAXS / max(w, h))
    if s < 1.0:
        im = im.resize((round(w * s), round(h * s)), Image.LANCZOS)
    im.convert('RGB').save(path, quality=Q, optimize=True)
    return im.size


files = {}
files['SHEET_clothed_soft.jpg'] = save_jpg(Image.open(CF + '/SHEET_clothed_soft.png'), OUT + '/SHEET_clothed_soft.jpg')
for v in ['front', 'hisleft', 'back', 'hisright']:
    n = f'clothed_{v}_soft.jpg'
    files[n] = save_jpg(Image.open(f'{CF}/final/clothed_{v}.png'), f'{OUT}/{n}')

# chest before/after: same crop box from the canon and from the flat final, side by side
ROWS = [('FRONT 0°', 'front', (540, 540, 1140, 900)),
        ('HIS LEFT 90°', 'hisleft', (412, 540, 1012, 900)),
        ('HIS RIGHT 270°', 'hisright', (650, 520, 1250, 880))]
SC = 1.5
CW, CH = round(600 * SC), round(360 * SC)
PADX, GAP, TITLE_H, COLH_H, ROWLAB_H, ROWGAP, FOOT_H = 40, 24, 96, 56, 46, 18, 56
W = PADX * 2 + CW * 2 + GAP
H = TITLE_H + COLH_H + len(ROWS) * (ROWLAB_H + CH + ROWGAP) + FOOT_H
cv = Image.new('RGB', (W, H), BG)
d = ImageDraw.Draw(cv)
ft = ImageFont.truetype(FONT_B, 46)
fc = ImageFont.truetype(FONT_B, 34)
fr = ImageFont.truetype(FONT_B, 30)
fn = ImageFont.truetype(FONT_R, 22)
d.text((PADX, 30), 'Taylor Rae Boyd — chest, before and after', font=ft, fill=INK)
y = TITLE_H
for i, lab in enumerate(['BEFORE (flat)', 'AFTER (slight swell)']):
    x = PADX + i * (CW + GAP)
    tb = d.textbbox((0, 0), lab, font=fc)
    d.text((x + (CW - (tb[2] - tb[0])) // 2, y + 8), lab, font=fc, fill=INK)
y += COLH_H
for lab, v, box in ROWS:
    d.text((PADX, y + 8), lab + f'   (crop x {box[0]}-{box[2]}, y {box[1]}-{box[3]}, shown at {SC}x)', font=fr, fill=INK)
    y += ROWLAB_H
    for i, src in enumerate([f'{CANON}/clothed_{v}.png', f'{CF}/final/clothed_{v}.png']):
        c = Image.open(src).convert('RGB').crop(box).resize((CW, CH), Image.LANCZOS)
        cv.paste(c, (PADX + i * (CW + GAP), y))
    y += CH + ROWGAP
d.text((PADX, H - 44), 'Same crop box in both columns. Only the chest area of the tee changed; face, piercings, choker, '
       'arms, gloves, sleeves, hem, midriff and jeans are unchanged.', font=fn, fill=(70, 70, 80))
files['chest_before_after.jpg'] = save_jpg(cv, OUT + '/chest_before_after.jpg')

for n, sz in files.items():
    p = f'{OUT}/{n}'
    print(n, sz, os.path.getsize(p), 'bytes')
