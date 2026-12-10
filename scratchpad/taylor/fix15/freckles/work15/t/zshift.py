import sys, numpy as np, cv2
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles')
import freckles15 as F
v = sys.argv[1]
view = F.load_view(v)
c = F.load_rgb('demo/in/%s_clothed.png' % v)[..., :3]; b = F.load_rgb('demo/in/%s_bare.png' % v)[..., :3]
c2 = F.load_rgb('work15/repaint/%s_clothed_repainted.png' % v)[..., :3]; b2 = F.load_rgb('work15/repaint/%s_bare_repainted.png' % v)[..., :3]
m0 = F.view_masks15(c, b, view); m1 = F.view_masks15(c2, b2, view)
for z in (F.Z_TAN, F.Z_TEE, F.Z_DENIM):
    A = m0['zone'] == z; B = m1['zone'] == z
    x = A ^ B
    per = (A & ~cv2.erode(A.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)).sum()
    n, lab, st, _ = cv2.connectedComponentsWithStats(x.astype(np.uint8), 8)
    big = sorted(st[1:, 4])[-5:] if n > 1 else []
    print(F.ZONE_NAMES[z], 'A', A.sum(), 'xor', x.sum(), 'perimeter', per, 'mean shift px %.2f' % (x.sum() / max(per, 1)), 'largest xor comps', big)
    if n > 1:
        i = 1 + int(np.argmax(st[1:, 4])); print('   largest at', st[i, :4])
