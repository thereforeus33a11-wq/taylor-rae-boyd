import sys, types, numpy as np, cv2
from PIL import Image
# load build_rig_him functions without running the whole build: exec up to section 1
src = open('tools/build_rig_him.py').read()
cut = src.index('# 1. canonical irises')
ns = {'__name__': 'dbg'}
sys.argv = ['x', '.', 'repair/work/_dummy']
exec(compile(src[:cut], 'build_head', 'exec'), ns)
OX, OY = 525, 40
for t in ['c_grin', 'x_grin', 'c_angry', 'x_angry', 'c_sad', 'x_sad', 'c_surprised', 'neutral', 'e_closed']:
    b = ns['brows1'](ns['down'](ns['load2'](t)))
    n, lab, st, _ = cv2.connectedComponentsWithStats(b.astype(np.uint8), connectivity=8)
    print(t, [(int(s[0] + OX), int(s[1] + OY), int(s[2]), int(s[3]), int(s[4])) for s in st[1:]])
