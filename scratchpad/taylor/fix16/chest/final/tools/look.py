#!/usr/bin/env python3
"""look.py - quick looks: look.py <out> <x0> <y0> <x1> <y1> <scale> img1 [img2 ...] [--stretch lo hi]
Side by side, nearest-neighbour zoom; --stretch maps luma lo..hi to 0..255 (grey)."""
import sys
import numpy as np
from PIL import Image, ImageDraw
a = sys.argv[1:]
st = None
if '--stretch' in a:
    i = a.index('--stretch'); st = (float(a[i + 1]), float(a[i + 2])); a = a[:i] + a[i + 3:]
out = a[0]; x0, y0, x1, y1, sc = map(int, a[1:6]); ims = a[6:]
tiles = []
for p in ims:
    im = np.asarray(Image.open(p).convert('RGB')).astype(float)[y0:y1, x0:x1]
    if st:
        Y = im @ [.299, .587, .114]
        g = np.clip((Y - st[0]) / (st[1] - st[0]), 0, 1) * 255
        im = np.stack([g] * 3, -1)
    t = Image.fromarray(im.astype(np.uint8)).resize(((x1 - x0) * sc, (y1 - y0) * sc), Image.NEAREST)
    tiles.append((p, t))
W = sum(t.width for _, t in tiles) + 8 * (len(tiles) - 1)
P = Image.new('RGB', (W, tiles[0][1].height + 16), 'white')
d = ImageDraw.Draw(P); x = 0
for p, t in tiles:
    P.paste(t, (x, 16)); d.text((x + 2, 2), p.split('/')[-1] + ' [%d,%d]-[%d,%d]' % (x0, y0, x1, y1), fill='black'); x += t.width + 8
P.save(out)
