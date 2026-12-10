#!/usr/bin/env python3
"""Round 4, fix round 1 (fix 6 only): re-runs build4.py with fix 6's disc centres moved onto skin.
Everything else is build4.py unchanged. Usage: build5.py <mode> [E1 E2]; mode = final | nofix6"""
import sys, os
sys.dont_write_bytecode = True
V4 = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/detail/v4'
sys.path.insert(0, os.path.join(V4, 'work'))
import build4 as b4
from build4 import *          # np, H, W, disc, gblur, skin_now, masks, lab, over, P

# disc centres: (x, y, rx, ry, angle, opacity). Old round-4 value in the comment where it moved.
ELB = [(566, 928, 20, 28, 35, P['FL_ELB']),            # image-left: unchanged (21 px inside the contour)
       (1331, 932, 20, 28, -35, 0.35)]                 # image-right: was (1366,930) on/outside the contour;
            # now ~17-18 px inside it, mirrored. 0.35 because the left elbow already carries round 3's disc
            # (+6.5 a* over T5) and the right never had one: 0.35 matches the left's TOTAL over T5 (a*, L*, area)
CRK = [(600, 950, 13, 11, 0, P['FL_CRK']), (1324, 958, 13, 11, 0, P['FL_CRK'])]
KNU = [(210, 1306), (251, 1298), (292, 1322), (303, 1334),   # was (252,1304) on crease, (323,1339) off hand
       (1612, 1302), (1652, 1303), (1692, 1315), (1721, 1328)]   # were (1612,1306) (1652,1310) (1692,1320) (1722,1333), on the crease
TIP = [(162, 1394), (218, 1425), (268, 1417), (309, 1390),   # were (163,1396) (272,1420) part-off, (318,1394) off hand
       (1763, 1348), (1738, 1381), (1682, 1399), (1612, 1390)]   # were (1772,1354) on nail point, (1740,1386) part-off
# per-disc opacity, calibrated so each knuckle's total a* over T5 is about +7 (pinky +4.6: it is already the
# pinkest skin, a* ~31) and each fingertip's about +5; (210,1306), (292,1322) and tip (218,1425) keep round 4's values
KNU_OP = [P['FL_KNU'], 0.36, P['FL_KNU'], 0.36, 0.32, 0.38, 0.30, 0.38]
TIP_OP = [0.33, P['FL_TIP'], 0.31, 0.37, 0.28, 0.38, 0.33, 0.34]
KNU_R = (7, 6)
def fix6_new(O):
    f = np.zeros((H, W), np.float32)
    def addf(m, op):
        nonlocal f; f = np.maximum(f, m * op)
    for (x, y, rx, ry, ang, op) in ELB + CRK:
        addf(disc(x, y, rx, ry, 0.6, ang), op)
    for (x, y), op in zip(KNU, KNU_OP):
        addf(disc(x, y, KNU_R[0], KNU_R[1], 0.8), op)
    for (x, y), op in zip(TIP, TIP_OP):
        addf(disc(x, y, 6, 6, 0.8), op)
    L = lab(O)[..., 0]
    sk = skin_now(O) * (ARM_L | ARM_R | HAND_L | HAND_R) * (L > 55)
    f = f * gblur(sk, 0.8) * sk
    b4.LOG['fix6_px'] = int((f > 0.004).sum())
    return over(O, f, b4.FL)

if __name__ == '__main__':
    mode = sys.argv[1]; names = sys.argv[2:] or ['E1', 'E2']
    out = os.path.join(V4, 'r5', 'stage', mode)
    os.makedirs(out, exist_ok=True)
    b4.V4 = out                                         # build() writes T8_<name>.png here
    b4.fix6 = fix6_new if mode == 'final' else (lambda O: O)
    for nm in names:
        b4.LOG.clear(); b4.build(nm); print(mode, nm, dict(b4.LOG))
