# measure.py: step 0 for any new image. (a) Which piece boxes still hold the canon's exact pixels (those pieces can be
# TRANSPLANTED from the finished front with transplant.py); (b) where the black balls really are (stud centres for a
# view config). Ball finding = rig_apply.blobs (dark, small, round blob, darkness-weighted centre).
# usage: python3 measure.py IMG [--ball ID X Y ...] [--brow XT YT XB YB] [--win SX SY]
#   --ball 3 945 446       expected centre of a black ball (repeat the flag per ball); defaults to the canon #3 and #4
#   --brow 920.7 312.6 920.7 326.2   expected brow pair (top, bottom); default the canon pair
#   --win 15 18            search half-window in px (raise it for big moves)
import os, sys, argparse, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from pd_common import *
import rig_apply as R

ap = argparse.ArgumentParser(); ap.add_argument('img')
ap.add_argument('--ball', nargs=3, action='append', type=float, metavar=('ID', 'X', 'Y'))
ap.add_argument('--brow', nargs=4, type=float); ap.add_argument('--win', nargs=2, type=float, default=[15, 18])
a = ap.parse_args()
img = load(a.img); can = load(CANON); alpha = np.full(img.shape[:2], 255.0)
same = {}
if img.shape == can.shape:
    for k, v in PIECES.items():
        x0, y0, x1, y1 = v['box']; d = np.abs(img[y0:y1, x0:x1] - can[y0:y1, x0:x1]).max(-1)
        same[k] = dict(identical=bool(d.max() == 0), px_diff=int((d > 0).sum()))
print('boxes identical to canon (transplant OK):', [k for k, v in same.items() if v['identical']] or 'none')
print('boxes changed (model route):', {k: v['px_diff'] for k, v in same.items() if not v['identical']} or 'none')
balls = a.ball or [[3, *PIECES[3]['balls'][0]], [4, *PIECES[4]['balls'][0]]]
out = {}
for pid, x, y in balls:
    f = R.find_ball(img, alpha, (0, 0), (x, y), sx=a.win[0], sy=a.win[1])
    out['%d@%d,%d' % (pid, x, y)] = None if f is None else dict(c=[round(f[0], 1), round(f[1], 1)], core_r=round(f[2], 2), moved=round(f[3], 1))
top, bot = (a.brow[:2], a.brow[2:]) if a.brow else (PIECES[2]['balls'][0], PIECES[2]['balls'][1])
f = R.find_brow_pair(img, alpha, (0, 0), tuple(top), tuple(bot))
out['brow_pair'] = None if f is None else [[round(v, 1) for v in p[:2]] for p in f[:2]]
print(json.dumps(out, indent=1))
