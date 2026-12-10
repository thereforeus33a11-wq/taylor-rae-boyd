import sys, time, numpy as np, cv2
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles')
import freckles15 as F
W15 = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles/work15/'
v = sys.argv[1]
split = dict(front=(820, 2280), back=(820, 2330), herleft=(820, 2260), herright=(820, 2260))[v]
view = dict(name=v, landmarks=dict(y_tee_split=split[0], y_feet_split=split[1]), nodot={})
c = F.load_rgb(W15 + 'in/%s_clothed.png' % v)[..., :3]
b = F.load_rgb(W15 + 'in/%s_bare.png' % v)[..., :3]
t = time.time()
m = F.view_masks15(c, b, view)
print('masks %.1fs' % (time.time() - t), m['levels'], m['thr'])
col = {0: (0, 0, 0), 1: (220, 120, 60), 2: (80, 200, 255), 3: (40, 40, 220), 4: (200, 0, 200)}
o = (b * 0.35).astype(np.uint8)
for z, cc in col.items():
    if z == 0: continue
    o[m['zone'] == z] = (np.array(cc) * 0.7 + b[m['zone'] == z] * 0.3).astype(np.uint8)
o[m['ink']] = (0, 0, 0)
o[m['hair'] & m['skin_b']] = (255, 255, 0)
small = cv2.resize(o[380:2500, 380:1320], None, fx=0.42, fy=0.42, interpolation=cv2.INTER_AREA)
F.save_rgb(small, W15 + 't/zones_%s.png' % v)
np.savez_compressed(W15 + 't/masks_%s.npz' % v, zone=m['zone'], e=m['e'])
