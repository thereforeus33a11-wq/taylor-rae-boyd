"""Mirror check: crop around axis, flip, overlay dark lines of the flip in magenta on the original (and the original's in cyan)."""
import sys
from PIL import Image
import numpy as np
src, out = sys.argv[1], sys.argv[2]
AX = 800
x0, y0, x1, y1, s = 680, 200, 921, 440, 4
a = np.array(Image.open(src).convert('RGB')).astype(int)
c = a[y0:y1, x0:x1]
# mirror about AX: column x -> 2*AX - x ; crop is symmetric (680..920 inclusive)
m = a[y0:y1, 2*AX - (x1-1): 2*AX - x0 + 1][:, ::-1]
dk = c.sum(2) < 200
dm = m.sum(2) < 200
o = (c * 0.55 + 255 * 0.45).astype(np.uint8)
o[dk] = (0, 0, 0)
o[dm & ~dk] = (230, 0, 200)
im = Image.fromarray(o).resize(((x1-x0)*s, (y1-y0)*s), Image.NEAREST)
from PIL import ImageDraw
d = ImageDraw.Draw(im)
X = (AX - x0) * s; d.line([(X, 0), (X, im.height)], fill=(0, 150, 255))
for yy in range(y0, y1, 20):
    Y = (yy - y0) * s; d.line([(0, Y), (12, Y)], fill=(0, 0, 255)); d.text((14, Y - 6), str(yy), fill=(0, 0, 255))
im.save(out); print(out, im.size)
