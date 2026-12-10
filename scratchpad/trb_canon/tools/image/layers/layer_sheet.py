"""Contact sheet of every layer (cropped to its bbox, on a checkerboard) + an edge test on a new background."""
import numpy as np, json
from PIL import Image, ImageDraw

import os, sys
A = os.environ.get('TAYLOR_LAYERS_WORK') or sys.exit('set TAYLOR_LAYERS_WORK to the layers work folder (src/clothed_front_v2.png, work/, layers/)')
man = json.load(open(A + '/layers/manifest.json'))


def checker(w, h, s=8):
    y, x = np.mgrid[0:h, 0:w]
    c = ((x // s + y // s) % 2).astype(np.uint8)
    a = np.where(c[..., None] == 1, [205, 205, 210], [245, 245, 250]).astype(np.uint8)
    return Image.fromarray(a)


cells = []
for l in man['layers']:
    im = Image.open(A + '/' + l['file'])
    bb = l['bbox']
    if l['name'] == 'BG':
        bb = [0, 0, im.width, im.height]
    pad = 4
    bb = [max(0, bb[0] - pad), max(0, bb[1] - pad), min(im.width, bb[2] + pad), min(im.height, bb[3] + pad)]
    c = im.crop(bb)
    tw, th = 230, 300
    s = min(tw / c.width, th / c.height)
    s = min(s, 4.0)
    c = c.resize((max(1, int(c.width * s)), max(1, int(c.height * s))), Image.LANCZOS if s < 1 else Image.NEAREST)
    bgc = checker(c.width, c.height)
    bgc.paste(c, (0, 0), c)
    cells.append((l, bgc, s))

cols = 6
cw, ch = 240, 330
rows = (len(cells) + cols - 1) // cols
sheet = Image.new('RGB', (cols * cw + 10, rows * ch + 40), (255, 255, 255))
d = ImageDraw.Draw(sheet)
d.text((10, 8), 'Route A: the v2 clothed front split into 22 RGBA layers (bottom to top). Scale shown per cell.', fill=(0, 0, 0))
for i, (l, c, s) in enumerate(cells):
    x = 10 + (i % cols) * cw
    y = 30 + (i // cols) * ch
    sheet.paste(c, (x, y + 16))
    d.text((x, y), f"{l['z']:02d} {l['name'].lower()}  x{s:.2f}", fill=(0, 0, 0))
sheet.save(A + '/proof/layers_sheet.jpg', quality=88)

# edge test: all layers except BG over a saturated new background, 1:1 crops
H, W = 2496, 1664
comp = np.zeros((H, W, 3))
comp[:] = (40, 70, 140)
for l in man['layers']:
    if l['name'] == 'BG':
        continue
    a = np.asarray(Image.open(A + '/' + l['file'])).astype(np.float64)
    al = a[..., 3:4] / 255.0
    comp = comp * (1 - al) + a[..., :3] * al
comp = np.clip(np.round(comp), 0, 255).astype(np.uint8)
Image.fromarray(comp).resize((W // 4, H // 4), Image.LANCZOS).save(A + '/proof/figure_on_new_bg_small.png')
boxes = [(860, 120, 1060, 320), (930, 380, 1030, 610), (230, 1100, 430, 1300)]
row = Image.new('RGB', (sum(2 * (b[2] - b[0]) for b in boxes) + 40, 2 * max(b[3] - b[1] for b in boxes) + 24), (255, 255, 255))
x = 10
dr = ImageDraw.Draw(row)
for b in boxes:
    c = Image.fromarray(comp).crop(b)
    c = c.resize((c.width * 2, c.height * 2), Image.NEAREST)
    row.paste(c, (x, 20))
    dr.text((x, 4), f'x{b[0]}-{b[2]} y{b[1]}-{b[3]} at 2x', fill=(0, 0, 0))
    x += c.width + 10
row.save(A + '/proof/edges_on_new_bg_2x.png')
