"""Stage 4: local repairs on the squared torso (on top of stage 3).
Right-side repairs inside the mirrored band are copied to the left as their mirror image."""
import numpy as np, cv2, sys
RP = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/repose2/'
sys.path.insert(0, RP)
from geom import *
from seg2 import ld
from build_util import *

C0 = ld(RP + '../clothed_v14a.png')
SC = ld(RP + 'stage3_C.png'); SB = ld(RP + 'stage3_B.png')
yy, xx = np.mgrid[0:H, 0:W]
strip = C0[:, 20:320].copy()
PLATE = np.concatenate([strip] * (W // 300 + 2), 1)[:, :W]
TM_t, AM_t, band, band_L = np.load(RP + 'gen/s2_masks.npy')
LNC = np.array([18, 11, 9], np.float32)

def fix_fuzz(img):
    L = img.mean(2)
    for y in range(436, 545):
        d = np.nonzero(L[y, 995:1075] < 70)[0]
        if not len(d): continue
        xo = 995 + d.max()
        img[y, xo + 3:1110] = PLATE[y, xo + 3:1110]
        # 2 px AA ramp from the line to the plate
        for k, w in ((1, 0.35), (2, 0.75)):
            img[y, xo + k] = img[y, xo + k] * (1 - w) + PLATE[y, xo + k] * w
    return img

def remirror(img, x0, x1, y0, y1):
    """copy the mirror image of the right-side window [x0,x1]x[y0,y1] to the left where the band is"""
    M = mirror(img)
    win = np.zeros((H, W), bool); win[y0:y1, 2 * C - x1:2 * C - x0 + 1] = True
    m = win & band_L
    img[m] = M[m]
    return img

# ---- (a) fuzz outside the right shoulder (base hole-fill streaks) ----
SC = fix_fuzz(SC); SB = fix_fuzz(SB)

# ---- (b) bare: breast-side line broken at the armpit + blob at the sleeve-tan corner ----
SB3 = SB.copy()
side = [(958, 553), (950, 561), (946, 572), (944, 588), (942, 604), (938, 617), (932, 628), (922, 637), (908, 642), (894, 645), (882, 646)]
er = poly_mask(side[1:-1], 6) & (SB.mean(2) < 135)
er |= (np.abs(xx - 971) <= 7) & (np.abs(yy - 597) <= 9) & (SB.mean(2) < 185) & (xx > 967)
er |= (np.abs(xx - 941) <= 4) & (np.abs(yy - 630) <= 4) & (SB.mean(2) < 185)
SB = inpaint(SB, dil(er, 1), 5)
SB = put(SB, stroke_alpha((H, W), side, [1.0, 1.35, 1.5, 1.5, 1.45, 1.4, 1.35, 1.3, 1.25, 1.2, 1.15]), LNC)
# armpit junction: arm inner line and torso outline split cleanly (both images)
arm_l = [(965, 598), (965.3, 615), (965.8, 632), (967, 648), (969.5, 660), (972.5, 678), (974.5, 690), (976.5, 702), (977.5, 710)]
tor_l = [(965.5, 632), (962.5, 646), (960.5, 660), (959.3, 672), (958.5, 686), (957, 702), (956, 710)]
for nm in ('C', 'B'):
    img = SC if nm == 'C' else SB
    y0 = 650 if nm == 'C' else 606
    z = (xx >= 950) & (xx <= 984) & (yy >= y0) & (yy <= 706) & (img.mean(2) < 120)
    img = inpaint(img, dil(z, 1), 4)
    al = np.maximum(stroke_alpha((H, W), arm_l, [1.6] * 9), stroke_alpha((H, W), tor_l, [1.0, 1.5, 1.6, 1.6, 1.6, 1.6, 1.6]))
    al = al * ((yy >= y0 - 2) & (yy <= 708))
    img = put(img, al, LNC)
    if nm == 'C': SC = img
    else: SB = img
# leftover smudge right of the arm line at the sleeve-tan corner (bare)
for y in range(589, 608):
    ref = SB[y, 975].copy()
    SB[y, 966:975] = ref
    SB[y, 965] = 0.5 * SB[y, 965] + 0.5 * ref
SC = remirror(SC, 940, 990, 640, 712)
SB = remirror(SB, 880, 990, 560, 712)

sv(SC, RP + 'stage4_C.png'); sv(SB, RP + 'stage4_B.png')
print('done')
