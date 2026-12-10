#!/usr/bin/env python3
"""grid.py IMG OUT x0 y0 x1 y1 [scale] [img2 ...]: crop at scale with a 10 px grid and labels; several images side by side."""
import sys
import numpy as np
from PIL import Image, ImageDraw
args = sys.argv[1:]
out = args[1]; x0, y0, x1, y1 = [int(v) for v in args[2:6]]
s = int(args[6]) if len(args) > 6 else 4
imgs = [args[0]] + args[7:]
tiles = []
for p in imgs:
    im = Image.open(p).convert("RGB").crop((x0, y0, x1, y1)).resize(((x1 - x0) * s, (y1 - y0) * s), Image.NEAREST)
    d = ImageDraw.Draw(im)
    for x in range((x0 // 10 + 1) * 10, x1, 10):
        X = (x - x0) * s
        d.line([(X, 0), (X, im.height)], fill=(0, 160, 255) if x % 50 else (255, 0, 0), width=1)
        if x % 20 == 0: d.text((X + 2, 2), str(x), fill=(0, 0, 255))
    for y in range((y0 // 10 + 1) * 10, y1, 10):
        Y = (y - y0) * s
        d.line([(0, Y), (im.width, Y)], fill=(0, 160, 255) if y % 50 else (255, 0, 0), width=1)
        if y % 20 == 0: d.text((2, Y + 2), str(y), fill=(0, 0, 255))
    tiles.append(im)
Wt = sum(t.width for t in tiles) + 8 * (len(tiles) - 1)
canvas = Image.new("RGB", (Wt, tiles[0].height), (255, 255, 255))
x = 0
for t in tiles:
    canvas.paste(t, (x, 0)); x += t.width + 8
canvas.save(out); print(canvas.size)
