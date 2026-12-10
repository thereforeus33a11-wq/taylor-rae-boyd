"""Find w for each target bow (perp px vs the review chord) and write levels/<s>/hisleft.png."""
import numpy as np, json, os
from PIL import Image
import swell_side as SS, meas_side as MS
L = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/chest_swell/levels/'
TARGET = {'s1': 16.0, 's2': 22.0, 's3': 28.0}
res = {}
for s, tb in TARGET.items():
    lo, hi = 0.0, 0.6
    for _ in range(18):
        w = (lo + hi) / 2
        o8, info = SS.build(w); b = MS.stats(o8.astype(float))['bow_perp']
        if b < tb: lo = w
        else: hi = w
    o8, info = SS.build(w); st = MS.stats(o8.astype(float))
    os.makedirs(L + s, exist_ok=True)
    Image.fromarray(o8).save(L + s + '/hisleft.png')
    res[s] = dict(w=round(w, 4), max_push_px=round(float(info['D'].max()), 2), bow=round(st['bow_perp'], 2), at_y=st['at_y'])
    print(s, res[s])
json.dump(res, open(L + 'side_w.json', 'w'), indent=1)
