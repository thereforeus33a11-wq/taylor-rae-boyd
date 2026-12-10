"""Run method F on the five trial crops (as the full build does: same windows code), write 2x and 1x (k=1 and k=0.7)."""
import sys, json, time, numpy as np, cv2
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean/master_work/code')
import run_F as F
from c_outline import full_masks
CL = F.CL; D = F.MW + '/trial_F'
boxes = json.load(open(CL + '/crops/crops.json'))['boxes_x0y0x1y1']
fin = cv2.imread(F.FIN.format('E2_MB'))[:, :, ::-1].astype(np.float32)
bg, core = full_masks(fin)
keys = sys.argv[1:] or ['c1_face', 'c2_ears_choker', 'c3_hand_cuff', 'c4_belt_navel_hem', 'c5_boot_jeanshem']
for k in keys:
    t = time.time(); x0, y0, x1, y1 = boxes[k]
    o2 = F.build_full(fin, bg, core, region=(x0, y0, x1, y1))
    cv2.imwrite(f'{D}/{k}_2x.png', o2[:, :, ::-1])
    for kk, tag in [(1.0, 'k10'), (F.P['k1x'], '')]:
        o1 = F.one_x(o2.astype(np.float32), fin[y0:y1, x0:x1], kk)
        cv2.imwrite(f'{D}/{k}{"_" + tag if tag else ""}_1x.png', np.round(np.clip(o1, 0, 255)).astype(np.uint8)[:, :, ::-1])
    print(k, round(time.time() - t, 1), 's', flush=True)
