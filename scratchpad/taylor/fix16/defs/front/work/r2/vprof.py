"""vprof.py IMG x0 x1 y0 y1 [step]: per row, darkness of the darkest pixel in x0..x1 against the row's
background (median of the 6 px beyond each side), its x, the core RGB, and the FWHM (px) of darkness."""
import sys
import numpy as np
from PIL import Image
p = sys.argv[1]
x0, x1, y0, y1 = map(int, sys.argv[2:6])
step = int(sys.argv[6]) if len(sys.argv) > 6 else 2
a = np.array(Image.open(p).convert('RGB')).astype(float)
L = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
for y in range(y0, y1 + 1, step):
    row = L[y]
    bg = np.median(np.r_[row[x0 - 7:x0 - 1], row[x1 + 2:x1 + 8]])
    seg = row[x0:x1 + 1]
    d = np.clip(bg - seg, 0, None)
    k = int(np.argmax(d))
    pk = d[k]
    if pk > 4:
        half = pk / 2
        # fwhm by linear interpolation
        i = k
        while i > 0 and d[i] > half: i -= 1
        lft = i + (d[i + 1] - half) / max(d[i + 1] - d[i], 1e-6) if d[i] <= half else i
        j = k
        while j < len(d) - 1 and d[j] > half: j += 1
        rgt = j - (d[j - 1] - half) / max(d[j - 1] - d[j], 1e-6) if d[j] <= half else j
        fw = rgt - lft - 1 + 1 if False else (rgt - lft)
    else:
        fw = 0
    print('y %d dark %5.1f x %d fwhm %.2f core %s bg %.0f' % (y, pk, x0 + k, fw, a[y, x0 + k].astype(int), bg))
