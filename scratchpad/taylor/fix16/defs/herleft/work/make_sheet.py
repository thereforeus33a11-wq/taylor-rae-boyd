"""sheet_herleft.png: v14 vs v16defs (bare and clothed) at 2x nearest for every changed region (fix round 1).
Named boxes; the script checks that every changed pixel of both change masks lies inside a box."""
import numpy as np
from PIL import Image, ImageDraw
T = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
H = T + '/fix16/defs/herleft'
imgs = {}
for k in ('bare', 'clothed'):
    imgs[f'v14 {k}'] = Image.open(f'{T}/fix14/herleft/{k}_v14.png').convert('RGB')
    imgs[f'v16defs {k}'] = Image.open(f'{H}/{k}_v16defs.png').convert('RGB')
boxes = [
    ((758, 498, 822, 532), 'collarbone (bare; the shirt covers it in clothed)'),
    ((664, 678, 778, 852), 'costal margin: one arc in two segments + soft underside tone'),
    ((712, 982, 802, 1212), 'hip side form tone (both kinds where skin shows)'),
    ((858, 1018, 1032, 1318), 'buttock form tone, under-curve shade (off the hand), gluteal crease + fold shadow'),
    ((812, 1312, 958, 1618), 'thigh: IT groove + back tone, vastus arc, back-of-thigh tone'),
    ((808, 1612, 942, 1758), 'knee: popliteal crease (one line), tendon tick (short), patellar accent'),
    ((872, 1786, 968, 1998), 'calf groove + back tone, gastrocnemius edge'),
    ((912, 2182, 952, 2298), 'Achilles hollow tone'),
]
m = np.zeros((2496, 1664), bool)
for k in ('bare', 'clothed'):
    m |= np.array(Image.open(f'{H}/{k}_defs_mask.png').convert('L')) > 0
cov = np.zeros_like(m)
for (x0, y0, x1, y1), _ in boxes:
    cov[y0:y1, x0:x1] = True
left = int((m & ~cov).sum())
print('changed px', int(m.sum()), 'outside boxes', left)
assert left == 0, 'a changed region is missing from the sheet'
S = 2
order = ['v14 bare', 'v16defs bare', 'v14 clothed', 'v16defs clothed']
rows = []
for i, (b, name) in enumerate(boxes):
    x0, y0, x1, y1 = b
    tiles = []
    for nme in order:
        t = imgs[nme].crop(b).resize(((x1 - x0) * S, (y1 - y0) * S), Image.NEAREST)
        canvas = Image.new('RGB', (t.width, t.height + 16), (30, 30, 30))
        canvas.paste(t, (0, 16))
        ImageDraw.Draw(canvas).text((3, 2), nme, fill=(255, 230, 120))
        tiles.append(canvas)
    w = sum(t.width for t in tiles) + 6 * 3
    h = max(t.height for t in tiles) + 18
    row = Image.new('RGB', (max(w, 520), h), (30, 30, 30))
    ImageDraw.Draw(row).text((3, 2), f'#{i + 1} x{x0}-{x1} y{y0}-{y1}: {name}', fill=(255, 255, 255))
    x = 0
    for t in tiles:
        row.paste(t, (x, 18)); x += t.width + 6
    rows.append(row)
W = max(r.width for r in rows)
col_rows = [[], []]
hs = [0, 0]
for r in sorted(rows, key=lambda r: -r.height):
    c = 0 if hs[0] <= hs[1] else 1
    col_rows[c].append(r); hs[c] += r.height + 8
sheet = Image.new('RGB', (W * 2 + 12, max(hs) + 30), (20, 20, 20))
ImageDraw.Draw(sheet).text((4, 6), 'herleft v14 vs v16defs, fix round 1 (fix16/defs, DECISIONS O). Every changed region, '
                           '2x nearest neighbour. Lines: v14 herleft warm interior ink (87,41,28).', fill=(255, 255, 255))
for c in range(2):
    y = 26
    for r in col_rows[c]:
        sheet.paste(r, (c * (W + 12), y)); y += r.height + 8
sheet.save(H + '/sheet_herleft.png')
print('sheet', sheet.size)
