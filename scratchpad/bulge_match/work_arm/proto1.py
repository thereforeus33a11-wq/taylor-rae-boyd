import sys, pickle, time
import numpy as np
from PIL import Image
sys.path.insert(0, 'tools')
from armfix_core import *
ROOT = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/'
A = np.asarray(Image.open(ROOT + 'fly_closed/final/clothed_hisleft.png').convert('RGB')).astype(float)
B = np.asarray(Image.open(ROOT + 'fly_closed/final/clothed_hisright.png').convert('RGB')).astype(float)[:, ::-1].copy()
MK = pickle.load(open('measure/tools/_arm_masks.pkl', 'rb'))['MK']
aL, aR = MK['hisleft']['arm'], MK['hisright']['arm']
t = time.time()
KL = core_mask(aL, MK['hisleft']['hand'], 790)
alpha, S, D, rD = source_matte(A, KL)
print('matte', time.time() - t)
LA, LB = luma(A), luma(B)
ys = np.arange(800, 1000)
fS, bS = edges_rows(LA, aL, ys, dx=DX)
ysR = np.arange(800, 1000)
fR, bR = [], []
fRr, bRr = edges_rows(LB, aR, np.array([y for y in ys if y in aR]))
maps = build_maps(fRr, bRr, fS, bS, ys)
for y in (825, 845, 865, 880, 900):
    print(y, ['%.1f' % v for v in maps[y]])
Aw = to_target(A, maps)
aw = to_target(alpha, maps)
Sw = to_target(S, maps)
seam, (xa, xb) = find_seam(B, Aw, fRr, bRr, ys)
print('seam rows', min(seam.values()), max(seam.values()), xa, xb)
np.savez_compressed('work_arm/proto1.npz', alpha=alpha.astype(np.float32), aw=aw.astype(np.float32))
# quick composite over B (no rebuild): below seam
out = B.copy()
below = np.zeros((H, W), bool)
for x in range(W):
    ys_ = seam.get(x, SEAM_Y0 if x < xa or x > xb else None)
    below[seam.get(x, 865):, x] = True
m = below & (aw > 0)
comp = Aw + (1 - aw[..., None]) * (B - Sw)
out[m] = comp[m]
im = np.clip(out, 0, 255).astype(np.uint8)
Image.fromarray(im[760:1500, 740:1040]).save('work_arm/proto1_comp.png')
a8 = (np.clip(aw, 0, 1) * 255).astype(np.uint8)
Image.fromarray(a8[760:1500, 740:1040]).save('work_arm/proto1_alpha.png')
