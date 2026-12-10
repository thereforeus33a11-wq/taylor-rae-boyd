"""Proof that G3 options equal G2 outside the face window and its 32 px (2x) feather band.
For each option and crop: count pixels that differ from G2 at 2x and at 1x (a) outside OUTER (window + feather) and
(b) inside it; crops c3-c5 must be byte-identical files (sha256)."""
import sys, json, hashlib, numpy as np, cv2
S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
sys.path.insert(0, S + '/clean/trial_G3/code')
from window_G3 import OUTER, alpha2x
BOX = json.load(open(S + '/clean/crops/crops.json'))['boxes_x0y0x1y1']
G2 = S + '/clean/trial_G/G2'; G3 = S + '/clean/trial_G3'
KEYS = ['c1_face', 'c2_ears_choker', 'c3_hand_cuff', 'c4_belt_navel_hem', 'c5_boot_jeanshem']
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
res = {}
for opt in sys.argv[1:]:
    res[opt] = {}
    for k in KEYS:
        x0, y0, x1, y1 = BOX[k]; r = {}
        for sc in (2, 1):
            a = cv2.imread(f'{G2}/{k}_{sc}x.png'); b = cv2.imread(f'{G3}/{opt}/{k}_{sc}x.png')
            h, w = a.shape[:2]
            # pixel footprint (1x coords) of each output pixel; 'inside' = touches OUTER at all
            px0 = x0 + np.arange(w) / sc; px1 = px0 + 1 / sc; py0 = y0 + np.arange(h) / sc; py1 = py0 + 1 / sc
            inx = (px1 > OUTER[0]) & (px0 < OUTER[2]); iny = (py1 > OUTER[1]) & (py0 < OUTER[3])
            inside = iny[:, None] & inx[None, :]
            d = (a != b).any(-1)
            r[f'{sc}x'] = dict(px_outside=int((~inside).sum()), diff_outside=int((d & ~inside).sum()),
                               px_inside=int(inside.sum()), diff_inside=int((d & inside).sum()),
                               max_abs_outside=int(np.abs(a.astype(int) - b.astype(int))[~inside].max()) if (~inside).any() else 0)
            if sc == 2:   # also: every pixel with window weight exactly 0 is G2's byte
                wgt = alpha2x(x0, y0, w, h); r['2x']['diff_where_weight0'] = int((d & (wgt == 0)).sum())
        r['sha_equal_2x'] = sha(f'{G2}/{k}_2x.png') == sha(f'{G3}/{opt}/{k}_2x.png')
        r['sha_equal_1x'] = sha(f'{G2}/{k}_1x.png') == sha(f'{G3}/{opt}/{k}_1x.png')
        res[opt][k] = r
        print(opt, k, r)
json.dump(dict(outer_1x=OUTER, result=res), open(G3 + '/measure/diff_outside_window.json', 'w'), indent=1)
