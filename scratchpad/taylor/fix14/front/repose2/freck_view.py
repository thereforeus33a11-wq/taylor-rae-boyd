"""front view json for the shared freckle tool, moved onto the re-posed shoulders (written in this folder only)."""
import json, numpy as np, sys, copy, cv2
RP = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/repose2/'
sys.path.insert(0, RP)
from geom import *
v = json.load(open(RP + '../../freckles/maps/front.json'))
def fwd(x, y):
    yy_ = max(y, 440)
    xt = np.arange(800, 1400, 0.25)
    xs = row_map_right(yy_, xt)
    return float(np.interp(x, xs, xt))
def tr_pt(p): return [round(fwd(p[0], p[1]), 1), p[1]]
def mir_pt(p): return [round(2 * C - p[0], 1), p[1]]
L = v['areas']['shoulder_herleft']
L2 = copy.deepcopy(L)
for k in ('support', 'extent'): L2[k] = [tr_pt(p) for p in L[k]]
for b in L2['blobs']: b['c'] = tr_pt(b['c'])
L2['seed'] = 14610   # seed 14606 drew 6 dots on her-left (0.9 visible per 50x50 vs 5.7 her-right); 14610: 13 dots, 4.2, all checks pass
R2 = copy.deepcopy(L2); R2['seed'] = v['areas']['shoulder_herright']['seed']
for k in ('support', 'extent'): R2[k] = [mir_pt(p) for p in L2[k]][::-1]
for b in R2['blobs']: b['c'] = mir_pt(b['c']); b['a'] = -b['a']
v['areas'] = {'shoulder_herright': R2, 'shoulder_herleft': L2}
pr = [tr_pt(p) for p in v['erase_protect'][1]]
v['erase_protect'] = [[mir_pt(p) for p in pr][::-1], pr]
er = [tr_pt(p) for p in v['erase'][1]]
v['erase'] = [[mir_pt(p) for p in er][::-1], er]
v['note'] += ' v14 pass 2: areas moved onto the squared shoulders (her-left mapped with the torso re-pose, her-right its mirror).'
json.dump(v, open(RP + 'freck/front_v14.json', 'w'), indent=1)
print(json.dumps(v['areas'])[:600])
# overlay check
from seg2 import ld
B = ld(RP + 'stage7_B.png').astype(np.uint8).copy()
for a in v['areas'].values():
    cv2.polylines(B, [np.array(a['support'], np.int32)], True, (0, 200, 0), 1)
    for b in a['blobs']:
        cv2.ellipse(B, (int(b['c'][0]), int(b['c'][1])), (int(b['r'][0]), int(b['r'][1])), b['a'], 0, 360, (255, 0, 255), 1)
for p in v['erase_protect']:
    cv2.polylines(B, [np.array(p, np.int32)], True, (0, 120, 255), 1)
cv2.imwrite(RP + 'z/freck_ov.png', cv2.cvtColor(B[400:740, 560:1240], cv2.COLOR_RGB2BGR))
