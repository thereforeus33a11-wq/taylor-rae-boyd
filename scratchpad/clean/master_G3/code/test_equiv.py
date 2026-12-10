"""Checks that lock_master reproduces the judged trial pixels: g2_window == trial G's G2 crops (given G2's crop
redraws), head_window == trial G3's G3b head lock (given G3b's head redraw)."""
import sys, json, numpy as np, cv2
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean/master_G3/code')
import items_G3, lock_master as LM, run_C
from c_outline import full_masks
from geom_G3 import Geom
CL = items_G3.CL
fin = cv2.imread(items_G3.SRC_DEFAULT)[:, :, ::-1].astype(np.float32)
bg, core = full_masks(fin)
res = {}
names = {it['name']: it for it in items_G3.all_items()}
for key in sys.argv[1:] or ['c3_hand_cuff', 'c4_belt_navel_hem', 'c2_ears_choker', 'c5_boot_jeanshem']:
    x0, y0, x1, y1 = run_C.BOX[key]
    wb = (max(x0 - 24, 0), max(y0 - 24, 0), min(x1 + 24, 1936), min(y1 + 24, 2903))
    R = cv2.imread(f'{CL}/trial_G/work/out/G2/{key}_redraw2x.png')[:, :, ::-1].astype(np.float32)
    its = [names[it['name']] for it in run_C.CFG[key]['items']]
    o, _, _ = LM.g2_window(fin, bg, core, R, wb, its)
    cx0, cy0 = (x0 - wb[0]) * 2, (y0 - wb[1]) * 2
    o = np.round(o[cy0:cy0 + (y1 - y0) * 2, cx0:cx0 + (x1 - x0) * 2]).astype(np.uint8)
    ref = cv2.imread(f'{CL}/trial_G/G2/{key}_2x.png')[:, :, ::-1]
    d = np.abs(o.astype(int) - ref); res[key] = dict(max=int(d.max()), n_diff=int((d > 0).any(-1).sum()))
    print(key, res[key], flush=True)
geo = Geom()
R = cv2.imread(f'{CL}/trial_G3/work/out/G3b/head_redraw2x.png')[:, :, ::-1].astype(np.float32)
o, _, inf = LM.head_window(fin, bg, core, R, geo.region(), LM.head_items(geo))
ref = cv2.imread(f'{CL}/trial_G3/stages/G3b/head_lock_2x.png')[:, :, ::-1]
d = np.abs(np.round(o).astype(int) - ref); res['head_G3b'] = dict(max=int(d.max()), n_diff=int((d > 0).any(-1).sum()), nose=inf['nose_fix'])
print('head', res['head_G3b'])
json.dump(res, open('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean/master_G3/work/test_equiv.json', 'w'), indent=1)
