"""zoom.py src out x0 y0 x1 y1 scale [poly.json key ...]
Nearest-neighbour zoom with a fine grid: thin lines every 2 px, labelled lines every 10 px.
Optional: draw polygons from a json file (dict of name -> [[x,y],...])."""
import sys, json
from PIL import Image, ImageDraw
src, out = sys.argv[1], sys.argv[2]
x0, y0, x1, y1, sc = map(int, sys.argv[3:8])
im = Image.open(src).convert('RGB').crop((x0, y0, x1, y1)).resize(((x1 - x0) * sc, (y1 - y0) * sc), Image.NEAREST)
P = Image.new('RGB', (im.width + 34, im.height + 14), 'white'); P.paste(im, (34, 14)); d = ImageDraw.Draw(P)
for x in range(x0, x1):
    X = 34 + (x - x0) * sc
    if x % 10 == 0:
        d.line([(X, 14), (X, P.height)], fill=(255, 0, 255) if x % 50 == 0 else (0, 140, 255)); d.text((X + 1, 1), str(x), fill='black')
    elif x % 2 == 0 and sc >= 8:
        d.line([(X, 14), (X, P.height)], fill=(150, 200, 255))
for y in range(y0, y1):
    Y = 14 + (y - y0) * sc
    if y % 10 == 0:
        d.line([(34, Y), (P.width, Y)], fill=(255, 0, 255) if y % 50 == 0 else (0, 140, 255)); d.text((1, Y - 5), str(y), fill='black')
    elif y % 2 == 0 and sc >= 8:
        d.line([(34, Y), (P.width, Y)], fill=(150, 200, 255))
if len(sys.argv) > 8:
    polys = json.load(open(sys.argv[8]))
    keys = sys.argv[9:] or list(polys)
    cols = [(255, 0, 0), (0, 200, 0), (255, 140, 0), (160, 0, 255), (0, 200, 200), (255, 255, 0)]
    for i, k in enumerate(keys):
        pts = [(34 + (x - x0 + 0.5) * sc, 14 + (y - y0 + 0.5) * sc) for x, y in polys[k]]
        d.line(pts + [pts[0]], fill=cols[i % len(cols)], width=2)
P.save(out)
