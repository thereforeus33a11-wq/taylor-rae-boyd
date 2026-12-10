#!/usr/bin/env python3
"""gridcrop.py IMG OUT x0 y0 x1 y1 [scale] [step]: crop with a labelled coordinate grid (image coords)."""
import sys
from PIL import Image, ImageDraw, ImageFont
p, out = sys.argv[1], sys.argv[2]
x0, y0, x1, y1 = map(int, sys.argv[3:7])
sc = float(sys.argv[7]) if len(sys.argv) > 7 else 2
st = int(sys.argv[8]) if len(sys.argv) > 8 else 20
im = Image.open(p).convert('RGB').crop((x0, y0, x1, y1))
im = im.resize((int(im.width * sc), int(im.height * sc)), Image.NEAREST)
d = ImageDraw.Draw(im)
try:
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 11)
except Exception:
    f = ImageFont.load_default()
for x in range((x0 // st + 1) * st, x1, st):
    X = (x - x0) * sc
    d.line([(X, 0), (X, im.height)], fill=(0, 255, 255) if x % (5 * st) else (255, 0, 255), width=1)
    d.text((X + 2, 2), str(x), fill=(0, 0, 255), font=f)
for y in range((y0 // st + 1) * st, y1, st):
    Y = (y - y0) * sc
    d.line([(0, Y), (im.width, Y)], fill=(0, 255, 255) if y % (5 * st) else (255, 0, 255), width=1)
    d.text((2, Y + 2), str(y), fill=(0, 0, 255), font=f)
im.save(out)
