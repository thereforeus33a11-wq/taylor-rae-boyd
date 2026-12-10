import numpy as np
from PIL import Image
im = np.asarray(Image.open('v4/R6a.png').convert('RGB')).astype(np.float32)
lum = lambda p: p[..., 0]*0.3 + p[..., 1]*0.59 + p[..., 2]*0.11
L = lum(im)
out = im.copy()
# 1. stray dot
y, x = 313, 992
nb = im[y-3:y+4, x-3:x+4].reshape(-1, 3); nl = lum(nb)
out[y-1:y+2, x-1:x+2] = np.median(nb[nl > 120], axis=0)
# 2. short tick 943-950 / 302-317: interpolate dark pixels across the row
for y in range(302, 318):
    a, b = im[y, 940], im[y, 954]
    for x in range(941, 954):
        if L[y, x] < 150:
            t = (x - 940) / 14; out[y, x] = a*(1-t) + b*t
# 3. grey sliver + fleck between brim outline and bang tops
sat = im.max(-1) - im.min(-1)
for x in range(1003, 1040):
    col = [y for y in range(318, 340) if sat[y, x] > 35 and L[y, x] > 120]
    c = im[col[0], x] if col else np.array([205, 172, 148], np.float32)
    for y in range(306, 323):
        grey = sat[y, x] < 30 and L[y, x] > 150
        if grey: out[y, x] = c
        if 1006 <= x <= 1019 and 309 <= y <= 315 and L[y, x] > 110: out[y, x] = (35, 22, 28)
# 4. close outline gap on the far bang strand
for x in range(1040, 1044):
    for y in range(301, 308):
        if sat[y, x] < 30 and L[y, x] > 120: out[y, x] = (35, 22, 28)
out[311, 1039:1042] = im[318, 1036]
# 5. spike at the visor's upper front corner: erase the outer line below the merge point
bg = np.median(im[205:225, 1020:1040].reshape(-1, 3), axis=0)
for y in range(210, 226):
    xin = 1005 - (y - 211) * 0.48
    for x in range(int(np.ceil(xin + 2.6)), 1016):
        w = np.clip(x - (xin + 2.6), 0, 1)
        out[y, x] = out[y, x]*(1-w) + bg*w
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save('v4/R6b.png')
