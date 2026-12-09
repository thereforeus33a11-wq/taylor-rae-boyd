# transplant.py: exact copy of finished pieces onto any image that still holds the SAME pixels as the image those
# pieces were made on, inside each piece box. Default: made on the canon, copied from final_proto/front_detailed.png
# (turnaround/final/clothed_front.png, a re-made canon whose head and navel were not touched, the v2 front's navel).
# With --base/--front you can chain it: e.g. another front whose head is pixel-identical to the clothed v2 front gets
# the finished v2 head pieces with --base clothed_front_v2.png --front <finished v2 front>.
# Per piece: the box must be pixel-identical to BASE, else that piece is SKIPPED (use the model route for it).
# Copies only the pixels FRONT changed vs BASE. Writes OUT + OUT_report.json.
# usage: python3 transplant.py --in IMG --out OUT.png [--front FRONT.png] [--base BASE.png] [--pieces 1 2 ... 10]
#        [--box ID x0 y0 x1 y1 ...]  (override a piece box, for a view whose pieces sit elsewhere than on the canon)
import os, sys, argparse, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from pd_common import *

ap = argparse.ArgumentParser(); ap.add_argument('--in', dest='inp', required=True); ap.add_argument('--out', required=True)
ap.add_argument('--front', default=PD + '/final_proto/front_detailed.png'); ap.add_argument('--base', default=CANON)
ap.add_argument('--pieces', nargs='*', type=int); ap.add_argument('--box', nargs=5, type=int, action='append', default=[])
a = ap.parse_args()
out = safe_out(a.out)
img = load(a.inp); base = load(a.base); fr = load(a.front)
boxes = {k: v['box'] for k, v in PIECES.items()}; boxes.update({b[0]: tuple(b[1:]) for b in a.box})
if img.shape != base.shape or fr.shape != base.shape:
    sys.exit('sizes differ (%s, base %s, front %s): not aligned, use the model route' % (img.shape, base.shape, fr.shape))
diff = np.abs(fr - base).max(-1) > 0
res = img.copy(); rep = dict(input=a.inp, base=a.base, front=a.front, done={}, skipped={})
for k in (a.pieces or sorted(boxes)):
    x0, y0, x1, y1 = boxes[k]
    d = np.abs(img[y0:y1, x0:x1] - base[y0:y1, x0:x1]).max(-1)
    if d.max() > 0: rep['skipped'][k] = '%d px differ from the base in the box' % (d > 0).sum(); continue
    m = diff[y0:y1, x0:x1]
    if not m.any(): rep['skipped'][k] = 'front has no change in this box'; continue
    res[y0:y1, x0:x1][m] = fr[y0:y1, x0:x1][m]; rep['done'][k] = int(m.sum())
save(res, out)
json.dump(rep, open(safe_out(os.path.splitext(out)[0] + '_report.json'), 'w'), indent=1)
print(json.dumps(rep, indent=1))
