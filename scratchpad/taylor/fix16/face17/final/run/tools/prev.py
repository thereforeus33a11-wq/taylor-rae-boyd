"""prev.py [kind...]: full-size preview = v14 with the head crop (work/top_<kind>.npy) pasted (no freckles)."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from a2 import RUN, OX, OY, CW, CH, V14, load_rgb, save_rgb
for k in (sys.argv[1:] or ['clothed', 'bare']):
    f = load_rgb(V14[k])
    f[OY:OY + CH, OX:OX + CW] = np.load(os.path.join(RUN, 'work', 'top_%s.npy' % k))
    save_rgb(os.path.join(RUN, 'work', 'prev_%s.png' % k), f)
