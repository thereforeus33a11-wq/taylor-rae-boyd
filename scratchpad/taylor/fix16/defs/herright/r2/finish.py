"""r2 finish: copy deliverables from r2/out, check PIL alpha_composite(v14, layer) == v16defs, build sheet_herright.png
(v14 | v16defs crops of every changed region at 2x, bare and clothed) and the her-left mirror comparison."""
import shutil, numpy as np
from scipy import ndimage as ndi
from PIL import Image, ImageDraw
T = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
H = T + '/fix16/defs/herright'; O = H + '/r2/out'
for k in ['bare', 'clothed']:
    shutil.copyfile(f'{O}/{k}_defs_layer.png', f'{H}/{k}_defs_layer.png')
    shutil.copyfile(f'{O}/{k}_defs_change.png', f'{H}/{k}_defs_mask.png')
    shutil.copyfile(f'{O}/{k}_defs_composite.png', f'{H}/{k}_v16defs.png')
    base = Image.open(f'{T}/fix14/herright/{k}_v14.png').convert('RGBA')
    lay = Image.open(f'{H}/{k}_defs_layer.png').convert('RGBA')
    comp = np.array(Image.alpha_composite(base, lay).convert('RGB'))
    v16 = np.array(Image.open(f'{H}/{k}_v16defs.png').convert('RGB'))
    print(k, 'alpha_composite == v16defs:', bool((comp == v16).all()), 'changed px', int(np.array(Image.open(f'{H}/{k}_defs_mask.png').convert('L')).astype(bool).sum()))

S = 2
tiles = []
for k in ['bare', 'clothed']:
    base = Image.open(f'{T}/fix14/herright/{k}_v14.png').convert('RGB')
    v16 = Image.open(f'{H}/{k}_v16defs.png').convert('RGB')
    ch = np.array(Image.open(f'{H}/{k}_defs_mask.png').convert('L')) > 0
    lab, n = ndi.label(ndi.binary_dilation(ch, iterations=14))
    boxes = []
    for sl in ndi.find_objects(lab):
        y0, y1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
        boxes.append((max(0, x0 - 6), max(0, y0 - 6), x1 + 6, y1 + 6))
    boxes.sort(key=lambda b: (b[1], b[0]))
    for (x0, y0, x1, y1) in boxes:
        w, h = (x1 - x0) * S, (y1 - y0) * S
        t = Image.new('RGB', (2 * w + 10, h + 18), (28, 28, 28)); d = ImageDraw.Draw(t)
        t.paste(base.crop((x0, y0, x1, y1)).resize((w, h), Image.NEAREST), (0, 18))
        t.paste(v16.crop((x0, y0, x1, y1)).resize((w, h), Image.NEAREST), (w + 10, 18))
        d.text((2, 3), f'{k} v14 | v16defs  ({x0},{y0})-({x1},{y1}) 2x', fill=(255, 230, 0))
        tiles.append(t)
# pack tiles in rows
maxw = 2600; rows = []; cur = []; cw = 0
for t in tiles:
    if cur and cw + t.width + 12 > maxw:
        rows.append(cur); cur = []; cw = 0
    cur.append(t); cw += t.width + 12
rows.append(cur)
W = max(sum(t.width + 12 for t in r) for r in rows); Ht = sum(max(t.height for t in r) + 12 for r in rows) + 30
sheet = Image.new('RGB', (W, Ht), (18, 18, 18)); d = ImageDraw.Draw(sheet)
d.text((6, 8), 'herright round 2: v14 (left) | v16defs (right) for every changed region, 2x nearest. Bare first, then clothed.', fill=(255, 255, 255))
y = 30
for r in rows:
    x = 6
    for t in r:
        sheet.paste(t, (x, y)); x += t.width + 12
    y += max(t.height for t in r) + 12
sheet.save(f'{H}/sheet_herright.png')
print('sheet', sheet.size, 'tiles', len(tiles))

# her-left mirror comparison (port r2 rendered on her-left, mirrored back) at 0.55x, torso to ankle
crop = (560, 470, 1060, 2330)
ims = [('herright r2 bare', Image.open(f'{H}/bare_v16defs.png').convert('RGB')),
       ('her-left port r2 bare, MIRRORED', Image.open(f'{H}/port_to_herleft/r2/out/bare_defs_composite.png').convert('RGB').transpose(Image.FLIP_LEFT_RIGHT)),
       ('her-left current deliverable, MIRRORED', Image.open(f'{T}/fix16/defs/herleft/bare_v16defs.png').convert('RGB').transpose(Image.FLIP_LEFT_RIGHT))]
sc = 0.55; w = int((crop[2] - crop[0]) * sc); h = int((crop[3] - crop[1]) * sc)
m = Image.new('RGB', (len(ims) * (w + 8), h + 18), (28, 28, 28)); d = ImageDraw.Draw(m)
for i, (lab_, im) in enumerate(ims):
    m.paste(im.crop(crop).resize((w, h), Image.LANCZOS), (i * (w + 8), 18)); d.text((i * (w + 8) + 3, 3), lab_, fill=(255, 230, 0))
m.save(f'{H}/port_to_herleft/r2/hr_vs_hlport_mirror_0p55.png')
print('mirror sheet ok')
