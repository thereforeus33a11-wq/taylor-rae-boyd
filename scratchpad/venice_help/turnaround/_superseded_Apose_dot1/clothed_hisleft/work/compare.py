#!/usr/bin/env python3
"""Side-by-side at equal figure height. Usage: compare.py OUT.png REF.png CAND.png [CAND2.png ...]
Crops each image to the figure bbox (pixels differing from the border colour), scales every figure to the same
height, and draws landmark lines measured on the reference (fractions of figure height)."""
import sys
import numpy as np
from PIL import Image, ImageDraw
def bbox(path):
    im = Image.open(path).convert('RGB'); a = np.asarray(im).astype(int)
    border = np.concatenate([a[:8].reshape(-1,3), a[-8:].reshape(-1,3), a[:, :8].reshape(-1,3), a[:, -8:].reshape(-1,3)])
    bg = np.median(border, axis=0)
    d = np.abs(a - bg).sum(axis=2) > 60
    rows = np.where(d.sum(axis=1) > 3)[0]; cols = np.where(d.sum(axis=0) > 3)[0]
    return im, (cols[0], rows[0], cols[-1]+1, rows[-1]+1), d
out = sys.argv[1]; paths = sys.argv[2:]
H = 1400; tiles = []
for p in paths:
    im, (x0, y0, x1, y1), d = bbox(p)
    pad = 20
    crop = im.crop((max(0, x0-pad), y0, min(im.width, x1+pad), y1))
    s = H / (y1 - y0); crop = crop.resize((round(crop.width*s), H), Image.LANCZOS)
    print(f'{p.split("/")[-1]}: size={im.size} fig_bbox={(x0,y0,x1,y1)} fig_h={y1-y0} top_margin={y0} bottom_margin={im.height-y1} '
          f'fig_h/img_h={(y1-y0)/im.height:.3f}')
    # width profile at landmark fractions
    prof = []
    for f in (0.2, 0.38, 0.47, 0.55, 0.62, 0.75, 0.9):
        r = y0 + int(f*(y1-y0)); w = d[r].nonzero()[0]
        prof.append(f'{f:.2f}:{(w[-1]-w[0])/(y1-y0):.3f}' if len(w) else f'{f}:-')
    print('   width/figheight at', ' '.join(prof))
    tiles.append(crop)
W = sum(t.width for t in tiles) + 20*(len(tiles)+1)
canvas = Image.new('RGB', (W, H+40), (200, 200, 200)); x = 20
for t in tiles: canvas.paste(t, (x, 20)); x += t.width + 20
dr = ImageDraw.Draw(canvas)
for i in range(1, 20):
    y = 20 + int(H*i/20); dr.line([(0, y), (W, y)], fill=(255, 0, 0) if i % 5 == 0 else (120, 120, 255), width=1)
canvas.save(out); print('saved', out, canvas.size)
