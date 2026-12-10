"""Flattened-chest copy of the rig body plate.
python3 -I make_body.py <scratchpad>
body_new = rig_him/body/body.png with the chest pixels of chest_flat/final/clothed_front.png
(the rig plate's source him_front_Apose.png is pixel-identical to turnaround/final/clothed_front.png, so the map is 1:1)."""
import sys, json
import numpy as np
from PIL import Image
S = sys.argv[1]
L = lambda p: np.asarray(Image.open(p).convert('RGB'))
A = L(f'{S}/venice_help/him/him_front_Apose.png')
C = L(f'{S}/venice_help/turnaround/final/clothed_front.png')
F = L(f'{S}/chest_flat/final/clothed_front.png')
B = L(f'{S}/rig_him/body/body.png')
assert A.shape == C.shape == F.shape == B.shape == (2496, 1664, 3)
assert (A == C).all(), 'rig source != canon front'
m = (F != C).any(2)
assert (B[m] == C[m]).all(), 'plate differs from canon inside the chest change'
fly = (B != C).any(2)
assert not (m & fly).any(), 'chest change overlaps the fly edit'
N = B.copy(); N[m] = F[m]
Image.fromarray(N, 'RGB').save(f'{S}/chest_flat/rig/body/body.png', optimize=True)
def bbox(mm):
    ys, xs = np.nonzero(mm); return [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
dB = (N != B).any(2); dF = (N != F).any(2)
rep = dict(chest_change_px=int(m.sum()), chest_change_box=bbox(m),
           new_vs_old_plate_px=int(dB.sum()), new_vs_old_plate_box=bbox(dB),
           new_vs_flat_front_px=int(dF.sum()), new_vs_flat_front_box=bbox(dF),
           fly_px=int(fly.sum()), fly_box=bbox(fly))
print(json.dumps(rep))
json.dump(rep, open(f'{S}/chest_flat/rig/_work/make_body_report.json', 'w'), indent=1)
Image.fromarray((dB * 255).astype(np.uint8)).save(f'{S}/chest_flat/rig/_work/diffmask_body.png')
