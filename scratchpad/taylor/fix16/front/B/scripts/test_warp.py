import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from warp import warp4x, el_sharpen

f = np.load(os.path.join(WORK, 'field.npz'))
B = f['back']
x0, y0, x1, y1 = CROP
M = mask()[y0:y1, x0:x1]
for name, path in (('clothed', V14C), ('bare', V14B)):
    a = load(path)
    w, lo, hi = warp4x(a, B)
    amt = float(os.environ.get('AMT', '0.8'))
    s = el_sharpen(w, lo, hi, 0.8, amt)
    mag = np.hypot(B[..., 0], B[..., 1])
    wt = np.clip((mag - 0.02) / 0.2, 0, 1)[..., None] * M[..., None]
    out = a.copy()
    out[y0:y1, x0:x1] = a[y0:y1, x0:x1] * (1 - wt) + s * wt
    save(out, os.path.join(WORK, 'test_%s.png' % name))
    print(name, 'done')
