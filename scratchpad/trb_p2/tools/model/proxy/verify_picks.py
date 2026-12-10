from common import *
import sys
picks = json.loads(open(sys.argv[1]).read())
out = sys.argv[2]; s = 3
tiles = []
for name, k, x, y, r in picks:
    box = (int(x - r), int(y - r), int(x + r), int(y + r))
    c = img(k).crop(box).resize((2 * r * s, 2 * r * s), Image.NEAREST)
    d = ImageDraw.Draw(c)
    X = (x - box[0]) * s; Y = (y - box[1]) * s
    d.line([(X - 8, Y), (X - 3, Y)], fill=(0, 255, 0)); d.line([(X + 3, Y), (X + 8, Y)], fill=(0, 255, 0))
    d.line([(X, Y - 8), (X, Y - 3)], fill=(0, 255, 0)); d.line([(X, Y + 3), (X, Y + 8)], fill=(0, 255, 0))
    tiles.append((f'{name} {k} ({x},{y})', c))
Hh = max(t.height for _, t in tiles) + 12
Ww = sum(t.width for _, t in tiles) + 4 * (len(tiles) + 1)
S2 = Image.new('RGB', (Ww, Hh), 'white'); d = ImageDraw.Draw(S2); xx = 4
for n, t in tiles:
    S2.paste(t, (xx, 12)); d.text((xx, 0), n[:28], fill=(0, 0, 0)); xx += t.width + 4
S2.save(out); print(S2.size)
