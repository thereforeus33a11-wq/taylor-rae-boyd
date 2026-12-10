"""sheet_herleft.png (fix round 2): v14 vs v16defs, bare and clothed, 2x nearest neighbour, for every changed region
(dark defs layer + light layer); plus 4x detail rows for the round-2 review items. The script asserts that every
changed pixel of both change masks lies inside one of the 2x boxes."""
import numpy as np
from PIL import Image, ImageDraw
T = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
H = T + '/fix16/defs/herleft'
imgs = {}
for k in ('bare', 'clothed'):
    imgs[f'v14 {k}'] = Image.open(f'{T}/fix14/herleft/{k}_v14.png').convert('RGB')
    imgs[f'v16defs {k}'] = Image.open(f'{H}/{k}_v16defs.png').convert('RGB')
boxes = [
    ((664, 688, 778, 852), 2, 'costal margin: ONE arc (681,700)->(762,840) + soft underside tone (D7, D9)'),
    ((706, 978, 806, 1216), 2, 'hip side form tone; clothed: shade now meets the shorts outline (D6, D12)'),
    ((648, 1016, 702, 1152), 2, 'mons contour: cream tuft wisps crossing the outline, bare only (D2, light layer)'),
    ((858, 1016, 1022, 1322), 2, 'buttock form, under-curve shade, gluteal crease + fold shadow, rim band (D1, D10)'),
    ((812, 1312, 976, 1620), 2, 'thigh: IT groove + back tone, vastus arc, back-of-thigh tone'),
    ((788, 1610, 944, 1760), 2, 'knee: crease (smooth bend), tick (lighter), patellar back + NEW front accent (D3, D8)'),
    ((870, 1794, 970, 2000), 2, 'calf groove + back tone, gastrocnemius edge'),
    ((910, 2182, 954, 2298), 2, 'Achilles hollow tone'),
]
details = [
    ((918, 1272, 984, 1312), 6, 'DETAIL 6x: rim band continuing from the notch above the crease; notch rim AA untouched'),
    ((652, 1022, 700, 1146), 4, 'DETAIL 4x: tuft wisps (bare); clothed unchanged here'),
    ((790, 1640, 936, 1756), 4, 'DETAIL 4x: knee crease bend, tendon tick, patellar accents'),
    ((742, 1098, 790, 1140), 6, 'DETAIL 6x: clothed shorts leg opening: no unshaded strip'),
]
m = np.zeros((2496, 1664), bool)
for k in ('bare', 'clothed'):
    m |= np.array(Image.open(f'{H}/{k}_defs_mask.png').convert('L')) > 0
cov = np.zeros_like(m)
for (x0, y0, x1, y1), _, _ in boxes:
    cov[y0:y1, x0:x1] = True
left = int((m & ~cov).sum())
print('changed px', int(m.sum()), 'outside boxes', left)
assert left == 0, 'a changed region is missing from the sheet'
order = ['v14 bare', 'v16defs bare', 'v14 clothed', 'v16defs clothed']


def row(b, S, name, i):
    x0, y0, x1, y1 = b
    tiles = []
    for nme in order:
        t = imgs[nme].crop(b).resize(((x1 - x0) * S, (y1 - y0) * S), Image.NEAREST)
        c = Image.new('RGB', (t.width, t.height + 16), (30, 30, 30))
        c.paste(t, (0, 16))
        ImageDraw.Draw(c).text((3, 2), nme, fill=(255, 230, 120))
        tiles.append(c)
    w = sum(t.width for t in tiles) + 6 * 3
    h = max(t.height for t in tiles) + 18
    r = Image.new('RGB', (max(w, 560), h), (30, 30, 30))
    ImageDraw.Draw(r).text((3, 2), f'#{i} x{x0}-{x1} y{y0}-{y1} {S}x: {name}', fill=(255, 255, 255))
    x = 0
    for t in tiles:
        r.paste(t, (x, 18)); x += t.width + 6
    return r


rows = [row(b, S, n, i + 1) for i, (b, S, n) in enumerate(boxes + details)]
# shelf packing (rows left to right, wrap at MAXW), tallest first
MAXW = 3000
shelves, cur, cw = [], [], 0
for r in sorted(rows, key=lambda r: -r.height):
    if cur and cw + r.width > MAXW:
        shelves.append(cur); cur, cw = [], 0
    cur.append(r); cw += r.width + 12
if cur:
    shelves.append(cur)
SW = max(sum(r.width + 12 for r in sh) for sh in shelves)
SH = sum(max(r.height for r in sh) + 8 for sh in shelves) + 30
sheet = Image.new('RGB', (SW, SH), (20, 20, 20))
ImageDraw.Draw(sheet).text((4, 6), 'herleft v14 vs v16defs, FIX ROUND 2 (fix16/defs, DECISIONS O). Every changed region at '
                           '2x nearest neighbour (+ 4-6x details). v16defs = v14 + defs layer + light layer.',
                           fill=(255, 255, 255))
y = 26
for sh in shelves:
    x = 0
    for r in sh:
        sheet.paste(r, (x, y)); x += r.width + 12
    y += max(r.height for r in sh) + 8
sheet.save(H + '/sheet_herleft.png')
print('sheet', sheet.size)
