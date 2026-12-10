"""Front levels. Each level's added cues scale with the side level's added bow:
r = (bow - flat_bow) / (28 - flat_bow), flat_bow = 9.36 (review_r2 chord, measured).
Side easing amplitude is calibrated so the tee is 290 / 292 / 294 px wide at y 790
(flat 288, old 296; same width method as review_r2/width2.py)."""
import json, numpy as np
from PIL import Image
import swell_front as SF, meas_front as MF
L = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/chest_swell/levels/'
FLAT_BOW = 9.36
side = json.load(open(L + 'side_w.json'))
TW = {'s1': 290, 's2': 292, 's3': 294}
REF = dict(p=0.5, g=0.67, lam=1.0, shade=9.0, lift=4.5)   # s3 reference strengths
out = {}
for s in ('s1', 's2', 's3'):
    r = (side[s]['bow'] - FLAT_BOW) / (28.0 - FLAT_BOW)
    lv = {k: v * r for k, v in REF.items()}
    # calibrate side easing scale k: AL = 5k, AR = 2.6k  -> width at y 790
    lo, hi = 0.0, 1.6
    for _ in range(16):
        k = (lo + hi) / 2
        lv.update(AL=5 * k, AR=2.6 * k)
        o8, info = SF.build(lv)
        wL, wR = MF.widths(o8, [790])[790]; w = wR - wL
        if w < TW[s]: lo = k
        else: hi = k
    k = hi; lv.update(AL=5 * k, AR=2.6 * k)
    o8, info = SF.build(lv)
    Image.fromarray(o8).save(L + s + '/front.png')
    wL, wR = MF.widths(o8, [790])[790]
    out[s] = dict(r=round(r, 3), **{k2: round(v, 3) for k2, v in lv.items()}, width790=wR - wL,
                  print_shift_max=round(info['print_shift_max'], 2), fac=[round(info['fac_min'], 2), round(info['fac_max'], 2)])
    print(s, out[s])
json.dump(out, open(L + 'front_params.json', 'w'), indent=1)
