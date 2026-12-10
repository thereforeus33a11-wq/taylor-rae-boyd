"""Repair-step check (review 1 must-fix 1): is there a background band in the app screenshots?
python3 -I bandcheck_him.py <shots dir> [<shots dir> ...]
For every screenshot, look only at pixels that are background-like (low chroma, luma 160-230) and measure
(a) how far they are from the GL clear colour rgb(201,201,204) and (b) the biggest jump between neighbouring
background rows in a few columns at the screen edges (a hard band edge is a jump of ~20 levels)."""
import sys, os
import numpy as np
from PIL import Image
CLEAR = np.float32([201, 201, 204])
NAMES = ['live_bust_idle', 'live_face', 'live_full', 'exact_deform_a', 'exact_deform_b', 'exact_neutral']
for d in sys.argv[1:]:
    print(d)
    for n in NAMES:
        p = os.path.join(d, n + '.png')
        if not os.path.exists(p):
            continue
        a = np.asarray(Image.open(p).convert('RGB')).astype(np.float32)
        H, W = a.shape[:2]
        Y = a @ np.float32([0.3, 0.59, 0.11])
        bgl = (a.max(2) - a.min(2) < 10) & (Y > 160) & (Y < 230)
        dev = np.abs(a - CLEAR).max(2)[bgl]
        jumps = []
        for x in [4, 30, W // 2, W - 31, W - 5]:
            col = a[:, x]
            ok = bgl[:, x]
            dd = np.abs(np.diff(col, axis=0)).max(1)
            both = ok[1:] & ok[:-1]
            jumps.append(int(dd[both].max()) if both.any() else -1)
        print(f'  {n:16s} bg px {int(bgl.sum()):7d}  off clear >2: {100 * (dev > 2).mean():5.1f}%  max off {int(dev.max()):3d}'
              f'  median off {float(np.median(dev)):4.1f}  max row jump in edge columns {jumps}')
