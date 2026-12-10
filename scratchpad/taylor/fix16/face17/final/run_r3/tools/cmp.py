"""cmp.py OUT x0 y0 x1 y1 scale grid SRC... : gridded crops, SRC = alias|path|og (7570699c matched to IOD 108)."""
import sys
from PIL import Image, ImageDraw, ImageFont
T = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
U = '/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7'
F = T + '/fix16/face17/final'
ALIAS = {'v14c': T + '/fix14/front/clothed_v14.png', 'v14b': T + '/fix14/front/bare_v14.png',
         'r1c': T + '/fix15/front_face/clothed_v15face.png', 'r1b': T + '/fix15/front_face/bare_v15face.png',
         'p2c': F + '/prev_r2/clothed_v17face.png', 'p2b': F + '/prev_r2/bare_v17face.png',
         'nc': F + '/run_r3/out/clothed_v17face.png', 'nb': F + '/run_r3/out/bare_v17face.png',
         'fc': F + '/clothed_v17face.png', 'fb': F + '/bare_v17face.png'}
OG_MID, OG_IOD = (794.4, 317.2), 140.4
MID, IOD = (799.5, 273.6), 108.0


def og(box):
    s = IOD / OG_IOD
    w, h = box[2] - box[0], box[3] - box[1]
    im = Image.open(U + '/7570699c-image.png').convert('RGB')
    a = 1 / s
    c = OG_MID[0] + (box[0] - MID[0]) / s
    f = OG_MID[1] + (box[1] - MID[1]) / s
    return im.transform((w, h), Image.AFFINE, (a, 0, c, 0, a, f), resample=Image.BICUBIC, fillcolor=(255, 255, 255))


out = sys.argv[1]
x0, y0, x1, y1 = map(int, sys.argv[2:6])
sc = float(sys.argv[6]); st = int(sys.argv[7])
try:
    fnt = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 11)
except Exception:
    fnt = ImageFont.load_default()
tiles = []
for a in sys.argv[8:]:
    if a == 'og':
        im = og((x0, y0, x1, y1))
    else:
        im = Image.open(ALIAS.get(a, a)).convert('RGB').crop((x0, y0, x1, y1))
    im = im.resize((int(im.width * sc), int(im.height * sc)), Image.NEAREST if sc >= 1.5 else Image.LANCZOS)
    if st > 0:
        d = ImageDraw.Draw(im)
        for x in range((x0 // st + 1) * st, x1, st):
            X = (x - x0) * sc
            d.line([(X, 0), (X, im.height)], fill=(0, 200, 255), width=1)
            d.text((X + 2, 2), str(x), fill=(0, 0, 255), font=fnt)
        for y in range((y0 // st + 1) * st, y1, st):
            Y = (y - y0) * sc
            d.line([(0, Y), (im.width, Y)], fill=(0, 200, 255), width=1)
            d.text((2, Y + 2), str(y), fill=(0, 0, 255), font=fnt)
    tiles.append((a, im))
W = sum(t.width for _, t in tiles) + 6 * (len(tiles) - 1)
H = tiles[0][1].height + 16
S = Image.new('RGB', (W, H), 'white')
d = ImageDraw.Draw(S)
x = 0
for n, t in tiles:
    S.paste(t, (x, 16)); d.text((x + 2, 2), n[-50:], fill=(0, 0, 0), font=fnt); x += t.width + 6
S.save(out)
print(out, S.size)
