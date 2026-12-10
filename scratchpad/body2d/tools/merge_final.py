"""merge_final.py: one set of changed layer files from every underlayer build (each build changed his layers on its
own, from the same split), the new underlayer files beside them, and the full-frame dressed check of the merged set
(every built layer, jeans_ankles_R/_L drawn under the boots as the jeans item does) against body.jpg.

A changed layer takes each build's version at the pixels that build changed; two builds that change the same pixel
of the same layer differently are listed as conflicts (none is resolved silently).
usage: python3 merge_final.py --out ../under/final"""
import argparse, json, os
import numpy as np
from PIL import Image
import ulib, layer_move as lm

ap = argparse.ArgumentParser()
ap.add_argument('--out', required=True)
a = ap.parse_args()
B2 = ulib.B2
U = os.path.join(B2, 'under')
L = ulib.Layers()
CHANGED = {   # layer -> [(build, file)]
    'hair_front': [('neck_under', 'neck_under/moved/49_hair_front.png'), ('ears p_lobe_L', 'ears/p_lobe_L/moved/49_hair_front.png')],
    'choker': [('neck_under', 'neck_under/moved/40_choker.png')],
    'p_lobe_L': [('ears p_lobe_L', 'ears/p_lobe_L/moved/43_p_lobe_L.png')],
    'hair_strand': [('ears p_lobe_L', 'ears/p_lobe_L/moved/50_hair_strand.png')],
    'jeans': [('navel', 'navel/moved/26_jeans.png')],
    'p_navel_skull': [('navel', 'navel/moved/46_p_navel_skull.png')],
    'boots_R': [('feet_R', 'feet_R/reunmixed/boots_R.png')],
    'boots_L': [('feet_L', 'feet_L/reunmixed/boots_L.png')],
    'skin_head': [('face septum (body)', 'face/body/02_skin_head.png')],
}
UNDER = {   # slot part -> file
    'skin_neck_under': 'neck_under/skin_neck_under.png',
    'skin_hands_under_R': 'hands_R/t2/skin_hands_under_R.png',
    'skin_hands_under_L': 'hands_L/t2/skin_hands_under_L.png',
    'skin_tips_R': 'nails/R/skin_tips_R.png',
    'skin_tips_L': 'nails/L/skin_tips_L.png',
    'skin_navel_under': 'navel/skin_navel_under.png',
    'skin_feet_R': 'feet_R/skin_feet_R.png',
    'skin_feet_L': 'feet_L/skin_feet_L.png',
    'socks_R': 'feet_R/socks_R.png',
    'socks_L': 'feet_L/socks_L.png',
    'jeans_ankles_R': 'feet_R/jeans_ankles_R.png',
    'jeans_ankles_L': 'feet_L/jeans_ankles_L.png',
    'skin_ear_under_helix_L': 'ears/p_helix_L/skin_ear_under_helix_L.png',
    'skin_ear_under_midhoop_L': 'ears/p_midhoop_L/skin_ear_under_midhoop_L.png',
    'skin_ear_under_lobe_L': 'ears/p_lobe_L/skin_ear_under_lobe_L.png',
    'skin_ear_under_rim_R': 'ears/p_rim_R/skin_ear_under_rim_R.png',
    'skin_ear_under_lobe_R': 'ears/p_lobe_R/skin_ear_under_lobe_R.png',
}
rep = dict(changed={}, under={}, conflicts={})
merged = {}
os.makedirs(os.path.join(a.out, 'layers'), exist_ok=True)
for name, vers in CHANGED.items():
    base = L.rgba(name).copy()
    out = base.copy(); claim = np.zeros(base.shape[:2], bool); conf = 0
    for build, f in vers:
        v = np.asarray(Image.open(os.path.join(U, f)).convert('RGBA'))
        d = (v != base).any(2)
        conf += int((d & claim & (v != out).any(2)).sum())
        out[d] = v[d]; claim |= d
    merged[name] = out
    p = os.path.join(a.out, 'layers', L.parts[name]['file'])
    rep['changed'][name] = dict(builds=[b for b, _ in vers], changed_px=int(claim.sum()), md5=ulib.save_rgba(p, out),
                                was=L.parts[name]['md5'])
    if conf:
        rep['conflicts'][name] = conf
# the body's septum sprite (a face sprite part): full frame at its neutral place
pf = L.parts['p_septum']['face']
spr = np.asarray(Image.open(os.path.join(U, 'face/body/face/p_septum.png')).convert('RGBA'))
ax, ay = pf['neutral_anchor']; px, py = pf['pivot']
ox, oy = int(round(ax - px)), int(round(ay - py))
full = np.zeros((L.H, L.W, 4), np.uint8); full[oy:oy + spr.shape[0], ox:ox + spr.shape[1]] = spr
merged['p_septum'] = full
os.makedirs(os.path.join(a.out, 'layers', 'face'), exist_ok=True)
Image.fromarray(spr, 'RGBA').save(os.path.join(a.out, 'layers', 'face', 'p_septum.png'), optimize=True)
rep['changed']['p_septum'] = dict(builds=['face septum (body)'], md5=ulib.md5(os.path.join(a.out, 'layers', 'face', 'p_septum.png')),
                                  was=pf['md5'], note='face sprite file layers/face/p_septum.png; size and pivot unchanged')
for name, f in UNDER.items():
    p = os.path.join(U, f)
    rep['under'][name] = dict(file=f, md5=ulib.md5(p), z=L.z(name))
# full-frame dressed check: the merged set, jeans_ankles under the boots (the jeans item draws them)
ja = {n: (L.z(n), np.asarray(Image.open(os.path.join(U, UNDER[n])).convert('RGBA'))) for n in ('jeans_ankles_R', 'jeans_ankles_L')}
names = [n for n in L.built() if n not in merged]
extra = {n: (L.z(n), v) for n, v in merged.items()}
extra.update(ja)
c, _ = ulib.composite(L, names, extra=extra)
g = ulib.gpu_composite(L, names, extra=extra)
rep['dressed_full_frame'] = dict(float=ulib.diffstat(c, L.src), gpu=ulib.diffstat(g, L.src))
c0, _ = ulib.composite(L, L.built())
rep['dressed_full_frame_before'] = ulib.diffstat(c0, L.src)
json.dump(rep, open(os.path.join(a.out, 'merge.json'), 'w'), indent=1)
print(json.dumps({k: rep[k] for k in ('conflicts', 'dressed_full_frame', 'dressed_full_frame_before')}))
print({k: v['changed_px'] for k, v in rep['changed'].items() if 'changed_px' in v})
