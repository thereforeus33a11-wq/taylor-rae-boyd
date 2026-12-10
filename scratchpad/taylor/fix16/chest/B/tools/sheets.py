#!/usr/bin/env python3
"""sheets.py - aligned front | side level sheets (clothed, bare) at 3x.
Side rows are mapped to front rows with the chest transform (align.json):
y_front = y_side + 5.187 (applied as a 5 px row shift; the 0.19 px rest is under 1 display px).
Lines are the target levels in front px (the side's own levels mapped the same way)."""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
BDIR = os.path.abspath(os.path.join(HERE, '..'))
ROOT = os.path.abspath(os.path.join(BDIR, '..', '..', '..'))
S = 3
FY0, FY1 = 505, 680                   # front rows shown
FX0, FX1 = 620, 980                   # front columns shown (both breasts)
SX0, SX1 = 540, 760                   # side columns shown (her-left profile)
SHIFT = 5                             # side row = front row - 5
LEVELS = [  # (front y, label, colour)
    (535, 'breast top 535 (side 530)', (40, 120, 220)),
    (579, 'nipple 579 (side 576 -> 581)', (200, 60, 160)),
    (605, 'hem top 605 (side 600)', (220, 40, 40)),
    (618, 'hem bottom 618 (side 613)', (220, 120, 0)),
    (627, 'tan line 627 (9 px strip; side 629 -> 634)', (0, 150, 90)),
    (651, 'fold 651 (side 646)', (90, 40, 200)),
]


def font(sz):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', '/usr/share/fonts/dejavu/DejaVuSans.ttf'):
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()


def panel(img, x0, x1, y0, y1):
    a = img[y0:y1, x0:x1]
    return Image.fromarray(a).resize(((x1 - x0) * S, (y1 - y0) * S), Image.NEAREST)


def sheet(state, front_path, out):
    fr = np.asarray(Image.open(front_path).convert('RGB'))
    v14 = np.asarray(Image.open(os.path.join(ROOT, 'fix14', 'front', '%s_v14.png' % state)).convert('RGB'))
    sd = np.asarray(Image.open(os.path.join(ROOT, 'fix14', 'herleft', '%s_v14.png' % state)).convert('RGB'))
    pv = panel(v14, FX0, FX1, FY0, FY1)
    pf = panel(fr, FX0, FX1, FY0, FY1)
    ps = panel(sd, SX0, SX1, FY0 - SHIFT, FY1 - SHIFT)
    gap, ml, top = 12, 330, 40
    W = ml + pv.width + gap + pf.width + gap + ps.width + 10
    H = top + pf.height + 30
    im = Image.new('RGB', (W, H), (255, 255, 255))
    xs = [ml, ml + pv.width + gap, ml + pv.width + gap + pf.width + gap]
    for p, x in zip((pv, pf, ps), xs):
        im.paste(p, (x, top))
    d = ImageDraw.Draw(im, 'RGBA')
    f, fb = font(15), font(18)
    d.text((xs[0], 8), 'front v14 (%s)' % state, fill=(0, 0, 0), font=fb)
    d.text((xs[1], 8), 'front v16 chest B (%s)' % state, fill=(0, 0, 0), font=fb)
    d.text((xs[2], 8), 'side her-left v14, row +5 (chest transform)', fill=(0, 0, 0), font=fb)
    for y, lab, col in LEVELS:
        yy = top + int(round((y - FY0 + 0.5) * S))
        for x in xs:
            pw = pv.width if x != xs[2] else ps.width
            d.line([(x, yy), (x + pw, yy)], fill=col + (200,), width=1)
        d.text((8, yy - 9), lab, fill=col, font=f)
    # the side's own tan line (634) differs from the front target (627): dashed on the side
    yy = top + int(round((634 - FY0 + 0.5) * S))
    for x in range(xs[2], xs[2] + ps.width, 12):
        d.line([(x, yy), (x + 6, yy)], fill=(0, 150, 90, 200), width=1)
    d.text((xs[2] + 4, yy + 2), 'side tan 634', fill=(0, 150, 90), font=f)
    d.text((8, H - 24), 'front px rows %d-%d at %dx; levels from measure/target.json; side mapped y_f = y_s + 5.187' % (FY0, FY1, S),
           fill=(80, 80, 80), font=f)
    im.save(out)
    print('wrote', out, im.size)


if __name__ == '__main__':
    for st in ('clothed', 'bare'):
        sheet(st, os.path.join(BDIR, '%s_v16chest.png' % st), os.path.join(BDIR, 'levels_%s.png' % st))
