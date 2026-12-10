"""pair.py OUT x0 y0 x1 y1 scale IMG[:m] [IMG[:m] ...]  side-by-side crops (':m' = mirror first)."""
import sys
from PIL import Image
a = sys.argv
x0, y0, x1, y1 = map(int, a[2:6]); s = float(a[6])
ims = []
for p in a[7:]:
    m = p.endswith(':m')
    im = Image.open(p[:-2] if m else p).convert('RGB')
    if m:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    c = im.crop((x0, y0, x1, y1))
    ims.append(c.resize((int(c.width * s), int(c.height * s)), Image.LANCZOS if s < 1 else Image.NEAREST))
Wt = sum(i.width for i in ims) + 8 * (len(ims) - 1)
out = Image.new('RGB', (Wt, ims[0].height), (255, 255, 255))
x = 0
for i in ims:
    out.paste(i, (x, 0)); x += i.width + 8
out.save(a[1], quality=92)
