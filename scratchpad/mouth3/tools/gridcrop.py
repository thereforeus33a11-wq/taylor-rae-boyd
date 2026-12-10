"""Crop a region of an image (original px coords) and draw a labelled coordinate grid, for measuring references.
usage: gridcrop.py in out x0 y0 x1 y1 outwidth step"""
import sys
from PIL import Image, ImageDraw
src, out = sys.argv[1], sys.argv[2]
x0, y0, x1, y1, ow, step = map(int, sys.argv[3:9])
im = Image.open(src).convert('RGB').crop((x0, y0, x1, y1))
k = ow / (x1 - x0)
im = im.resize((ow, int((y1 - y0) * k)), Image.LANCZOS)
d = ImageDraw.Draw(im)
for gx in range((x0 // step + 1) * step, x1, step):
    X = (gx - x0) * k
    d.line([(X, 0), (X, im.height)], fill=(0, 255, 255), width=1)
    d.text((X + 2, 2), str(gx), fill=(255, 255, 0))
for gy in range((y0 // step + 1) * step, y1, step):
    Y = (gy - y0) * k
    d.line([(0, Y), (im.width, Y)], fill=(0, 255, 255), width=1)
    d.text((2, Y + 2), str(gy), fill=(255, 255, 0))
im.save(out)
