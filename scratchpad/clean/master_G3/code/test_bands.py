"""Checks that the banded G2 lock (g2_figure) equals one pass of the lock (g2_window) on the same window: c4 and c3
windows with trial G2's redraws, cut into ~90 px bands (so the cuts land between metal items)."""
import sys, json, numpy as np, cv2
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean/master_G3/code')
import items_G3, lock_master as LM, run_C
from c_outline import full_masks
from geom_G3 import Geom
CL = items_G3.CL
fin = cv2.imread(items_G3.SRC_DEFAULT)[:, :, ::-1].astype(np.float32)
bg, core = full_masks(fin)
items = LM.fig_items(Geom())
res = {}
for key in ['c4_belt_navel_hem', 'c3_hand_cuff']:
    x0, y0, x1, y1 = run_C.BOX[key]
    wb = (x0 - 24, y0 - 24, x1 + 24, y1 + 24)
    R = cv2.imread(f'{CL}/trial_G/work/out/G2/{key}_redraw2x.png')[:, :, ::-1].astype(np.float32)
    its = [it for it in items if items_G3.bbox(it)[0] < wb[2] and items_G3.bbox(it)[2] > wb[0] and items_G3.bbox(it)[1] < wb[3] and items_G3.bbox(it)[3] > wb[1]]
    one, _, _ = LM.g2_window(fin, bg, core, R, wb, its)
    banded, _, _, cuts = LM.g2_figure(fin, bg, core, R, wb, its, rows=90, log=lambda *a: None)
    # compare away from the window's own top/bottom pad (the banded windows there are shorter)
    m = 2 * 24
    d = np.abs(np.round(one).astype(int) - np.round(banded).astype(int))[m:-m, m:-m]
    res[key] = dict(cuts=cuts, max=int(d.max()), n_diff=int((d > 0).any(-1).sum()), px=int(d.shape[0] * d.shape[1]))
    print(key, res[key], flush=True)
json.dump(res, open('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean/master_G3/work/test_bands.json', 'w'), indent=1)
