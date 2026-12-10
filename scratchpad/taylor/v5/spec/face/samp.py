import sys, numpy as np
from PIL import Image
im = np.array(Image.open(sys.argv[1]).convert('RGB')).astype(int)
r = int(sys.argv[2])
for spec in sys.argv[3:]:
    name, xy = spec.split('=')
    x, y = map(int, xy.split(','))
    p = im[y-r:y+r+1, x-r:x+r+1].reshape(-1,3)
    m = np.median(p, axis=0).astype(int)
    print(f"{name:20s} ({x},{y}) #{m[0]:02X}{m[1]:02X}{m[2]:02X}  min-lum #{'%02X%02X%02X'%tuple(p[p.sum(1).argmin()])}")
