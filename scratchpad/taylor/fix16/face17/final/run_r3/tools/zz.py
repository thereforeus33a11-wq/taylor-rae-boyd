"""zz.py OUT x0 y0 x1 y1 scale step IMG[:label] ... : gridded side-by-side crops (image coords)."""
import sys
from PIL import Image, ImageDraw, ImageFont
T = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
ALIAS = {'v14c': T + '/fix14/front/clothed_v14.png', 'v14b': T + '/fix14/front/bare_v14.png',
         'r1c': T + '/fix15/front_face/clothed_v15face.png', 'r1b': T + '/fix15/front_face/bare_v15face.png',
         'r0c': T + '/fix16/face17/final/prev_r0/clothed_v17face.png', 'r0b': T + '/fix16/face17/final/prev_r0/bare_v17face.png',
         'nc': T + '/fix16/face17/final/run_r2/out/clothed_v17face.png', 'nb': T + '/fix16/face17/final/run_r2/out/bare_v17face.png',
         'p1c': T + '/fix16/face17/final/prev_r1/clothed_v17face.png', 'p1b': T + '/fix16/face17/final/prev_r1/bare_v17face.png',
         'pc': T + '/fix16/face17/final/run_r1/work/prev_clothed.png', 'pb': T + '/fix16/face17/final/run_r1/work/prev_bare.png'}
out = sys.argv[1]
x0, y0, x1, y1 = map(int, sys.argv[2:6])
sc = float(sys.argv[6]); st = int(sys.argv[7])
try:
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 11)
except Exception:
    f = ImageFont.load_default()
tiles = []
for a in sys.argv[8:]:
    p = ALIAS.get(a, a)
    im = Image.open(p).convert('RGB').crop((x0, y0, x1, y1))
    im = im.resize((int(im.width * sc), int(im.height * sc)), Image.NEAREST if sc >= 1.5 else Image.LANCZOS)
    if st > 0:
        d = ImageDraw.Draw(im)
        for x in range((x0 // st + 1) * st, x1, st):
            X = (x - x0) * sc
            d.line([(X, 0), (X, im.height)], fill=(0, 200, 255), width=1)
            d.text((X + 2, 2), str(x), fill=(0, 0, 255), font=f)
        for y in range((y0 // st + 1) * st, y1, st):
            Y = (y - y0) * sc
            d.line([(0, Y), (im.width, Y)], fill=(0, 200, 255), width=1)
            d.text((2, Y + 2), str(y), fill=(0, 0, 255), font=f)
    tiles.append((a, im))
W = sum(t.width for _, t in tiles) + 6 * (len(tiles) - 1)
H = tiles[0][1].height + 16
S = Image.new('RGB', (W, H), 'white')
d = ImageDraw.Draw(S)
x = 0
for n, t in tiles:
    S.paste(t, (x, 16)); d.text((x + 2, 2), n[-50:], fill=(0, 0, 0), font=f); x += t.width + 6
S.save(out)
print(out, S.size)
