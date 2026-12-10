import sys, pickle
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
sys.path.insert(0, 'tools')
from armfix_core import *
ROOT = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/'
B = np.asarray(Image.open(ROOT + 'fly_closed/final/clothed_hisright.png').convert('RGB')).astype(float)[:, ::-1].copy()
MK = pickle.load(open('measure/tools/_arm_masks.pkl', 'rb'))['MK']
aR = MK['hisright']['arm']
d = np.load('work_arm/proto1.npz'); aw = d['aw']
KR = core_mask(aR, MK['hisright']['hand'], 790)
O = ndi.binary_dilation(KR, iterations=5)
O[:850] = False
need = O & (aw < 0.999)
for y in range(850, 1310, 10):
    xs = np.where(need[y])[0]
    if len(xs) == 0: continue
    # runs
    r = []; s = xs[0]; p = xs[0]
    for x in xs[1:]:
        if x != p + 1: r.append((s, p)); s = x
        p = x
    r.append((s, p))
    print(y, r)
np.save('work_arm/KR.npy', KR)
