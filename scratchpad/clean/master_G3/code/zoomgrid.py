"""zoomgrid.py <src> <out> x0 y0 x1 y1 scale [step]: nearest-neighbour zoom of a 1x box with a labelled grid (1x coords)."""
import sys, cv2, numpy as np
src, out = sys.argv[1], sys.argv[2]
x0, y0, x1, y1, s = map(int, sys.argv[3:8]); step = int(sys.argv[8]) if len(sys.argv) > 8 else 10
im = cv2.imread(src)
sc = s // 2 if '_2x' in src else s
if '_2x' in src:
    c = im[2*y0:2*y1, 2*x0:2*x1]
else:
    c = im[y0:y1, x0:x1]
z = cv2.resize(c, None, fx=sc, fy=sc, interpolation=cv2.INTER_NEAREST)
for x in range(x0 - x0 % step + step, x1, step):
    X = (x - x0) * s; cv2.line(z, (X, 0), (X, z.shape[0]), (0, 200, 0) if x % 50 else (0, 255, 255), 1)
    cv2.putText(z, str(x), (X + 2, 12), 0, 0.38, (0, 255, 0), 1)
for y in range(y0 - y0 % step + step, y1, step):
    Y = (y - y0) * s; cv2.line(z, (0, Y), (z.shape[1], Y), (0, 200, 0) if y % 50 else (0, 255, 255), 1)
    cv2.putText(z, str(y), (2, Y - 2), 0, 0.38, (0, 255, 0), 1)
cv2.imwrite(out, z)
