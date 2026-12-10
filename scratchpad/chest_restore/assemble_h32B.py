#!/usr/bin/env python3
"""Apply the chest patch (patch_B.png, final_E2_MB coordinates, RGBA, alpha = changed region with its soft edge)
to a head-sweep canvas (default new_body/head_sweep/h32.png: 1936x3111 = final_E2_MB with a 208 px black top margin
and a bigger head; below the neck it is final_E2_MB offset by the margin) and write chest_restore/h32_B.png.

usage: python3 assemble_h32B.py [--src HEAD_SWEEP.png] [--out OUT.png] [--margin 208]
The same patch fits any head-sweep variant (h08..hog, now.png): their bodies below source row 544 are identical.
Checks (refuses to write on failure):
  1. every pixel under the patch (alpha > 0), and a 12 px ring around it, equals final_E2_MB at (y - margin);
  2. after applying, every pixel outside the patch region is byte-identical to the source canvas.
"""
import argparse, json, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/'
ap = argparse.ArgumentParser()
ap.add_argument('--src', default=S + 'new_body/head_sweep/h32.png')
ap.add_argument('--out', default=S + 'chest_restore/h32_B.png')
ap.add_argument('--margin', type=int, default=208)
ap.add_argument('--patch', default=S + 'chest_restore/patch_B.png')
ap.add_argument('--e2mb', default=S + 'new_body/detail/mouth/final_E2_MB.png')
a = ap.parse_args()

src = np.asarray(Image.open(a.src).convert('RGB'))
P = np.asarray(Image.open(a.patch))
E = np.asarray(Image.open(a.e2mb).convert('RGB'))
assert P.shape[:2] == E.shape[:2] and P.shape[2] == 4, 'patch must be RGBA in final_E2_MB coordinates'
oy = a.margin
H, W = P.shape[:2]
assert src.shape[1] == W and src.shape[0] >= oy + H, 'canvas does not fit the patch at this margin'

alpha = P[..., 3]
region = alpha > 0
ring = ndi.binary_dilation(region, iterations=12)
base = src[oy:oy + H]
mism = (base[ring] != E[ring]).any(1)
if mism.any():
    sys.exit('REFUSED: %d px under/around the patch differ between %s (offset %d) and final_E2_MB' % (int(mism.sum()), a.src, oy))

al = alpha.astype(np.float32)[..., None] / 255.0
comp = np.clip(np.round(base.astype(np.float32) * (1 - al) + P[..., :3].astype(np.float32) * al), 0, 255).astype(np.uint8)
comp[~region] = base[~region]
out = src.copy()
out[oy:oy + H] = comp

full_region = np.zeros(src.shape[:2], bool); full_region[oy:oy + H] = region
same_outside = bool((out[~full_region] == src[~full_region]).all())
if not same_outside:
    sys.exit('REFUSED: pixels outside the patch changed')
Image.fromarray(out).save(a.out)
d = (out != src).any(2); ys, xs = np.where(d)
rep = dict(src=a.src, out=a.out, margin=oy, canvas=[int(src.shape[1]), int(src.shape[0])],
           base_under_patch_equals_final_E2_MB=True, outside_patch_identical_to_src=same_outside,
           changed_px=int(d.sum()), changed_bbox_xyxy=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())] if len(xs) else None)
print(json.dumps(rep))
