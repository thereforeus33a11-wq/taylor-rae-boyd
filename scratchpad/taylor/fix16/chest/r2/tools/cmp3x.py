#!/usr/bin/env python3
"""cmp3x.py v14 new out [x0 y0 x1 y1] [scale] - side-by-side v14 | new, nearest-neighbour zoom."""
import sys
from PIL import Image, ImageDraw
a, b, out = sys.argv[1:4]
box = tuple(map(int, sys.argv[4:8])) if len(sys.argv) > 7 else (620, 495, 980, 690)
sc = int(sys.argv[8]) if len(sys.argv) > 8 else 3
A = Image.open(a).convert('RGB').crop(box)
B = Image.open(b).convert('RGB').crop(box)
A = A.resize((A.width * sc, A.height * sc), Image.NEAREST)
B = B.resize((B.width * sc, B.height * sc), Image.NEAREST)
P = Image.new('RGB', (A.width * 2 + 12, A.height + 22), 'white')
P.paste(A, (0, 22)); P.paste(B, (A.width + 12, 22))
d = ImageDraw.Draw(P)
d.text((4, 4), 'v14  %s' % a.split('/')[-1], fill='black')
d.text((A.width + 16, 4), 'new  %s' % b.split('/')[-1], fill='black')
P.save(out)
