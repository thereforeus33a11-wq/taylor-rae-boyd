"""crop.py SRC OUT x0 y0 x1 y1 [scale] [grid]: nearest-neighbour zoomed crop with an optional coordinate grid."""
import sys
from PIL import Image, ImageDraw
src, out = sys.argv[1], sys.argv[2]
x0, y0, x1, y1 = map(int, sys.argv[3:7])
s = int(sys.argv[7]) if len(sys.argv) > 7 else 3
g = int(sys.argv[8]) if len(sys.argv) > 8 else 0
im = Image.open(src).convert('RGBA')
bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
im = Image.alpha_composite(bg, im).convert('RGB')
c = im.crop((x0, y0, x1, y1)).resize(((x1 - x0) * s, (y1 - y0) * s), Image.NEAREST)
if g:
    d = ImageDraw.Draw(c)
    for x in range((x0 // g + 1) * g, x1, g):
        d.line([((x - x0) * s, 0), ((x - x0) * s, 6)], fill=(0, 255, 255)); d.text(((x - x0) * s + 2, 0), str(x), fill=(0, 255, 255))
    for y in range((y0 // g + 1) * g, y1, g):
        d.line([(0, (y - y0) * s), (6, (y - y0) * s)], fill=(0, 255, 255)); d.text((2, (y - y0) * s + 2), str(y), fill=(0, 255, 255))
c.save(out)
