"""wtop.py <key> y0 y1 x,x,... [bottom] : per column, the first denim row (top) or last denim row (bottom)
between y0 and y1, and the outer edge of the ink line on that side. Read-only."""
import sys
import numpy as np
from PIL import Image
from vcrop import path

k = sys.argv[1]
y0, y1 = int(sys.argv[2]), int(sys.argv[3])
xs = [int(v) for v in sys.argv[4].split(',')]
bottom = len(sys.argv) > 5 and sys.argv[5] == 'bottom'
a = np.asarray(Image.open(path(k)).convert('RGB')).astype(int)
R, G, B = a[..., 0], a[..., 1], a[..., 2]
L = a.mean(2)
den = ((B - R) > 18) & (L < 150) & (L > 45)
for x in xs:
    col = den[y0:y1, x]
    idx = np.where(col)[0]
    if not len(idx):
        print(x, None)
        continue
    # require a run of >= 4 denim rows to skip specks
    runs = []
    s = idx[0]
    p = idx[0]
    for i in idx[1:]:
        if i > p + 2:
            runs.append((s, p))
            s = i
        p = i
    runs.append((s, p))
    runs = [r for r in runs if r[1] - r[0] >= 3]
    if not runs:
        print(x, None)
        continue
    if not bottom:
        d = y0 + runs[0][0]
        e = d
        while e > y0 and L[e - 1, x] < 110:
            e -= 1
        print(x, 'denim', d, 'ink-edge', e)
    else:
        d = y0 + runs[-1][1]
        e = d
        while e < y1 and L[e + 1, x] < 110:
            e += 1
        print(x, 'denim', d, 'ink-edge', e)
