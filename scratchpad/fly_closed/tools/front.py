"""FRONT: soft-chest front with the closed fly pasted in through the fly edit mask.
python3 -I front.py <scratchpad> <front_bleed workdir>
The closed-fly pixels are rig_him/body/body.png's, with the 482 band-end pixels that front_bleed.py gives full weight
(run front_bleed.py first; it writes <workdir>/body_fixed.png)."""
import sys, json, hashlib
import numpy as np
from PIL import Image
S = sys.argv[1]
L = lambda p: np.asarray(Image.open(p).convert('RGB'))
md5 = lambda p: hashlib.md5(open(p, 'rb').read()).hexdigest()
C = L(f'{S}/venice_help/turnaround/final/clothed_front.png')      # canon (flat chest, open fly)
A = L(f'{S}/venice_help/him/him_front_Apose.png')                  # rig plate source
B = L(f'{S}/rig_him/body/body.png')                                 # canon + closed fly
BX = L(f'{sys.argv[2]}/body_fixed.png')                             # same, band-end skin bleed removed
F = L(f'{S}/chest_swell/final/clothed_front.png')                   # soft chest + open fly
fm = np.asarray(Image.open(f'{S}/rig_him/body/work/fly_region.png'))  # feathered fly edit mask (paste weight)
MASK = fm > 0
def bbox(m):
    ys, xs = np.nonzero(m); return [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())] if m.any() else None
assert A.shape == B.shape == C.shape == F.shape == (2496, 1664, 3)
rep = {'A_equals_C': bool((A == C).all())}
# NB: since 20:22 the canon front is the flat chest, while rig_him/body/body.png still carries the old bust in the
# chest box. So B != C in two places: the old-bust chest (y 618-833) and the fly edit. 'fly' = the part below y 900.
yy, xx = np.mgrid[0:2496, 0:1664]
chest = (F != C).any(2); dBC = (B != C).any(2); dBF = (B != F).any(2)
fly = dBC & (yy >= 900); bust = dBC & (yy < 900)
rep.update(old_bust_px_in_body_png=int(bust.sum()), old_bust_box=bbox(bust), fly_px=int(fly.sum()), fly_box=bbox(fly), fly_outside_mask=int((fly & ~MASK).sum()),
           mask_px=int(MASK.sum()), mask_box=bbox(MASK),
           chest_px=int(chest.sum()), chest_box=bbox(chest), chest_and_mask_overlap=int((chest & MASK).sum()),
           chest_and_fly_overlap=int((chest & fly).sum()),
           body_vs_soft_px=int(dBF.sum()), body_vs_soft_box=bbox(dBF),
           body_vs_soft_outside_softchest_oldbust_fly=int((dBF & ~chest & ~bust & ~fly).sum()))
CHEST_BOX = (656, 598, 1014, 834); FLY_BOX = (657, 1010, 1006, 1250)   # x0,y0,x1,y1 inclusive
inb = lambda b: (xx >= b[0]) & (xx <= b[2]) & (yy >= b[1]) & (yy <= b[3])
rep['identical_outside_chest_box_and_fly_box'] = bool(not (dBF & ~inb(CHEST_BOX) & ~inb(FLY_BOX)).any())
assert rep['identical_outside_chest_box_and_fly_box'] and rep['chest_and_mask_overlap'] == 0 and rep['fly_outside_mask'] == 0
bx = (BX != B).any(2)
assert not (bx & ~MASK).any()
rep.update(bleed_fix_px=int(bx.sum()), bleed_fix_box=bbox(bx))
N = F.copy(); N[MASK] = BX[MASK]
out = f'{S}/fly_closed/final/clothed_front.png'
Image.fromarray(N, 'RGB').save(out, optimize=True)
R = L(out); assert (R == N).all()
d = (R != F).any(2)
rep.update(new_vs_soft_px=int(d.sum()), new_vs_soft_box=bbox(d), new_vs_soft_outside_mask=int((d & ~MASK).sum()),
           new_vs_soft_max_level=int(np.abs(R.astype(int) - F.astype(int)).max()),
           new_vs_canon_px=int((R != C).any(2).sum()),
           new_vs_canon_expected_chest_plus_fly=int((chest | fly).sum()),
           new_vs_body_png_px=int((R != B).any(2).sum()),
           new_vs_body_png_outside_chest_box_px=int(((R != B).any(2) & ~inb(CHEST_BOX)).sum()),
           md5_soft=md5(f'{S}/chest_swell/final/clothed_front.png'), md5_new=md5(out))
# inside the mask: equals body.png; outside: equals soft-chest front
rep['inside_mask_equals_body_png_except_bleed_fix'] = bool((R[MASK & ~bx] == B[MASK & ~bx]).all())
rep['inside_mask_equals_fixed_plate'] = bool((R[MASK] == BX[MASK]).all())
rep['outside_mask_equals_soft_front'] = bool((R[~MASK] == F[~MASK]).all())
print(json.dumps(rep, indent=1))
json.dump(rep, open(f'{S}/fly_closed/check/front.json', 'w'), indent=1)
Image.fromarray((d * 255).astype(np.uint8)).save(f'{S}/fly_closed/check/diffmask_front.png')
