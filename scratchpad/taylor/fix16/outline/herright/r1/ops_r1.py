# her-right outline ops, fix round 1 (run by drive_r1.py). Stages 1-13 are the v16 pipeline (work/ops_hr.py);
# the r1 stages follow.
import ops_hr as O
STAGES = list(O.STAGES)

import numpy as np
import r1band_hr


def P(n, k, f):
    return {"n": n, "t": "paint", "k": k, "f": f}


def _band(ctx, k):
    return r1band_hr.run(ctx, k)


import fix_r1_hr as FX
R1FIX = [
  P("junctionT", "both", FX.junction_t),         # forearm over the buttock / shorts corner: unbroken forearm line, T
  P("armBack", "both", FX.arm_back),             # one stroke deltoid .. wrist on v14's path
  P("hairTuck", "both", FX.hair_tuck),           # H8: the hair lock tucks behind the arm (no doubled line)
  P("forearmFront", "both", FX.forearm_front),   # A13/K8-10: one steady stroke over the hip into the hand
  P("deltoidFront", "bare", FX.deltoid_front),   # v14's two tapered deltoid-front strokes (lost edge between)
  P("glutealFold", "both", FX.gluteal_fold),     # B5/O: soft definite tuck at the fold, crease joins it
  P("nippleV14", "bare", FX.nipple_v14),         # C6/E: v14's raised nub and tuck
]
BANDST = [P("bandpass", "both", _band)]
POST = []
STAGES += [("r1fix", R1FIX), ("band", BANDST), ("post", POST)]
