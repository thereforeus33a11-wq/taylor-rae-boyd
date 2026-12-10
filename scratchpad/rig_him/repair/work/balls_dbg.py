import sys, numpy as np, cv2
from PIL import Image
src = open('tools/build_rig_him.py').read()
cut = src.index('# 1. canonical irises')
ns = {'__name__': 'dbg'}
sys.argv = ['x', '.', 'repair/work/_dummy']
exec(compile(src[:cut], 'build_head', 'exec'), ns)
OX, OY, CW = 525, 40, 640
def balls(a1):
    R, G, B = a1[..., 0], a1[..., 1], a1[..., 2]
    Y = 0.3 * R + 0.59 * G + 0.11 * B
    m = (Y < 60) & (np.abs(R - B) < 30)
    z = np.zeros(m.shape, bool); z[290 - OY:352 - OY, 900 - OX:942 - OX] = True
    m &= z & ~ns['HAIR1']
    n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=8)
    return [(int(s[0] + OX), int(s[1] + OY), int(s[2]), int(s[3]), int(s[4])) for s in st[1:]]
for t in ['x_sad', 'c_sad', 'neutral', 'e_closed', 'e_wide', 'x_surprised', 'c_surprised', 'x_angry', 'c_angry', 'x_worried', 'c_worried', 'c_grin', 'x_laugh']:
    print(t, balls(ns['down'](ns['load2'](t))))
