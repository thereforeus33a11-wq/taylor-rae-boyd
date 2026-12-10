"""Trial G3, local prep: pod inputs for the face/head REGION only (window_G3.REGION), made exactly as trial G's
prep_G.py makes them (same Lanczos 2x input, same line-art filter of the original's own pixels, same 1x reference).
  in2x_head.png, line4x_head.png, ref_head.png  ->  trial_G3/work/in/"""
import sys, os, json, numpy as np, cv2
S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
sys.path.insert(0, S + '/clean/trial_G/code'); sys.path.insert(0, S + '/clean/trial_G3/code')
from prep_G import lineart
from window_G3 import REGION, CORE, OUTER
G3 = S + '/clean/trial_G3'
if __name__ == '__main__':
    fin = cv2.imread(S + '/new_body/detail/mouth/final_E2_MB.png')[:, :, ::-1]
    x0, y0, x1, y1 = REGION
    win = fin[y0:y1, x0:x1]; h, w = win.shape[:2]
    O2 = cv2.resize(win, (2 * w, 2 * h), interpolation=cv2.INTER_LANCZOS4)
    W4 = cv2.resize(O2, (4 * w, 4 * h), interpolation=cv2.INTER_LANCZOS4)
    os.makedirs(G3 + '/work/in', exist_ok=True)
    cv2.imwrite(f'{G3}/work/in/in2x_head.png', O2[:, :, ::-1])
    cv2.imwrite(f'{G3}/work/in/line4x_head.png', lineart(W4))
    cv2.imwrite(f'{G3}/work/in/ref_head.png', win[:, :, ::-1])
    info = dict(core_1x=CORE, outer_1x=OUTER, region_1x=REGION, in2x=[2 * w, 2 * h], work4x=[4 * w, 4 * h])
    json.dump(info, open(G3 + '/work/in/window.json', 'w'), indent=1); print(info)
