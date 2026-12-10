# find_changes.py: after the model call for a new view, find what the model changed (registered back to the view)
# and print each changed region with a suggested ROI (bbox + 3 px) and guard box (bbox + 6 px) for the view config.
# Regions that are not jewellery (hair, a strand, the lip) must be left OUT of the config: look at them with zoom.py.
# usage: python3 find_changes.py --cfg views/<view>.json --g GROUP --tag TAG [--thr 40] [--min 25]
#   the config needs at least: input, src, up, groups (pieces/studs/boxes may still be empty)
import os, sys, argparse, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy import ndimage as ndi
from pd_common import *
import model_layer as ML

ap = argparse.ArgumentParser(); ap.add_argument('--cfg', required=True); ap.add_argument('--g', required=True); ap.add_argument('--tag', required=True)
ap.add_argument('--thr', type=float, default=40); ap.add_argument('--min', type=int, default=25)
a = ap.parse_args()
cp = a.cfg if os.path.exists(a.cfg) else TOOLS + '/' + a.cfg; cfg = json.load(open(cp))
src = cfg.get('src', SRC_MODEL); src = src if src.startswith('/') else PD + '/' + src
x0, y0, x1, y1 = cfg['groups'][a.g]
m1 = ML.model_at(src, cfg, a.g, a.tag, 1)
I = load(ref_path(cfg['input'])); c = I[y0:y1, x0:x1]
D = np.abs(m1 - c).max(-1)
w = json.load(open('%s/warp_%s_%s.json' % (src, a.tag, a.g)))
print('warp (identity = good):', np.round(np.array(w), 4).tolist(), ' median |model - view| outside the jewellery: %.2f' % np.median(D))
J = ndi.binary_opening(D > a.thr, iterations=1); lab, n = ndi.label(ndi.binary_dilation(J, iterations=2))
for i in range(1, n + 1):
    ys, xs = np.nonzero(lab == i)
    if len(xs) < a.min: continue
    bx = (int(xs.min() + x0), int(ys.min() + y0), int(xs.max() + x0 + 1), int(ys.max() + y0 + 1))
    print('changed %4d px  bbox %s  roi ["box", %d, %d, %d, %d]  box [%d, %d, %d, %d]' % (
        len(xs), bx, bx[0] - 3, bx[1] - 3, bx[2] + 3, bx[3] + 3, bx[0] - 6, bx[1] - 6, bx[2] + 6, bx[3] + 6))
