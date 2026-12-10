import sys, numpy as np, cv2
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles')
import freckles15 as F
W15 = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles/work15/'
v = sys.argv[1]
split = dict(front=(820, 2280), back=(820, 2330), herleft=(820, 2260), herright=(820, 2260))[v]
view = dict(name=v, landmarks=dict(y_tee_split=split[0], y_feet_split=split[1]), nodot={})
c = F.load_rgb(W15 + 'in/%s_clothed.png' % v)[..., :3]
b = F.load_rgb(W15 + 'in/%s_bare.png' % v)[..., :3]
m = F.view_masks15(c, b, view)
Es = m['e']; body = m['body_b']; occ = m['occ']
nt = body & (Es < 0.6)
n, lab, st, _ = cv2.connectedComponentsWithStats(nt.astype(np.uint8), 8)
near = cv2.dilate(occ.astype(np.uint8), F.disk(3)).astype(bool)
tl = np.zeros(n, bool); tl[np.unique(lab[nt & near])] = True
for i in range(1, n):
    if not tl[i] and st[i, 4] >= 150:
        print(v, 'island', st[i].tolist(), 'zone', np.bincount(m['zone'][lab == i], minlength=5).tolist())
