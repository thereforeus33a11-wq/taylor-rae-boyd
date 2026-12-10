#!/usr/bin/env python3
"""Copy the rendered outputs to the delivery names and build sheet_back.png
(v14 | v16defs crops of every changed region at 2x, bare and clothed)."""
import shutil

import cv2
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

T = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
B = T + '/fix16/defs/back'

rows = []
for kind in ('bare', 'clothed'):
    pre = f'{B}/out/back_{kind}_defs'
    shutil.copyfile(pre + '_layer.png', f'{B}/{kind}_defs_layer.png')
    shutil.copyfile(pre + '_change.png', f'{B}/{kind}_defs_mask.png')
    shutil.copyfile(pre + '_composite.png', f'{B}/{kind}_v16defs.png')
    base = Image.open(f'{T}/fix14/back/{kind}_v14.png').convert('RGB')
    comp = Image.open(f'{B}/{kind}_v16defs.png').convert('RGB')
    ch = np.array(Image.open(f'{B}/{kind}_defs_mask.png')) > 0
    m = cv2.dilate(ch.astype(np.uint8), np.ones((41, 41), np.uint8)) > 0
    lab, n = ndi.label(m)
    boxes = []
    for sl in ndi.find_objects(lab):
        y0, y1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
        # split tall regions into <= 260 px tiles
        for ty in range(y0, y1, 260):
            boxes.append((x0, ty, x1, min(ty + 260, y1)))
    boxes.sort(key=lambda b: (b[1], b[0]))
    for (x0, y0, x1, y1) in boxes:
        w, h = (x1 - x0) * 2, (y1 - y0) * 2
        tile = Image.new('RGB', (w * 2 + 10, h + 18), (40, 40, 40))
        tile.paste(base.crop((x0, y0, x1, y1)).resize((w, h), Image.LANCZOS), (0, 18))
        tile.paste(comp.crop((x0, y0, x1, y1)).resize((w, h), Image.LANCZOS), (w + 10, 18))
        d = ImageDraw.Draw(tile)
        d.text((4, 3), f'back {kind}  v14  x{x0}-{x1} y{y0}-{y1}  (2x)', fill=(255, 230, 80))
        d.text((w + 14, 3), 'v16defs', fill=(255, 230, 80))
        rows.append(tile)

# pack tiles into a sheet, max width 2200
maxw = 2200
lines, cur, cw, chh = [], [], 0, 0
for t in rows:
    if cw + t.width > maxw and cur:
        lines.append((cur, chh))
        cur, cw, chh = [], 0, 0
    cur.append(t)
    cw += t.width + 8
    chh = max(chh, t.height)
if cur:
    lines.append((cur, chh))
W = max(sum(t.width + 8 for t in l) for l, _ in lines)
H = sum(h + 8 for _, h in lines) + 30
sheet = Image.new('RGB', (W, H), (25, 25, 25))
d = ImageDraw.Draw(sheet)
d.text((6, 8), 'Taylor back view: v14 vs v16 definition layer (fix16/defs/back), every changed region, 2x', fill='white')
y = 30
for l, h in lines:
    x = 0
    for t in l:
        sheet.paste(t, (x, y))
        x += t.width + 8
    y += h + 8
sheet.save(f'{B}/sheet_back.png')
print('sheet', sheet.size, 'tiles', len(rows))
