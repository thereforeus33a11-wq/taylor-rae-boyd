import sys
from PIL import Image
import numpy as np
f, x0, y0, x1, y1, out = sys.argv[1], *map(int, sys.argv[2:6]), sys.argv[6]
scale = int(sys.argv[7]) if len(sys.argv) > 7 else 3
a = np.asarray(Image.open(f).convert('RGB')).astype(int)[y0:y1, x0:x1]
R, G, B = a[..., 0], a[..., 1], a[..., 2]
rg = R - G
skin = (R > 140) & (rg > 20) & (rg < 95) & (G - B > 5) & (G - B < 50) & (R - B > 50)
o = np.zeros(a.shape, np.uint8) + 90
o[skin & (rg <= 44)] = (255, 255, 255)      # clean pale
o[skin & (rg > 44) & (rg <= 52)] = (255, 240, 120)  # muddied pale (yellow)
o[skin & (rg > 52) & (rg <= 60)] = (255, 0, 255)    # intermediate (magenta)
o[skin & (rg > 60)] = (220, 110, 50)          # tan
im = Image.fromarray(o)
im = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
im.save(out)
