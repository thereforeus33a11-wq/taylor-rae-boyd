"""body_septum.py: the body's skin_head under the septum ring takes the same change as the neutral face plate
(new plate minus the stud-free plate it replaces), and the body's septum sprite is solved again so that the dressed
body (every layer) is body.jpg as before.
usage: python3 body_septum.py --fixed ../plates_fix --new ../under/face --out ../under/face/body"""
import argparse, json, os
import numpy as np
from PIL import Image
import ulib, under_fill as uf, layer_move as lm

ap = argparse.ArgumentParser()
ap.add_argument('--fixed', required=True); ap.add_argument('--new', required=True); ap.add_argument('--out', required=True)
a = ap.parse_args()
PLATE = (720, 224)
BOX = (805, 405, 875, 465)
L = ulib.Layers()
sh = L.rgba('skin_head').astype(np.int32)
ps = L.rgba('p_septum')
pf = L.parts['p_septum']['face']
fixN = np.asarray(Image.open(os.path.join(a.fixed, 'plates', 'neutral.png')).convert('RGBA')).astype(np.int32)
newN = np.asarray(Image.open(os.path.join(a.new, 'plates', 'neutral.png')).convert('RGBA')).astype(np.int32)
h, w = fixN.shape[:2]
delta = np.zeros_like(sh[..., :3])
delta[PLATE[1]:PLATE[1] + h, PLATE[0]:PLATE[0] + w] = newN[..., :3] - fixN[..., :3]
m = np.zeros(sh.shape[:2], bool)
m[BOX[1]:BOX[3], BOX[0]:BOX[2]] = True
m &= (delta != 0).any(2) & (sh[..., 3] == 255)
sh2 = sh.copy()
sh2[m, :3] = np.clip(sh[m, :3] + delta[m], 0, 255)
sh2 = sh2.astype(np.uint8)
# the sprite: where skin_head changed under a sprite pixel that is not opaque, the smallest alpha (from its own) that
# gives the dressed pixel back
al = ps[..., 3].astype(np.float64) / 255.0
T = sh[..., :3] * (1 - al[..., None]) + ps[..., :3] * al[..., None]
need = m & (ps[..., 3] < 255)
ps2 = ps.copy()
a0 = np.where(ps[..., 3] > 0, al, 1 / 255.0)
k, F = uf.exact_alpha(T[need], sh2[need, :3].astype(np.float64), a0[need])
ps2[need, 3] = k; ps2[need, :3] = F
ax, ay = pf['neutral_anchor']; px, py = pf['pivot']
ox, oy = int(round(ax - px)), int(round(ay - py))
sw, sh_ = pf['size']
outside = need.copy(); outside[oy:oy + sh_, ox:ox + sw] = False
assert not outside.any(), 'changed pixels outside the sprite box'
spr2 = ps2[oy:oy + sh_, ox:ox + sw]
os.makedirs(os.path.join(a.out, 'face'), exist_ok=True)
rep = dict(changed_px=int(m.sum()), sprite_px_solved=int(need.sum()),
           sprite_alpha_changed=int((ps2[..., 3] != ps[..., 3]).sum()))
rep['skin_head_md5'] = ulib.save_rgba(os.path.join(a.out, '02_skin_head.png'), sh2)
p = os.path.join(a.out, 'face', 'p_septum.png')
Image.fromarray(spr2, 'RGBA').save(p, optimize=True)
rep['sprite_md5'] = ulib.md5(p)
rep['dressed_before'] = lm.dressed_check(L, {}, box=BOX)
rep['dressed_after'] = lm.dressed_check(L, {'skin_head': sh2, 'p_septum': ps2}, box=BOX)
# the ring off: skin_head (and every other built layer but the ring) against the new neutral plate
c, _ = ulib.composite(L, [n for n in L.built() if n not in ('skin_head', 'p_septum')], extra={'skin_head': (2, sh2)}, box=BOX)
nn = np.zeros_like(c); nn[:] = np.nan
pl = newN[BOX[1] - PLATE[1]:BOX[3] - PLATE[1], BOX[0] - PLATE[0]:BOX[2] - PLATE[0], :3]
d = np.abs(np.round(c) - pl)
rep['off_vs_new_plate'] = dict(mean=round(float(d.mean()), 2), max=int(d.max()))
json.dump(rep, open(os.path.join(a.out, 'body_septum.json'), 'w'), indent=1)
print(json.dumps(rep))
