"""python3 iter_view.py <view> [x0,y0,x1,y1 ...]  -> apply on the cleaned images, print compact stats,
save r_<view>_{clothed,bare}.npy and 2x crops (clothed | bare) of each box as it_<view>_<i>.png"""
import sys
import time
import numpy as np
import cv2
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles')
import freckles14 as F
W = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles/work/'
sys.path.insert(0, W)
from compact import compact

v = sys.argv[1]
view = F.load_view(v)
cc = np.load(W + 'clean_%s_clothed.npy' % v)
cb = np.load(W + 'clean_%s_bare.npy' % v)
t = time.time()
res = F.apply_view(view, cc, cb, erase=False)
print('apply s %.1f' % (time.time() - t))
print(compact(res['stats']))
np.save(W + 'r_%s_clothed.npy' % v, res['clothed'])
np.save(W + 'r_%s_bare.npy' % v, res['bare'])
k = 2
for i, b in enumerate(sys.argv[2:]):
    x0, y0, x1, y1 = [int(t) for t in b.split(',')]
    row = np.concatenate([res['clothed'][y0:y1, x0:x1], np.full((y1 - y0, 4, 3), 255, np.uint8),
                          res['bare'][y0:y1, x0:x1]], 1)
    F.save_rgb(cv2.resize(row, None, fx=k, fy=k, interpolation=cv2.INTER_NEAREST), W + 'it_%s_%d.png' % (v, i))
