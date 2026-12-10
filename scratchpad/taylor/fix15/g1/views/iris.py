"""iris.py <key> x0 y0 x1 y1 : cyan iris components (centroid, bbox, area) inside the box. Read-only."""
import sys
import numpy as np
import cv2
from PIL import Image
from vcrop import path

k = sys.argv[1]
x0, y0, x1, y1 = map(int, sys.argv[2:6])
a = np.asarray(Image.open(path(k)).convert('RGB')).astype(int)[y0:y1, x0:x1]
R, G, B = a[..., 0], a[..., 1], a[..., 2]
m = ((G - R) > 60) & ((B - R) > 50)
# include the white star and dark ring inside the iris: fill holes
m8 = m.astype(np.uint8) * 255
cnts, _ = cv2.findContours(m8, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
for c in sorted(cnts, key=cv2.contourArea, reverse=True)[:4]:
    if cv2.contourArea(c) < 30:
        continue
    fill = np.zeros_like(m8)
    cv2.drawContours(fill, [c], -1, 255, -1)
    ys, xs = np.nonzero(fill)
    print(f'centroid x {xs.mean() + x0:.1f} y {ys.mean() + y0:.1f}  bbox x {xs.min() + x0}-{xs.max() + x0} '
          f'y {ys.min() + y0}-{ys.max() + y0}  bbox-mid y {(ys.min() + ys.max()) / 2 + y0:.1f}  area {len(xs)}')
