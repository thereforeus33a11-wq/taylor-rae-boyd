"""Write the candidates (cand/), their 1x/2x crops, the pick (now_B.png) and its patch (patch_B.png).
The pick is rebuilt FROM the 8-bit patch, so applying patch_B.png to final_E2_MB reproduces now_B.png exactly."""
import shutil, json, os
from common import *
from PIL import ImageDraw

CAND = {  # name: (work file, route, description)
    'W_qwen': ('Wq107', 'W', 'qwen first-pass edit, align+fit+T5 scale, local bust scale 1.0727 about the bust centre (dy -2 S px)'),
    'W_grok': ('Wg102', 'W', 'grok first-pass edit, align+fit+T5 scale, tone-matched, local bust scale 1.018 (dy +5 S px)'),
    'V_venice': ('V100', 'V', 'Venice grok-imagine edit of the torso crop, aligned back, chest layered in at native size'),
    'H1_venice_scaled': ('V095', 'hybrid', "Venice edit's breasts and fabric + route W's measured local scale 0.952 about the bust centre to 51489's width"),
}
PICK = 'H1_venice_scaled'
os.makedirs(CR + 'cand/crops', exist_ok=True)
E8 = np.asarray(Image.open(E2MB).convert('RGB'))
for name, (w, route, desc) in CAND.items():
    shutil.copyfile(CR + 'work/%s.png' % w, CR + 'cand/%s.png' % name)
    a = Image.open(CR + 'cand/%s.png' % name).convert('RGB')
    a.crop((560, 480, 1340, 1180)).save(CR + 'cand/crops/%s_1x.png' % name)
    a.crop((660, 620, 1240, 1000)).resize((1160, 760), Image.LANCZOS).save(CR + 'cand/crops/%s_2x.png' % name)
Image.fromarray(E8).crop((560, 480, 1340, 1180)).save(CR + 'cand/crops/final_E2_MB_1x.png')
Image.fromarray(E8).crop((660, 620, 1240, 1000)).resize((1160, 760), Image.LANCZOS).save(CR + 'cand/crops/final_E2_MB_2x.png')
json.dump({k: dict(file='cand/%s.png' % k, route=v[1], built_from='work/%s.png' % v[0], how=v[2]) for k, v in CAND.items()},
          open(CR + 'cand/candidates.json', 'w'), indent=1)

# ---- the pick: patch = (layer RGB, alpha = 8-bit soft mask); now_B = patch applied to final_E2_MB
w = CAND[PICK][0]
M = np.load(CR + 'work/%s_mask.npy' % w)
a8 = np.clip(np.round(M * 255), 0, 255).astype(np.uint8)
a8[~np.load(CR + 'work/tee_mask.npy')] = 0     # strictly inside the tee fabric (drops 32 px of alpha <= 3 at the armpit folds)
pick = np.asarray(Image.open(CR + 'work/%s.png' % w).convert('RGB')).astype(np.float32)
lay = np.asarray(Image.open(CR + 'work/%s_layer.png' % w).convert('RGB')).copy()   # the layer before compositing
lay[a8 == 0] = 0
patch = np.dstack([lay, a8])
Image.fromarray(patch, 'RGBA').save(CR + 'patch_B.png')

def apply_patch(base8, patch_rgba, oy=0):
    out = base8.astype(np.float32).copy()
    al = patch_rgba[..., 3].astype(np.float32) / 255.0
    rgb = patch_rgba[..., :3].astype(np.float32)
    h = patch_rgba.shape[0]
    reg = out[oy:oy + h]
    reg[:] = reg * (1 - al[..., None]) + rgb * al[..., None]
    res = np.clip(np.round(out), 0, 255).astype(np.uint8)
    keep = np.zeros(base8.shape[:2], bool); keep[oy:oy + h] = patch_rgba[..., 3] == 0
    res[keep] = base8[keep]
    return res

P = np.asarray(Image.open(CR + 'patch_B.png'))
nowB = apply_patch(E8, P)
Image.fromarray(nowB).save(CR + 'now_B.png')
# checks
outside = P[..., 3] == 0
d = np.abs(nowB.astype(int) - E8.astype(int)).max(2)
ys, xs = np.where(d > 0)
ay, ax = np.where(P[..., 3] > 0)
dp = np.abs(nowB.astype(int) - pick.astype(int)).max(2)
rep = dict(pick=PICK, outside_patch_identical=bool((nowB[outside] == E8[outside]).all()),
           changed_px=int((d > 0).sum()), changed_bbox_xyxy=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())],
           patch_alpha_px=int((P[..., 3] > 0).sum()), patch_alpha_full_px=int((P[..., 3] == 255).sum()),
           patch_bbox_xyxy=[int(ax.min()), int(ay.min()), int(ax.max()), int(ay.max())],
           max_diff_vs_float_composite=int(dp.max()), px_diff_vs_float_composite=int((dp > 0).sum()))
json.dump(rep, open(CR + 'work/finalize_check.json', 'w'), indent=1)
print(json.dumps(rep))
