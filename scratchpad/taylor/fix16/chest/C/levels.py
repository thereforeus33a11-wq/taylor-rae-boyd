"""Measure artist C's front chest levels, compare with the side (chest transform) and the target;
write crossview.json and the aligned front | side level sheet (bare and clothed rows)."""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
from geomC import *

fb = load(os.path.join(HERE, 'bare_v16chest.png')); fc = load(os.path.join(HERE, 'clothed_v16chest.png'))
b14 = v14('bare'); c14 = v14('clothed')
lb = fb @ [.299, .587, .114]; lc = fc @ [.299, .587, .114]
TL = T['levels']; SL = T['alignment']['side_levels_front_px']
out = {}

# nipples / areolae unchanged?
for cx in (709, 891):
    yy_, xx_ = np.mgrid[0:H, 0:W]
    circ = (xx_ - cx) ** 2 + (yy_ - 579) ** 2 <= 14 ** 2
    d = np.abs(fb[circ] - b14[circ]).max()
    out['areola_%d_max_change' % cx] = float(d)

# breast top (soft, no ink): v14's top was read as ~545 on a slow luma ramp. Measure where the
# new image reaches the luma v14 has at row 545 (iso-luma crossing), per column, then the median.
L14 = b14 @ [.299, .587, .114]
def top_iso(x):
    lv = L14[545, x]
    for y in range(520, 575):
        if lb[y, x] >= lv - 0.25:
            return y
    return None
ts = {x: top_iso(x) for x in (700, 710, 720, 730, 740, 860, 870, 880, 890, 900)}
out['breast_top_iso_rows'] = ts
out['breast_top'] = float(np.median([v for v in ts.values() if v is not None]))


def first_dark(col, y0, y1, thr=60):
    for y in range(y0, y1):
        if col[y] < thr:
            return y
    return None


def last_dark(col, y0, y1, thr=60):
    r = None
    for y in range(y0, y1):
        if col[y] < thr:
            r = y
    return r


for side, xa in (('left', 713), ('right', 887)):
    o = {}
    o['hem_top_clothed'] = first_dark(lc[:, xa], 590, 630, 90)
    o['hem_bottom_clothed'] = last_dark(lc[:, xa], 595, 630, 90)
    # bare tan line at the apex column: first row with G/R < 0.745 below 600
    for y in range(600, 660):
        p = fb[y, xa]
        if p[1] / p[0] < 0.745 and lb[y, xa] > 100:
            o['tan_line_bare'] = y; break
    for y in range(600, 660):
        p = fc[y, xa]
        if p[1] / p[0] < 0.745 and lc[y, xa] > 100 and y > (o['hem_bottom_clothed'] or 0):
            o['tan_line_clothed'] = y; break
    # lowest fold: lowest ink row over the lower-pole columns
    xs = range(700, 741) if side == 'left' else range(860, 901)
    o['fold_lowest_ink_row'] = max(last_dark(lb[:, x], 630, 670, 60) or 0 for x in xs)
    # lateral edge at y 593 (ink centre), width to the target medial edge
    row = lb[593]
    if side == 'left':
        ink = [x for x in range(645, 668) if row[x] < 60]
    else:
        ink = [x for x in range(932, 956) if row[x] < 60]
    o['lateral_ink_centre_x_at_593'] = float(np.mean(ink)) if ink else None
    out[side] = o
out['nipple_y'] = 579
lw = 786 - out['left']['lateral_ink_centre_x_at_593']
out['width_left'] = lw
out['mound_height'] = out['left']['fold_lowest_ink_row'] - out['breast_top']

# comparison table (front px; side via the chest transform y_side = y_front - 5.19)
cmp_ = []
def row(name, mine, side, tgt, tol):
    cmp_.append(dict(level=name, artist_C=mine, side_in_front_px=side, target=tgt, tol=tol,
                     d_side=None if side is None or mine is None else round(mine - side, 1),
                     within_target=None if mine is None else abs(mine - tgt) <= tol + 0.5))
row('breast top (soft)', round(out['breast_top'], 1), SL['top'], TL['breast_top'], TL['tolerance_px']['breast_top'])
row('nipple', 579, SL['nipple'], TL['nipple'], 0)
row('hem top at apex', out['left']['hem_top_clothed'], SL['hem_top'], TL['hem_top_at_apex'], TL['tolerance_px']['hem'])
row('hem bottom at apex', out['left']['hem_bottom_clothed'], SL['hem_bottom'], TL['hem_bottom_at_apex'], TL['tolerance_px']['hem'])
row('bare tan line at apex', out['left']['tan_line_bare'], None, TL['bare_tan_line_at_apex'], TL['tolerance_px']['tan_line'])
row('lowest fold (ink centre)', out['left']['fold_lowest_ink_row'] - 1, SL['fold'], TL['fold_lowest'], TL['tolerance_px']['fold'])
out['compare'] = cmp_
out['side_base_height_px'] = 116
out['front_mound_height_px'] = round(out['mound_height'] - 1, 1)
json.dump(out, open(os.path.join(HERE, 'crossview.json'), 'w'), indent=1)
for r in cmp_:
    print(r)
print('areola change', out['areola_709_max_change'], out['areola_891_max_change'], 'top iso rows', ts)
print('left', out['left']); print('right', out['right']); print('width', lw, 'height', out['front_mound_height_px'])

# ---- level sheet: front (C) | side (her-left, chest transform) for bare and clothed
S = 3
fbox = (625, 500, 975, 690)
sx0, sx1 = 560, 820
dy = 5.187
rows = []
for kind, front in (('bare', fb), ('clothed', fc)):
    side = Image.open(os.path.join(F14, 'herleft', '%s_v14.png' % kind)).convert('RGB')
    F = Image.fromarray(front.astype(np.uint8)).crop(fbox).resize(((fbox[2] - fbox[0]) * S, (fbox[3] - fbox[1]) * S), Image.NEAREST)
    sy0 = fbox[1] - dy; sy1 = fbox[3] - dy
    Sd = side.crop((sx0, int(round(sy0)), sx1, int(round(sy1)))).resize(((sx1 - sx0) * S, (fbox[3] - fbox[1]) * S), Image.NEAREST)
    P = Image.new('RGB', (F.width + Sd.width + 10, F.height + 20), 'white')
    P.paste(F, (0, 20)); P.paste(Sd, (F.width + 10, 20))
    d = ImageDraw.Draw(P)
    d.text((4, 3), 'front v16chest artist C (%s), front px' % kind, fill='black')
    d.text((F.width + 14, 3), 'her-left side v14, chest transform y_side = y_front - 5.19', fill='black')
    lv = [('breast top 535', 535, (255, 140, 0)), ('nipple 579', 579, (0, 150, 255)), ('hem top 605', 605, (0, 160, 0)),
          ('hem bottom 618', 618, (0, 110, 0)), ('tan line 627', 627, (220, 0, 220)), ('fold 651', 651, (230, 0, 0))]
    for name, yv, col in lv:
        Y = 20 + int(round((yv - fbox[1]) * S))
        for X in range(0, P.width, 8):
            d.line([(X, Y), (X + 4, Y)], fill=col, width=1)
        d.text((4, Y - 11), name, fill=col)
    rows.append(P)
sheet = Image.new('RGB', (rows[0].width, sum(r.height for r in rows) + 10), 'white')
yo = 0
for r in rows:
    sheet.paste(r, (0, yo)); yo += r.height + 10
sheet.save(os.path.join(HERE, 'levels_front_side.png'))
