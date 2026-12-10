"""Measurements for the round-2 review items (herleft bare + clothed)."""
import json, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/defs/tools')
import deflib as dl
T = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
H = T + '/fix16/defs/herleft'
out = {}
for k in ('bare', 'clothed'):
    base = dl.load_rgb(f'{T}/fix14/herleft/{k}_v14.png').astype(float)
    comp = dl.load_rgb(f'{H}/{k}_v16defs.png').astype(float)
    ink = np.array(Image.open(f'{H}/r2/out/r2_{k}_defs_ink.png')).astype(float)
    labB = dl.srgb_to_lab(base); labC = dl.srgb_to_lab(comp)
    LB = dl.luma(base); LC = dl.luma(comp)
    S = json.load(open(f'{H}/{k}_strokes.json'))
    items = {it['name']: it for it in S['items']}
    r = {}

    def depth(name, ys=None):
        it = items[name]
        C, s = dl.curve_points(it)
        res = []
        for j in range(0, len(C), max(1, len(C) // 12)):
            x, y = C[j]
            if ys and not (ys[0] <= y <= ys[1]):
                continue
            xi, yi = int(round(x)), int(round(y))
            win = (slice(yi - 1, yi + 2), slice(xi - 1, xi + 2))
            dL = (labB[..., 0][win] - labC[..., 0][win]).max()
            dY = (LB[win] - LC[win]).max()
            res.append((round(float(y)), round(float(dL), 1), round(float(dY), 1)))
        return res
    r['patellar_front_depth (y, dL*, dluma)'] = depth('knee_patellar_front')
    r['patellar_back_depth'] = depth('knee_patellar_back')
    r['tendon_tick_depth'] = depth('knee_back_tendon_tick')
    r['crease_depth_bend_y1662+'] = depth('knee_back_crease', (1660, 1693))
    # costal: alpha along the line from the ink layer (max alpha in a 3x3 window at centreline points)
    it = items['costal_margin']; C, s = dl.curve_points(it)
    al = []
    for j in range(0, len(C), 40):
        x, y = C[j]; xi, yi = int(round(x)), int(round(y))
        al.append((round(float(y)), round(float(ink[yi - 1:yi + 2, xi - 1:xi + 2, 3].max()) / 255, 3)))
    pk = max(a for _, a in al if 700 < _ < 840)
    thin = [a for y, a in al if 760 <= y <= 780]
    r['costal_alpha_peak'] = pk
    r['costal_alpha_y760_780_min_over_peak'] = round(min(thin) / pk, 3)
    r['costal_alpha_profile'] = al[::3]
    # rib start: distance from the first inked pixel to the rim band inner edge (rim-coloured pixel nearest)
    b = base
    rim = ((b[..., 0] - b[..., 2]) < 35) & (b.mean(-1) > 140)
    dist_rim = ndi.distance_transform_edt(~rim)
    inkm = ink[..., 3] > 2
    for name in ('costal_margin', 'knee_patellar_front', 'knee_back_tendon_tick', 'gastrocnemius_edge'):
        it = items[name]; C, s = dl.curve_points(it)
        x0, y0, x1, y1 = int(C[:, 0].min()) - 3, int(C[:, 1].min()) - 3, int(C[:, 0].max()) + 4, int(C[:, 1].max()) + 4
        m = np.zeros_like(inkm); m[y0:y1, x0:x1] = inkm[y0:y1, x0:x1]
        r[f'{name}_min_dist_to_rim_px'] = round(float(dist_rim[m].min()), 1) if m.any() else None
    # front vs back patellar accent distance
    Cf, _ = dl.curve_points(items['knee_patellar_front']); Cb, _ = dl.curve_points(items['knee_patellar_back'])
    d = np.sqrt(((Cf[:, None, :] - Cb[None, :, :]) ** 2).sum(-1))
    r['patellar_front_to_back_min_centreline_dist_px'] = round(float(d.min()), 1)
    # rim AA pixels under the notch (review nit): changed?
    box = (slice(1297, 1306), slice(960, 968))
    r['notch_rim_AA_box_x960-967_y1297-1305_changed_px'] = int(np.any(comp[box] != base[box], axis=-1).sum())
    rimAA = (np.abs(b[..., 0] - b[..., 2]) < 65) & (dist_rim < 4)
    ch = np.any(comp != base, axis=-1)
    light = dl.load_mask(f'{H}/{k}_defs_light_mask.png')
    r['rim_or_rimAA_px_changed_by_dark_layer'] = int((ch & ~light & (rim | ((b[..., 0] - b[..., 2]) < 65) & (dist_rim <= 3))).sum())
    r['speck_921_1284_changed'] = bool(ch[1284, 921] or ch[1284, 922])
    lay = np.array(Image.open(f'{H}/{k}_defs_mask.png')) > 0
    lab, n = ndi.label(lay, structure=np.ones((3, 3)))
    sz = ndi.sum(np.ones(lay.shape), lab, np.arange(1, n + 1))
    r['change_components_lt_10px'] = int((sz < 10).sum())
    r['change_components'] = int(n)
    out[k] = r
json.dump(out, open(f'{H}/r2/out/r2_measure.json', 'w'), indent=1)
print(json.dumps(out, indent=1))
