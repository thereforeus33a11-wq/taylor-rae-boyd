#!/usr/bin/env python3
"""v3 polish: cand_A -> cand_A3. Deterministic, code only (no image-model calls)."""
import sys, os, json, warnings
warnings.filterwarnings('ignore')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from s_cel import cel_stage
from s_arms import dash_stage, crook_stage, neck_stage, crease_stage, arm_freckles, flush_lift
from s_face import face_stage
from s_belly import belly_stage, restore_tattoos, restore_metal, tick_fix
log = {}
O = cel_stage(A)                 # T5's cel planes back on the arms, A's warm colours, more plane contrast
O = dash_stage(O, log)           # reddish elbow/contour dash -> warm #502726, lower opacity
O = crook_stage(O, log)          # clean crook creases + soft wedge
O = neck_stage(O, log)           # straight reddish neck strokes out; curved tapered tendons + notch in
O = crease_stage(O, log)         # wrist + knuckle creases
O = arm_freckles(O, log)         # scatter under the sleeve hems, fading by mid upper arm
O = flush_lift(O, log)           # +4-5% elbows, knuckles, fingertips
O = belly_stage(O, log)          # abdomen depth
O, fa, info = face_stage(O)      # natural face freckles (A's stamped dots removed)
log['face_freckles'] = len(info)
O = restore_tattoos(O, A)
O = tick_fix(O, A, T)            # fix2: coral tick in the image-left hip tattoo
# ---- hard protections ----
allowed = (REG | FACE | (cv2.dilate(FACE.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0))
O = np.where(allowed[..., None], O, A)
O = restore_metal(O, A)
prot = objects | outline | (T.max(2) < 30)
O[prot] = A[prot]
dk = (gray < 60) & ~EYES           # fix1: dark T5 line cores keep cand_A's values (never lightened)
O[dk] = A[dk]
O[EYES] = T[EYES]
O = np.clip(np.round(O), 0, 255).astype(np.uint8)
Image.fromarray(O).save(os.path.join(HERE, 'cand_A3.png'), optimize=True)
json.dump({'log': log, 'face_dots': info}, open(os.path.join(HERE, 'work', 'build_skin3_log.json'), 'w'), indent=1)
print(log)
