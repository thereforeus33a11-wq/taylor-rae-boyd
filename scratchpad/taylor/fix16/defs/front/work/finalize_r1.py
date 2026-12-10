"""Copy the rendered front layers to the delivery names and build sheet_front.png.

Deliverables (fix16/defs/front/):
  {bare,clothed}_defs_layer.png   RGBA definition layer (alpha_composite onto v14 = composite)
  {bare,clothed}_defs_mask.png    change mask (white = layer alpha > 0)
  {bare,clothed}_v16defs.png      composite (v14 + layer)
  {bare,clothed}_strokes.json     vector source (written by build_strokes.py)
  sheet_front.png                 v14 vs v16defs crops of every changed region at 2x
"""
import os, shutil
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
FRONT = os.path.abspath(os.path.join(HERE, '..'))
T = os.path.abspath(os.path.join(FRONT, '..', '..', '..'))
OUT = os.path.join(FRONT, 'out')

import subprocess
TOOLS = os.path.join(T, 'fix16', 'defs', 'tools')
for k in ('bare', 'clothed'):
    p = os.path.join(OUT, f'front_{k}_defs')
    shutil.copyfile(p + '_layer.png', os.path.join(FRONT, f'{k}_defs_layer.png'))
    shutil.copyfile(p + '_change.png', os.path.join(FRONT, f'{k}_defs_mask.png'))
    shutil.copyfile(p + '_composite.png', os.path.join(FRONT, f'{k}_v16defs.png'))
    # gate on the delivered files (fix round 1: strand protect + junction allow masks)
    r = subprocess.run(['python3', os.path.join(TOOLS, 'gate.py'), '--base', os.path.join(T, 'fix14', 'front', f'{k}_v14.png'),
                        '--composite', os.path.join(FRONT, f'{k}_v16defs.png'),
                        '--layer', os.path.join(FRONT, f'{k}_defs_layer.png'),
                        '--ink', p + '_ink.png', '--change', os.path.join(FRONT, f'{k}_defs_mask.png'),
                        '--view', 'front', '--kind', k,
                        '--protect', os.path.join(T, 'fix16', 'chest', 'measure', 'allowed_mask.png'),
                        '--protect', os.path.join(FRONT, 'masks', 'protect_strand_L.png'),
                        '--allow-ink', os.path.join(FRONT, 'masks', f'allow_{k}.png'),
                        '--out', os.path.join(FRONT, f'{k}_defs_gate')], capture_output=True, text=True)
    print(k, [l for l in r.stdout.splitlines() if 'RESULT' in l or 'crop sheets' in l])

# regions: union of both change masks, grouped
m = np.zeros((2528, 1696), bool)
for k in ('bare', 'clothed'):
    m |= np.array(Image.open(os.path.join(FRONT, f'{k}_defs_mask.png')).convert('L')) > 0
lab, n = ndi.label(ndi.binary_dilation(m, iterations=14))
boxes = []
for sl in ndi.find_objects(lab):
    y0, y1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
    boxes.append([x0, y0, x1, y1])
# merge overlapping / near boxes
merged = True
while merged:
    merged = False
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            a, b = boxes[i], boxes[j]
            if a[0] <= b[2] + 10 and b[0] <= a[2] + 10 and a[1] <= b[3] + 10 and b[1] <= a[3] + 10:
                boxes[i] = [min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3])]
                boxes.pop(j)
                merged = True
                break
        if merged:
            break
boxes.sort(key=lambda b: (b[1], b[0]))
names = {}
ims = {}
for k in ('bare', 'clothed'):
    ims[k, 'v14'] = Image.open(os.path.join(T, 'fix14', 'front', f'{k}_v14.png')).convert('RGB')
    ims[k, 'v16'] = Image.open(os.path.join(FRONT, f'{k}_v16defs.png')).convert('RGB')
S = 2
cols = [('bare', 'v14'), ('bare', 'v16'), ('clothed', 'v14'), ('clothed', 'v16')]
rows = []
for b in boxes:
    w, h = (b[2] - b[0]) * S, (b[3] - b[1]) * S
    row = Image.new('RGB', (max(4 * (w + 8), 420), h + 34), 'white')
    d = ImageDraw.Draw(row)
    d.text((3, 2), f'box x{b[0]}-{b[2]} y{b[1]}-{b[3]}', fill=(0, 0, 160))
    for i, c in enumerate(cols):
        row.paste(ims[c].crop(tuple(b)).resize((w, h), Image.NEAREST), (i * (w + 8), 34))
        d.text((i * (w + 8) + 3, 18), f'{c[0][0].upper()} {"v14" if c[1] == "v14" else "v16"}', fill=(180, 0, 0))
    rows.append(row)
# pack rows: split very wide ones are fine; stack vertically
W = max(r.width for r in rows)
H = sum(r.height + 10 for r in rows) + 30
sheet = Image.new('RGB', (W, H), (235, 235, 235))
d = ImageDraw.Draw(sheet)
d.text((6, 8), 'front definition layer (fix16/defs): v14 vs v16defs, every changed region, 2x nearest', fill=(0, 0, 0))
y = 30
for r in rows:
    sheet.paste(r, (0, y))
    y += r.height + 10
sheet.save(os.path.join(FRONT, 'sheet_front.png'))
print('boxes', boxes)
print('sheet', os.path.join(FRONT, 'sheet_front.png'), sheet.size)
