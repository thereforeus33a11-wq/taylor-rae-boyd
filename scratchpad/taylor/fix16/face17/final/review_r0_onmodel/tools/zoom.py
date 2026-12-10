"""zoom.py src x0 y0 x1 y1 scale out [nearest] - crop with pixel-coordinate ticks."""
import sys
from PIL import Image, ImageDraw
src, x0, y0, x1, y1, s, out = sys.argv[1], *map(int, sys.argv[2:7]), sys.argv[7]
near = len(sys.argv) > 8
im = Image.open(src).convert('RGB').crop((x0, y0, x1, y1))
im = im.resize((im.width * s, im.height * s), Image.NEAREST if near else Image.LANCZOS)
d = ImageDraw.Draw(im)
step = 10 if s < 8 else 5
for y in range(0, im.height, step * s):
    d.line([(0, y), (6, y)], fill=(255, 0, 0)); d.text((8, y - 5), str(y0 + y // s), fill=(255, 0, 0))
for x in range(0, im.width, step * s):
    d.line([(x, 0), (x, 6)], fill=(255, 0, 0)); d.text((x - 8, 8), str(x0 + x // s), fill=(255, 0, 0))
im.save(out)
