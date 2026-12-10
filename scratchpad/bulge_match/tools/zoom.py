"""zoom.py IN OUT x0 y0 x1 y1 scale [mirror] [step]: nearest-neighbour zoom crop with a pixel-coordinate ruler."""
import sys
from PIL import Image, ImageDraw
a = sys.argv
im = Image.open(a[1]).convert('RGB')
x0, y0, x1, y1, s = map(int, a[3:8])
mir = len(a) > 8 and a[8] == 'm'
step = int(a[9]) if len(a) > 9 else 10
if mir:
    im = im.transpose(Image.FLIP_LEFT_RIGHT)
c = im.crop((x0, y0, x1, y1)).resize(((x1 - x0) * s, (y1 - y0) * s), Image.NEAREST)
d = ImageDraw.Draw(c)
for y in range(y0 - y0 % step + step, y1, step):
    d.line([(0, (y - y0) * s), (6, (y - y0) * s)], fill=(0, 255, 0)); d.text((8, (y - y0) * s - 5), str(y), fill=(0, 255, 0))
for x in range(x0 - x0 % step + step, x1, step):
    d.line([((x - x0) * s, 0), ((x - x0) * s, 6)], fill=(0, 255, 255)); d.text(((x - x0) * s - 8, 8), str(x), fill=(0, 255, 255))
c.save(a[2])
