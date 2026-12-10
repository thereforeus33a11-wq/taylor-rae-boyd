# zoom.py: side-by-side nearest-neighbour zoom of the same canon box in several images (for eyeballing).
# usage: python3 zoom.py OUT.png x0 y0 x1 y1 zoom IMG1 [IMG2 ...]
import sys
from PIL import Image, ImageDraw
out = sys.argv[1]; x0, y0, x1, y1, z = map(int, sys.argv[2:7]); ims = sys.argv[7:]
w, h = (x1 - x0) * z, (y1 - y0) * z
S = Image.new('RGB', (len(ims) * (w + 6), h + 14), (25, 25, 28)); d = ImageDraw.Draw(S)
for i, p in enumerate(ims):
    c = Image.open(p).convert('RGB').crop((x0, y0, x1, y1)).resize((w, h), Image.NEAREST)
    S.paste(c, (i * (w + 6), 14)); d.text((i * (w + 6) + 2, 1), p.split('/')[-2] + '/' + p.split('/')[-1][:18], fill=(230, 200, 90))
S.save(out)
