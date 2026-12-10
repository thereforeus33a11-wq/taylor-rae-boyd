#!/usr/bin/env python3
"""make_sheet.py - B/sheet.png (clothed) and B/sheet_bare.png: v14 | v15face (r1) | v17 candidate B, head at 1x, 2x, 3x
(2x/3x Lanczos)."""
import os, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
from f17lib import V14, V15
B = os.path.abspath(os.path.join(HERE, '..'))
F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 18)
ROWS = [('1x', (560, 20, 1042, 490), 1), ('2x', (640, 90, 960, 420), 2), ('3x', (690, 195, 910, 380), 3)]


def build(kind, out):
    items = [(V14[kind], 'v14 %s' % kind), (V15[('r1', kind)], 'v15face (r1) %s' % kind),
             (os.path.join(B, '%s_v17face.png' % kind), 'v17face candidate B %s' % kind)]
    ims = [(Image.open(p).convert('RGB'), l) for p, l in items]
    tiles = []
    for name, box, s in ROWS:
        row = []
        for im, l in ims:
            c = im.crop(box)
            if s > 1:
                c = c.resize((c.width * s, c.height * s), Image.LANCZOS)
            row.append((c, '%s  %s' % (l, name)))
        tiles.append(row)
    gap, top = 10, 26
    W = max(sum(t[0].width for t in r) + gap * (len(r) - 1) for r in tiles)
    H = sum(r[0][0].height + top for r in tiles) + gap * (len(tiles) - 1)
    S = Image.new('RGB', (W, H), 'white')
    d = ImageDraw.Draw(S)
    y = 0
    for r in tiles:
        x = 0
        for im, l in r:
            d.text((x + 4, y + 3), l, fill=(0, 0, 0), font=F)
            S.paste(im, (x, y + top))
            x += im.width + gap
        y += r[0][0].height + top + gap
    S.save(out)
    print(out, S.size)


build('clothed', os.path.join(B, 'sheet.png'))
build('bare', os.path.join(B, 'sheet_bare.png'))
