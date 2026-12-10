"""Soft-chest + closed-fly copy of the rig body plate.
python3 -I make_body.py <scratchpad> <front_bleed workdir>
body_new = rig_him/body/body.png (canon + closed fly, old bust in the chest box)
           + the soft-chest pixels of chest_swell/final/clothed_front.png in the chest box (every pixel where the plate
             differs from the soft front above the fly: the old bust -> soft chest change)
           + the 482 fly-band-end pixels given full weight by fly_closed/tools/front_bleed.py (inside the fly mask).
The result must equal fly_closed/final/clothed_front.png exactly."""
import sys, json
import numpy as np
from PIL import Image
S, FB = sys.argv[1], sys.argv[2]
L = lambda p: np.asarray(Image.open(p).convert('RGB'))
A = L(f'{S}/venice_help/him/him_front_Apose.png')
C = L(f'{S}/venice_help/turnaround/final/clothed_front.png')
F = L(f'{S}/chest_swell/final/clothed_front.png')
B = L(f'{S}/rig_him/body/body.png')
BX = L(f'{FB}/body_fixed.png')
FC = L(f'{S}/fly_closed/final/clothed_front.png')
fm = np.asarray(Image.open(f'{S}/rig_him/body/work/fly_region.png')) > 0
assert A.shape == C.shape == F.shape == B.shape == (2496, 1664, 3)
assert (A == C).all(), 'rig source != canon front'
yy = np.mgrid[0:2496, 0:1664][0]
fly = (B != C).any(2) & (yy >= 900)
assert not (fly & ~fm).any()
m = (F != B).any(2) & ~fm                       # chest change: old bust -> soft chest
assert not (m & (yy >= 900)).any(), 'chest change reaches below y 900'
bx = (BX != B).any(2)
assert not (bx & ~fm).any()
N = B.copy(); N[m] = F[m]; N[bx] = BX[bx]
assert (N == FC).all(), 'plate != closed-fly front'
Image.fromarray(N, 'RGB').save(f'{S}/fly_closed/rig/body/body.png', optimize=True)
def bbox(mm):
    ys, xs = np.nonzero(mm); return [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
dB = (N != B).any(2)
softchest = (F != C).any(2)
rep = dict(chest_change_px=int(m.sum()), chest_change_box=bbox(m),
           chest_change_old_bust_px=int(((B != C).any(2) & (yy < 900)).sum()), soft_chest_vs_canon_px=int(softchest.sum()),
           bleed_fix_px=int(bx.sum()), bleed_fix_box=bbox(bx),
           new_vs_old_plate_px=int(dB.sum()), new_vs_old_plate_box=bbox(dB),
           new_equals_closed_fly_front=True,
           new_vs_canon_px=int((N != C).any(2).sum()), new_vs_canon_box=bbox((N != C).any(2)))
print(json.dumps(rep))
json.dump(rep, open(f'{S}/fly_closed/rig/_work/make_body_report.json', 'w'), indent=1)
