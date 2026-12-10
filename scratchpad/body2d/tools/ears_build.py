"""ears_build.py: his bare ear under each ear piercing, from one image-model edit per ear (all of that ear's pieces
taken out in the one edit), kept per piece inside that piece's own mask (grown --grow px), so each piece comes off on
its own. Inside the mask: the model's picture, colour-matched on his skin next to the piece; at the border it is
carried onto his own pixels by a gradient-domain pass (edit_in_mask.seam_poisson); the model's dark lines take the
colour of his own nearest line pixel.
usage: python3 ears_build.py --side L --model ../under/ears_edit/try1_L.png --out ../under/ears"""
import argparse, json, os
import numpy as np, cv2
from scipy import ndimage
from PIL import Image
import ulib, under_fill as uf, edit_in_mask as em, layer_move as lm

BOX = {'L': (935, 335, 1035, 465), 'R': (660, 385, 765, 485)}
PIECES = {'L': [('p_helix_L', 'skin_ear_under_helix_L'), ('p_midhoop_L', 'skin_ear_under_midhoop_L'),
                ('p_lobe_L', 'skin_ear_under_lobe_L')],
          'R': [('p_rim_R', 'skin_ear_under_rim_R'), ('p_lobe_R', 'skin_ear_under_lobe_R')]}
ap = argparse.ArgumentParser()
ap.add_argument('--side', required=True, choices=['L', 'R'])
ap.add_argument('--model', required=True); ap.add_argument('--out', required=True)
ap.add_argument('--grow', type=int, default=2)
a = ap.parse_args()
L = ulib.Layers()
box = BOX[a.side]; x0, y0, x1, y1 = box
src = L.src[y0:y1, x0:x1].astype(np.float64)
K = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
rep_all = {}
for item, uname in PIECES[a.side]:
    r = em.build(L, [item], box, a.model, grow=a.grow, feather=0.01, ring_px=8,
                 clean=dict(light_lines=False, dark_specks=12, spur=True))
    rgb, al, M = r['rgb'].copy(), r['a'].copy(), r['M']
    # line tone from his own nearest line pixel outside the mask
    lum_r = uf.luma(rgb)
    his_line = (~M) & (uf.luma(src) < 60) & (cv2.dilate(M.astype(np.uint8), K(10)) > 0)
    if his_line.any() and (M & (al > 0.99) & (lum_r < 60)).any():
        _, (iy, ix) = ndimage.distance_transform_edt(~his_line, return_indices=True)
        core = np.median(rgb[M & (al > 0.99) & (lum_r < 60)], 0)
        w = np.clip((100 - lum_r) / 60, 0, 1) * (M & (al > 0.99))
        rgb = np.clip(rgb - w[..., None] * (core - src[iy, ix]), 0, 255)
    low = uf.lower_names(L, [item])
    _, a_low = ulib.composite(L, low, box=box, bg=False)
    rgb, nb = em.seam_poisson(rgb, al, M, src, a_low, L.bg, r['matched'])
    rgb, nsp = em.final_specks(rgb, al, M, src)
    r['rep']['cleanup']['final_speck_px'] = nsp
    # piece pixels the split gave to the hair above it (dark pixels outside his ear, on or within 3 px of the piece,
    # and not the hair's own outline, i.e. 2+ px from the hair's light body): they move to the piece's own layer
    # (the dressed picture is unchanged)
    pa = L.rgba(item)[y0:y1, x0:x1, 3] > 0
    near = cv2.dilate(pa.astype(np.uint8), K(3)) > 0
    skin = L.rgba('skin_head')[y0:y1, x0:x1, 3] > 0
    over, moved = {}, {}
    for hn in ('hair_front', 'hair_strand'):
        h = L.rgba(hn)[y0:y1, x0:x1]
        hl = uf.luma(h[..., :3].astype(np.float64))
        body = cv2.dilate(((h[..., 3] > 200) & (hl > 180)).astype(np.uint8), K(1)) > 0
        mm = (h[..., 3] > 0) & (hl < 60) & ~skin & (pa | (near & ~body))
        if mm.any():
            full = np.zeros((L.H, L.W), bool); full[y0:y1, x0:x1] = mm
            hn_new, it_new, mrep = lm.move_down(L, hn, item, full, layers={item: over.get(item, L.rgba(item))})
            over[hn] = hn_new; over[item] = it_new; moved[hn] = mrep
            Image.fromarray((full * 255).astype(np.uint8)).save(os.path.join(a.out, item, 'move_%s_to_%s.png' % (hn, item)))
    lay = np.zeros((L.H, L.W, 4), np.uint8)
    s = lay[y0:y1, x0:x1]
    s[M, :3] = np.round(rgb[M]); s[M, 3] = np.round(al[M] * 255)
    od = os.path.join(a.out, item)
    md = ulib.save_rgba(os.path.join(od, uname + '.png'), lay)
    others = [n for n in L.built() if n != item and n not in over]
    ex = {n: (L.z(n), v) for n, v in over.items() if n != item}
    off, _ = ulib.composite(L, others, extra={uname: (L.z(uname), lay), **ex}, box=box)
    bare, _ = ulib.composite(L, others, extra=ex, box=box)
    for n, v in over.items():
        ulib.save_rgba(os.path.join(od, 'moved', L.parts[n]['file']), v)
    if over:
        r['rep']['moved'] = moved
        r['rep']['dressed_full_frame'] = lm.dressed_check(L, over)
    ulib.up(np.concatenate([src, off, bare], 1), 4).save(os.path.join(od, 'compare_4x.png'))
    np.save(os.path.join(od, 'off_crop.npy'), off)
    r['rep'].update(md5=md, box=box, under=uname, seam_border_px=nb, model=os.path.basename(a.model))
    json.dump(r['rep'], open(os.path.join(od, 'build.json'), 'w'), indent=1)
    rep_all[item] = {k: r['rep'][k] for k in ('cleanup', 'ecc', 'gains', 'offsets', 'mask_px', 'kept_area_mean_abs', 'md5', 'seam_border_px', 'moved', 'dressed_full_frame') if k in r['rep']}
print(json.dumps(rep_all))
