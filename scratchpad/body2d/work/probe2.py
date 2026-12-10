import json, os, sys
import numpy as np, cv2
from PIL import Image
sys.path.insert(0, '.')
exec(open('../work/probe.py').read().split('item, on, x0')[0])
item, on = sys.argv[1], sys.argv[2].split(',')
x0, y0, x1, y1 = map(int, sys.argv[3:7])
d, _ = compose([], [], box=(x0, y0, x1, y1)); o, _ = compose([item], on, box=(x0, y0, x1, y1))
foot = (merged[item] if item in merged else L.rgba(item))[y0:y1, x0:x1, 3] > 0
near3 = cv2.dilate(foot.astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
dd = np.abs(o - d).max(2); m = (dd > 1) & ~near3
ys, xs = np.nonzero(m)
print('count', m.sum(), 'bbox', xs.min() + x0, ys.min() + y0, xs.max() + x0, ys.max() + y0, 'max diff', dd[m].max(), 'mean', dd[m].mean())
print('hist', np.histogram(dd[m], bins=[1, 2, 4, 8, 16, 32, 64, 256])[0])
ua = sum((under[n][y0:y1, x0:x1, 3] > 0) for n in on) > 0
print('in underlayer alpha', (m & ua).sum())
for n in L.built():
    A = (merged[n] if n in merged else L.rgba(n))[y0:y1, x0:x1, 3]
    k = (m & (A > 0)).sum()
    if k: print(' covered by', n, k, 'z', L.z(n))
print('underlayer z', [L.z(n) for n in on], 'item z', L.z(item))
