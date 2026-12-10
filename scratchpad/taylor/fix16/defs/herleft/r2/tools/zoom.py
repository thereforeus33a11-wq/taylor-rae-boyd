"""zoom.py OUT.png x0 y0 x1 y1 scale img1 [img2 ...]: side-by-side nearest-neighbour crops with labels."""
import sys
from PIL import Image, ImageDraw
out = sys.argv[1]; x0, y0, x1, y1, s = map(int, sys.argv[2:7]); paths = sys.argv[7:]
w, h = (x1 - x0) * s, (y1 - y0) * s
im = Image.new('RGB', (len(paths) * (w + 8), h + 16), (25, 25, 25))
d = ImageDraw.Draw(im)
for i, p in enumerate(paths):
    c = Image.open(p).convert('RGB').crop((x0, y0, x1, y1)).resize((w, h), Image.NEAREST)
    im.paste(c, (i * (w + 8), 16))
    d.text((i * (w + 8) + 3, 2), p.split('/')[-1] + f' {s}x', fill=(255, 230, 120))
im.save(out)
