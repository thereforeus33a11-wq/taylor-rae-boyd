import sys, json, numpy as np, cv2
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/freckles')
import freckles15 as F
v = sys.argv[1]
view = F.load_view(v)
c = F.load_rgb('in2/%s_clothed.png' % v)[..., :3]; b = F.load_rgb('in2/%s_bare.png' % v)[..., :3]
D = F.dots_from_json(json.load(open('run3/%s_dots.json' % v)))
res = F.apply_view15(view, c, b, dots=D)
m, dd = res['masks'], res['dd']
H, W = m['zone'].shape
from scipy import ndimage as ndi
occ = m["occ_clothed"]; docc, (iy, ix) = ndi.distance_transform_edt(~occ, return_indices=True)
lab0 = dd["parts"]["label"]; docc = np.where(lab0 == lab0[iy, ix], docc, 1e6)
vc = m['vis_clothed'] & F.freckle_visible(m)
kc = res['kept_clothed']; Dc = D[kc]; Dc = Dc[Dc[:, 9] == 0]
dens = dd['dens']
n, lab = cv2.connectedComponents((vc & (docc < 20)).astype(np.uint8), 8)
xi = np.clip(Dc[:, 0].astype(int), 0, W - 1); yi = np.clip(Dc[:, 1].astype(int), 0, H - 1)
dd_ = docc[yi, xi]; lb = lab[yi, xi]
for i in range(1, n):
    reg = lab == i
    a_near = float(dens[reg & (docc < 6)].sum()) / 2500; a_mid = float(dens[reg & (docc >= 6)].sum()) / 2500
    n_near = int(((lb == i) & (dd_ < 6)).sum()); n_mid = int(((lb == i) & (dd_ >= 6)).sum())
    if a_near + a_mid < 3: continue
    ys, xs = np.nonzero(reg)
    print(i, 'box', xs.min(), ys.min(), xs.max(), ys.max(), 'exp near %.1f mid %.1f' % (a_near, a_mid), 'got', n_near, n_mid)
