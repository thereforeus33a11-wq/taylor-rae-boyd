"""before/after crops: python3 crops.py <view> <bare|clothed> <name> x0,y0,x1,y1 [scale] [src_npy]"""
import sys
import numpy as np
import cv2
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles')
import freckles14 as F
T = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix13/'
W = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/freckles/work/'
v, kind, nm = sys.argv[1], sys.argv[2], sys.argv[3]
x0, y0, x1, y1 = [int(t) for t in sys.argv[4].split(',')]
k = int(sys.argv[5]) if len(sys.argv) > 5 else 3
src = sys.argv[6] if len(sys.argv) > 6 else W + 'clean_%s_%s.npy' % (v, kind)
a = F.load_rgb(T + v + '/' + kind + '_v13.png')
b = np.load(src)
im = np.concatenate([a[y0:y1, x0:x1], b[y0:y1, x0:x1]], 1)
F.save_rgb(cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_NEAREST), W + nm + '.png')
