#!/usr/bin/env python3
"""gestalt.py <out> <scale> - v14 front | new front | side (her-left), clothed row and bare row.
Side rows aligned with the chest transform (side row = front row - 5). Lanczos resize (as a
viewer would show it) at the given scale (1 or 1.5)."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); FD = os.path.abspath(os.path.join(HERE, '..'))
R = os.path.abspath(os.path.join(FD, '..', '..', '..'))
out, sc = sys.argv[1], float(sys.argv[2])
fy0, fy1 = 440, 720
rows = []
for kind in ('clothed', 'bare'):
    f14 = Image.open(os.path.join(R, 'fix14', 'front', kind + '_v14.png')).convert('RGB').crop((560, fy0, 1040, fy1))
    fn = Image.open(os.path.join(FD, kind + '_v16chest.png')).convert('RGB').crop((560, fy0, 1040, fy1))
    sd = Image.open(os.path.join(R, 'fix14', 'herleft', kind + '_v14.png')).convert('RGB').crop((520, fy0 - 5, 1000, fy1 - 5))
    rows.append([f14, fn, sd])
w, h = rows[0][0].size
W, H = int(w * sc), int(h * sc)
P = Image.new('RGB', (3 * W + 20, 2 * H + 40), 'white')
d = ImageDraw.Draw(P)
for r, row in enumerate(rows):
    for c, im in enumerate(row):
        P.paste(im.resize((W, H), Image.LANCZOS), (c * (W + 10), 20 + r * (H + 20)))
for c, t in enumerate(['front v14', 'front v16chest (final)', 'side her-left v14 (rows -5)']):
    d.text((c * (W + 10) + 4, 4), t, fill='black')
P.save(out)
