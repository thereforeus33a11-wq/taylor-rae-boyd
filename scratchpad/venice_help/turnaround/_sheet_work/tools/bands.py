import sys
from PIL import Image, ImageDraw, ImageFont
VH = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help'
F = VH + '/turnaround/final/clothed_'
out = sys.argv[1]; y0, y1 = int(sys.argv[2]), int(sys.argv[3])
lines = [int(v) for v in sys.argv[4].split(',')] if len(sys.argv) > 4 else []
xr = {'front': (200, 1480), 'hisleft': (540, 1130), 'back': (200, 1460), 'hisright': (520, 1100)}
scale = float(sys.argv[5]) if len(sys.argv) > 5 else 0.5
tiles = []
for v in ['front', 'hisleft', 'back', 'hisright']:
    im = Image.open(F + v + '.png').convert('RGB')
    x0, x1 = xr[v]
    c = im.crop((x0, y0, x1, y1))
    d = ImageDraw.Draw(c)
    for y in lines:
        d.line((0, y - y0, c.width, y - y0), fill=(255, 0, 0), width=2)
    for y in range(y0 - y0 % 50, y1, 50):
        d.line((0, y - y0, 18, y - y0), fill=(0, 0, 255), width=2)
        d.text((22, y - y0 - 6), str(y), fill=(0, 0, 160))
    c = c.resize((round(c.width * scale), round(c.height * scale)), Image.LANCZOS)
    tiles.append(c)
W = sum(t.width for t in tiles) + 8 * 3
S = Image.new('RGB', (W, tiles[0].height), 'white')
x = 0
for t in tiles:
    S.paste(t, (x, 0)); x += t.width + 8
S.save(out)
