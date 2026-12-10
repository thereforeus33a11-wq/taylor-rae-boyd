"""neck_build.py: his bare neck under the choker (one image-model edit, kept inside the choker mask plus the band of
the choker's own cast shadow on his neck, found where the edit changed his skin within --shadow px under the band).

Also:
- the old cast-shadow edge: where the edit left a faint line along it in the now-lit skin, the line is replaced by
  the local median;
- choker pixels the split gave to hair_front (the choker's top-left corner outline, and the 1-2 px light rim between
  the choker and his hair) move to the choker layer (layer_move.move_down; the dressed picture is unchanged).
usage: python3 neck_build.py --model ../under/neck_under/try1.png --out ../under/neck_under"""
import argparse, json, os
import numpy as np, cv2
from scipy import ndimage
import ulib, under_fill as uf, edit_in_mask as em, layer_move as lm
ap = argparse.ArgumentParser()
ap.add_argument('--model', required=True); ap.add_argument('--out', required=True)
ap.add_argument('--grow', type=int, default=3); ap.add_argument('--shadow', type=int, default=45)
ap.add_argument('--thr', type=float, default=12); ap.add_argument('--rim', type=float, default=8)
a = ap.parse_args()
L = ulib.Layers()
box = (730, 430, 970, 620); x0, y0, x1, y1 = box
item = 'choker'; uname = 'skin_neck_under'
ch_a = L.rgba(item)[y0:y1, x0:x1, 3]
ch = ch_a > 0
src = L.src[y0:y1, x0:x1].astype(np.float64)
mov = em.load_model(a.model, box)
K = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
# the choker's cast-shadow band: pixels below the band (and within --shadow px of it) that the edit lightened
below = np.zeros_like(ch)
ys, xs = np.nonzero(ch)
for x in np.unique(xs):
    yb = ys[xs == x].max()
    below[yb + 1:yb + 1 + a.shadow, x] = True
# skin pixels of the neck layers only (not hair, not tee)
neck = (L.rgba('skin_neck')[y0:y1, x0:x1, 3] > 0) | (L.rgba('skin_head')[y0:y1, x0:x1, 3] > 0) | (L.rgba('skin_upper')[y0:y1, x0:x1, 3] > 0)
over = np.zeros_like(ch)
for n in ('hair_front', 'hair_strand', 'tee'):
    over |= L.rgba(n)[y0:y1, x0:x1, 3] > 0
lighter = (uf.luma(mov) - uf.luma(src)) > a.thr
# only the old shadow itself (luma < 140, plus 2 px of its soft edge): his own lines in the lit skin below it stay
dark0 = cv2.dilate((below & neck & (uf.luma(src) < 140)).astype(np.uint8), K(2)) > 0
shadow = below & neck & ~over & lighter & dark0
shadow = cv2.morphologyEx(shadow.astype(np.uint8), cv2.MORPH_CLOSE, K(2)) > 0
shadow = (cv2.dilate(shadow.astype(np.uint8), K(1)) > 0) & below & neck & ~over & dark0
r = em.build(L, [item], box, a.model, grow=a.grow, feather=0.01, extra_mask=shadow, clean=dict(light_lines=True, dark_specks=30))
rgb, al, M = r['rgb'].copy(), r['a'].copy(), r['M']

# --- line tone: the model's contour lines are a little lighter than his; its dark pixels take the colour of his own
# nearest line pixel outside the mask, weighted by how dark they are
lum_r = uf.luma(rgb)
his_line = (~M) & (uf.luma(src) < 45) & (cv2.dilate(M.astype(np.uint8), K(12)) > 0)
_, (iy, ix) = ndimage.distance_transform_edt(~his_line, return_indices=True)
model_core = np.median(rgb[M & (al > 0.99) & (lum_r < 45)], 0)
w = np.clip((90 - lum_r) / 60, 0, 1) * (M & (al > 0.99))
rgb = np.clip(rgb - w[..., None] * (model_core - src[iy, ix]), 0, 255)
r['rep']['cleanup']['line_px'] = int((w > 0).sum())

# --- seams: the model's own picture inside the mask (no feather blend), carried onto his own pixels at the border by
# a gradient-domain pass (the model's colour match is set on his lit skin, so its shadows sit a few levels off his)
low = uf.lower_names(L, [item])
_, a_low = ulib.composite(L, low, box=box, bg=False)
rgb, nb = em.seam_poisson(rgb, al, M, src, a_low, L.bg, r['matched'])
r['rep']['cleanup']['seam_border_px'] = nb

# --- the old cast-shadow edge: a faint line (darker, with light flecks) the edit left along it, in skin that is now lit
Ls = uf.luma(src)
S0 = below & neck & ~over & (Ls < 160)
edge0 = (cv2.dilate(S0.astype(np.uint8), K(1)) > 0) & ~(cv2.erode(S0.astype(np.uint8), K(1)) > 0)
near = (cv2.dilate(edge0.astype(np.uint8), K(2)) > 0) & shadow & (al > 0.99)
filled = np.where((al > 0.5)[..., None], rgb, src)
med = cv2.medianBlur(np.clip(filled, 0, 255).astype(np.uint8), 9).astype(np.float64)
lit = uf.luma(med) > 175
trace = near & lit & (np.abs(uf.luma(rgb) - uf.luma(med)) > 4)
trace = (cv2.dilate(trace.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0) & near & lit
rgb = np.where(trace[..., None], med, rgb)
r['rep']['cleanup']['shadow_edge_trace_px'] = int(trace.sum())

# --- choker pixels the split gave to hair_front
hf = L.rgba('hair_front')[y0:y1, x0:x1]
hf_on = hf[..., 3] > 0
d_ch = cv2.distanceTransform((ch_a <= 127).astype(np.uint8), cv2.DIST_L2, 5)
hl = uf.luma(hf[..., :3].astype(np.float64))
ref = hf_on & (d_ch >= 3) & (d_ch <= 8) & (hf[..., 3] == 255)
num = ndimage.uniform_filter(np.where(ref, hl, 0.0), 9)
den = ndimage.uniform_filter(ref.astype(np.float64), 9)
hmean = num / np.maximum(den, 1e-6)
rim = hf_on & (d_ch <= 2.5) & (den > 0.05) & (hl > hmean + a.rim)
corner = np.zeros_like(ch)
corner[78, 68:75] = True               # the choker's top-left corner outline (box row 78 cols 68-74, rows 79-81
corner[79:82, 68:79] = True            # cols 68-78); his neck contour at row 78 cols 75-76 stays in hair_front
corner &= hf_on
mv = np.zeros((L.H, L.W), bool)
mv[y0:y1, x0:x1] = rim | corner
hf_new, ch_new, mrep = lm.move_down(L, 'hair_front', item, mv)
mrep.update(rim_px=int(rim.sum()), corner_px=int(corner.sum()))
# the under layer covers every moved pixel (they are hair beside his neck or background: the edit's own pixels)
mvb = mv[y0:y1, x0:x1] & ~(al > 0.99)
mrep['moved_not_covered_px'] = int(mvb.sum())
if mvb.any():   # fill from the nearest covered pixel of the new layer
    _, (iy, ix) = ndimage.distance_transform_edt(~(al > 0.99), return_indices=True)
    rgb[mvb] = rgb[iy[mvb], ix[mvb]]
    al[mvb] = 1.0
    M = M | mvb

lay = np.zeros((L.H, L.W, 4), np.uint8)
s = lay[y0:y1, x0:x1]
s[M, :3] = np.round(rgb[M])
s[M, 3] = np.round(al[M] * 255)
md = ulib.save_rgba(os.path.join(a.out, uname + '.png'), lay)
mdir = os.path.join(a.out, 'moved')
os.makedirs(mdir, exist_ok=True)
from PIL import Image
Image.fromarray((mv * 255).astype(np.uint8)).save(os.path.join(a.out, 'move_hair_front_to_choker.png'))
md_hf = ulib.save_rgba(os.path.join(mdir, L.parts['hair_front']['file']), hf_new)
md_ch = ulib.save_rgba(os.path.join(mdir, L.parts[item]['file']), ch_new)
ov = {'hair_front': hf_new, item: ch_new}
zu = L.parts[uname]['z']
others = [n for n in L.built() if n not in (item, 'hair_front')]
off, _ = ulib.composite(L, others, extra={uname: (zu, lay), 'hair_front': (L.z('hair_front'), hf_new)}, box=box)
dres, _ = ulib.composite(L, [n for n in L.built() if n not in ov], extra={n: (L.z(n), v) for n, v in ov.items()}, box=box)
ulib.up(np.concatenate([dres, off], 1), 3).save(os.path.join(a.out, 'compare_3x.png'))
ulib.up(np.concatenate([dres, off], 1), 1).save(os.path.join(a.out, 'compare_1x.png'))
mvis = src.copy(); mvis[M] = mvis[M] * 0.5 + np.array([0, 255, 0]) * 0.5
mvis[mv[y0:y1, x0:x1]] = [255, 0, 255]
mvis[trace] = [0, 128, 255]
ulib.up(mvis, 3).save(os.path.join(a.out, 'mask_3x.png'))
np.save(os.path.join(a.out, 'off_crop.npy'), off)
r['rep'].update(md5=md, box=box, under=uname, shadow_px=int(shadow.sum()), moved=mrep,
                moved_layers={'hair_front': md_hf, item: md_ch},
                dressed_full_frame=lm.dressed_check(L, ov))
json.dump(r['rep'], open(os.path.join(a.out, 'build.json'), 'w'), indent=1)
print(json.dumps(r['rep']))
