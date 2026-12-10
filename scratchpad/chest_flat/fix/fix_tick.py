"""Front view, S-tick fix (review round 1 blocker).

Cause: the tee-panel composite mask (front/build_mask.py polygon edge (880,663)-(895,672)-(920,676))
crosses the tick above the S. Above that edge the final kept the canon (unwarped) pixels, below it
the print was moved by the smooth print warp (content shift about (-0.3,+1.4) px here). The tick
and the S apex were split between the two, so the tick floated and left a speck.

Fix (deterministic, no service call): inside x 886-916, y 662-686 only,
  1. B  = prev final with its light strokes inpainted (TELEA r3, mask L>38 dilated 2 px),
  2. re-lay the canon tick + S apex with the SAME warp field the rest of the print used
     (front/pt/v2_flow.npy; bicubic for the thin tick, bilinear for the apex like the rest of the
     print), with the same lift/relay formula as front/print_transplant.py:
        New = Ow + (1-aw)*(B - Fow),  blended into B by the warped, feathered letter mask,
  3. paste New over prev with a box weight that is 1 inside x 888-914, y 664-681 and ramps to 0
     at the box edges, so nothing outside x 886-916, y 662-686 can change.
"""
import cv2, numpy as np, sys, json, hashlib
S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
CANON = S + '/venice_help/turnaround/final/clothed_front.png'
PREV = S + '/chest_flat/fix/prev_clothed_front.png'
FLOW = S + '/chest_flat/front/pt/v2_flow.npy'
X0, Y0, X1, Y1 = 680, 640, 1010, 830          # flow work box (print_transplant.py)
OUT = sys.argv[1] if len(sys.argv) > 1 else S + '/chest_flat/fix/new_clothed_front.png'

O = cv2.imread(CANON)
P = cv2.imread(PREV)
fs = np.load(FLOW)

# ---- canon print lift in a local zone around the tick / S apex (work-box coords) ----
zx0, zy0, zx1, zy1 = 870, 650, 930, 705
Oz = O[Y0:Y1, X0:X1].copy()
Lo = Oz.astype(np.float32).mean(2)
zone = np.zeros(Lo.shape, bool); zone[zy0 - Y0:zy1 - Y0, zx0 - X0:zx1 - X0] = True
mo = (Lo > 45) & zone
mdo = cv2.dilate(mo.astype(np.uint8), np.ones((7, 7), np.uint8))
Fo = cv2.inpaint(Oz, mdo, 9, cv2.INPAINT_TELEA)
Lfo = Fo.astype(np.float32).mean(2)
a = np.clip((Lo - Lfo) / np.maximum(130.0 - Lfo, 20.0), 0, 1) * (mdo > 0)

# ---- warp with the same field as the rest of the print ----
h, w = Lo.shape
gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
mx = gx + fs[..., 0]; my = gy + fs[..., 1]
def rm(I, interp):
    return cv2.remap(I.astype(np.float32), mx, my, interp, borderMode=cv2.BORDER_REFLECT)
# The rest of the print was resampled bilinearly. A bilinear 0.4 px shift dims a 2 px stroke by
# ~15-20 %, so the thin tick (output rows <= 673) is resampled bicubically to keep its canon
# brightness; it hands over to bilinear across rows 674-677 so the S apex/strokes match the
# bilinear S below the box exactly.
yo = (gy + Y0)
wc = np.clip((677.0 - yo) / 4.0, 0, 1)
def rmh(I):
    L, C = rm(I, cv2.INTER_LINEAR), rm(I, cv2.INTER_CUBIC)
    ww = wc if L.ndim == 2 else wc[..., None]
    return C * ww + L * (1 - ww)
Ow, Fow = rmh(Oz), rmh(Fo)
aw = np.clip(rmh(a), 0, 1)
mdw = rm((mdo > 0).astype(np.float32), cv2.INTER_LINEAR)

# ---- background of the prev final with its light strokes removed ----
Pz = P[Y0:Y1, X0:X1].copy()
LP = Pz.astype(np.float32).mean(2)
bzone = np.zeros(LP.shape, bool); bzone[656 - Y0:696 - Y0, 880 - X0:922 - X0] = True
mb = ((LP > 38) & bzone).astype(np.uint8)
mb = cv2.dilate(mb, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))) * bzone
B = cv2.inpaint(Pz, mb.astype(np.uint8), 3, cv2.INPAINT_TELEA).astype(np.float32)

# ---- relay (same formula as print_transplant.py) ----
New = Ow + (1 - aw[..., None]) * (B - Fow)
k = np.clip(cv2.GaussianBlur(mdw, (0, 0), 1.0) * 1.5, 0, 1)[..., None]
New = B * (1 - k) + New * k

# ---- box weight: 1 in core, linear ramp to 0 at the allowed box edges ----
yy, xx = np.mgrid[Y0:Y1, X0:X1].astype(np.float32)
def ramp(v, lo_out, lo_in, hi_in, hi_out):
    return np.clip(np.minimum((v - lo_out) / (lo_in - lo_out), (hi_out - v) / (hi_out - hi_in)), 0, 1)
W = (ramp(xx, 885, 888, 914, 917) * ramp(yy, 661, 664, 681, 687))[..., None]
Cz = Pz.astype(np.float32) * (1 - W) + New * W
C = P.copy()
C[Y0:Y1, X0:X1] = np.clip(np.round(Cz), 0, 255).astype(np.uint8)
cv2.imwrite(OUT, C)
print('wrote', OUT, hashlib.md5(open(OUT, 'rb').read()).hexdigest())
