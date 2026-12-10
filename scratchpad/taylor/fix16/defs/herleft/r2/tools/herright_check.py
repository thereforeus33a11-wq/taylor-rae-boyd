"""Render the herleft r2 master set mirrored onto the herright v14 bases (into herleft/r2/herright_check/, never
into herright's own folder) and compare with the herleft layers mirrored: one master set for both profiles
(review r1 D5). Prints per-kind: layer alpha differences, composite differences on skin."""
import json, os, subprocess, sys
import numpy as np
from PIL import Image
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/defs/tools')
import deflib as dl

T = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
TOOLS = T + '/fix16/defs/tools'
H = T + '/fix16/defs/herleft'
R2 = H + '/r2'
HC = R2 + '/herright_check'
os.makedirs(HC + '/clip', exist_ok=True)
os.makedirs(HC + '/out', exist_ok=True)
flip = lambda a: a[:, ::-1].copy()
# hand mask, light-layer clip boxes: herleft masks mirrored (x' = 1663 - x is a plain left-right flip of a
# 1664-wide image)
for nm in ('hand_both_dil4',):
    m = dl.load_mask(f'{H}/clip/{nm}.png')
    dl.save_mask(f'{HC}/clip/{nm}.png', flip(m))
for nm in ('light_rim_box', 'light_tuft_box', 'light_union', 'speck_exclude'):
    dl.save_mask(f'{HC}/clip/{nm}.png', flip(dl.load_mask(f'{R2}/clip/{nm}.png')))
hr_bare = dl.load_rgb(f'{T}/fix14/herright/bare_v14.png')
fm = dl.figure_masks(hr_bare)
dl.save_mask(f'{HC}/clip/light_tuft_offskin.png', dl.load_mask(f'{HC}/clip/light_tuft_box.png') & ~fm['skin'])
r = subprocess.run(f'python3 {R2}/tools/mkclip_r2.py {HC}/clip --view herright --hand {HC}/clip/hand_both_dil4.png '
                   f'--light-mask {HC}/clip/light_union.png --exclude {HC}/clip/speck_exclude.png',
                   shell=True, capture_output=True, text=True)
print('herright clips', r.stdout.strip()[:300], r.stderr[-500:])
res = {}
for k in ('bare', 'clothed'):
    for layer, js in (('defs', f'{R2}/mirror_for_herright_{k}_strokes.json'),
                      ('light', f'{R2}/mirror_for_herright_{k}_light_strokes.json')):
        rr = subprocess.run(f'python3 {TOOLS}/defline.py --base {T}/fix14/herright/{k}_v14.png --strokes {js} '
                            f'--out {HC}/out/hr_{k}_{layer} --view herright --kind {k} --quiet',
                            shell=True, capture_output=True, text=True)
        if rr.returncode:
            print(rr.stdout[-800:], rr.stderr[-800:])
    hl_base = dl.load_rgb(f'{T}/fix14/herleft/{k}_v14.png')
    hr_base = dl.load_rgb(f'{T}/fix14/herright/{k}_v14.png')
    hl = np.array(Image.open(f'{H}/{k}_defs_layer_with_light.png'))
    hrd = np.array(Image.open(f'{HC}/out/hr_{k}_defs_layer.png'))
    hrl = np.array(Image.open(f'{HC}/out/hr_{k}_light_layer.png'))
    hr = hrd.copy(); on = hrl[..., 3] > 0; hr[on] = hrl[on]
    hrf = flip(hr)
    final_hr = dl.composite_layer(hr_base, hr)
    Image.fromarray(final_hr).save(f'{HC}/out/hr_{k}_v16defs_from_herleft_master.png')
    a1, a2 = hl[..., 3].astype(int), hrf[..., 3].astype(int)
    base_same = np.all(hl_base == flip(hr_base), axis=-1)
    hl_final = dl.load_rgb(f'{H}/{k}_v16defs.png')
    comp_diff = np.any(hl_final != flip(final_hr), axis=-1)
    skin = dl.figure_masks(hl_base)['skin']
    res[k] = dict(
        layer_px_herleft=int((a1 > 0).sum()), layer_px_herright_mirrored=int((a2 > 0).sum()),
        alpha_differs_px=int((a1 != a2).sum()), alpha_max_abs_diff=int(np.abs(a1 - a2).max()),
        alpha_differs_by_more_than_8=int((np.abs(a1 - a2) > 8).sum()),
        bases_mirror_identical_px_in_layer=int((base_same & ((a1 > 0) | (a2 > 0))).sum()),
        composite_differs_on_skin_where_bases_mirror_identical=int((comp_diff & base_same & skin).sum()),
        composite_differs_on_skin_anywhere=int((comp_diff & skin).sum()))
with open(f'{HC}/herright_check.json', 'w') as f:
    json.dump(res, f, indent=1)
print(json.dumps(res, indent=1))
