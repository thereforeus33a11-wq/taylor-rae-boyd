"""Row-band runs of the rebuild masks and the torso/arm background gap. -> _arm_bands.json, _arm_waistgap.json"""
import json
import pickle
import sys

import numpy as np

sys.path.insert(0, '.')
from common import DISP, OUT, load, figure_mask

RP = pickle.load(open(OUT + 'tools/_arm_rebuild.pkl', 'rb'))
PK = pickle.load(open(OUT + 'tools/_arm_masks.pkl', 'rb'))


def runs(b):
    d = np.diff(np.concatenate([[0], b.astype(np.int8), [0]]))
    s = np.where(d == 1)[0]
    e = np.where(d == -1)[0] - 1
    return [[int(a), int(c)] for a, c in zip(s, e)]


out = {'uncovered': {}, 'newly_covered': {}}
for y in range(800, 1480, 20):
    out['uncovered'][y] = runs(RP['UNC'][y])
    out['newly_covered'][y] = runs(RP['NEW'][y])
json.dump(out, open(OUT + 'tools/_arm_bands.json', 'w'))

gap = {}
for nm, a in (('hisleft', load(DISP + 'clothed_hisleft.png')), ('hisright', load(DISP + 'clothed_hisright.png', mirror=True))):
    m, _, _ = figure_mask(a)
    arm = PK['MK'][nm]['arm']
    res = {}
    for y in range(880, 1070, 5):
        if y not in arm:
            continue
        xs = np.where(~m[y, 780:arm[y][0]])[0]
        res[y] = [int(xs.min() + 780), int(xs.max() + 780)] if len(xs) >= 3 else None
    gap[nm] = res
json.dump(gap, open(OUT + 'tools/_arm_waistgap.json', 'w'))
print('ok')
