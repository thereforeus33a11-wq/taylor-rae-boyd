import sys
import numpy as np
from PIL import Image
f, x0, y0, x1, y1, out = sys.argv[1], *map(int, sys.argv[2:6]), sys.argv[6]
sc = int(sys.argv[7]) if len(sys.argv) > 7 else 3
lo = float(sys.argv[8]) if len(sys.argv) > 8 else 40
hi = float(sys.argv[9]) if len(sys.argv) > 9 else 64
a = np.asarray(Image.open(f).convert('RGB')).astype(float)[y0:y1, x0:x1]
rg = a[..., 0] - a[..., 1]
v = np.clip((rg - lo) / (hi - lo), 0, 1)
# colour: low RG (pale) -> white; high RG (tan) -> dark; outside-skin -> blue
skin = (a[..., 0] > 140) & (rg > 20) & (rg < 95) & (a[..., 0] - a[..., 2] > 50)
o = np.zeros(a.shape)
o[..., 0] = o[..., 1] = o[..., 2] = 255 * (1 - v)
o[~skin] = (40, 60, 140)
im = Image.fromarray(o.astype(np.uint8))
im.resize((im.width * sc, im.height * sc), Image.NEAREST).save(out)
