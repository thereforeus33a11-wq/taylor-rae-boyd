"""under_ears.py: skin under each ear piercing (5 items), built procedurally from his own ear pixels.

usage: python3 under_ears.py --out B2/under/ears [--only p_lobe_L]
Per item writes OUT/<item>/: skin_ear_under_<x>.png (full frame RGBA), <item>.png (the piercing sprite, re-unmixed
over the new skin so the dressed body is unchanged), off.png / dressed.png crops at 1x/4x, stats.json."""
import argparse, json, os
import numpy as np
from PIL import Image
import ulib, under_fill as uf

ap = argparse.ArgumentParser()
ap.add_argument('--out', required=True)
ap.add_argument('--only', default='')
args = ap.parse_args()

ITEMS = {'p_helix_L': 'skin_ear_under_helix_L', 'p_midhoop_L': 'skin_ear_under_midhoop_L',
         'p_lobe_L': 'skin_ear_under_lobe_L', 'p_rim_R': 'skin_ear_under_rim_R', 'p_lobe_R': 'skin_ear_under_lobe_R'}
L = ulib.Layers()
for item, uname in ITEMS.items():
    if args.only and item != args.only:
        continue
    od = os.path.join(args.out, item)
    os.makedirs(od, exist_ok=True)
    Dfull = L.rgba(item)[..., 3] > 0
    box = uf.box_of(Dfull, 18, L.H, L.W)
    x0, y0, x1, y1 = box
    D = Dfull[y0:y1, x0:x1]
    low = uf.lower_names(L, [item])
    rgb_low, a_low = ulib.composite(L, low, box=box, bg=False)
    rgb, a, d, inside = uf.fill_shape(rgb_low, a_low, D)
    layer = np.zeros((L.H, L.W, 4), np.uint8)
    sub = layer[y0:y1, x0:x1]
    sub[D, :3] = np.clip(np.round(rgb[D]), 0, 255)
    sub[D, 3] = np.clip(np.round(a[D] * 255), 0, 255)
    zu = L.parts[uname]['z']
    new_items, changed = uf.reunmix(L, [item], {uname: (zu, layer)}, box)
    # dressed check over the crop, and the item-off view
    others = [n for n in L.built() if n != item]
    ext = {uname: (zu, layer), item: (L.z(item), new_items[item])}
    dressed, _ = ulib.composite(L, others, extra=ext, box=box)
    ds = ulib.diffstat(dressed, L.src[y0:y1, x0:x1])
    off, _ = ulib.composite(L, others, extra={uname: (zu, layer)}, box=box)
    ulib.save_rgba(os.path.join(od, uname + '.png'), layer)
    ulib.save_rgba(os.path.join(od, item + '.png'), new_items[item])
    big = (x0 - 60, y0 - 60, x1 + 60, y1 + 60)
    offc, _ = ulib.composite(L, others, extra={uname: (zu, layer)}, box=big)
    dc, _ = ulib.composite(L, L.built(), box=big)
    ulib.up(np.concatenate([dc, offc], 1), 2).save(os.path.join(od, 'compare_2x.png'))
    ulib.up(np.concatenate([L.src[y0:y1, x0:x1].astype(float), off], 1), 6).save(os.path.join(od, 'compare_6x.png'))
    st = dict(item=item, under=uname, box=box, D_px=int(D.sum()), new_alpha_px=int((sub[..., 3] > 0).sum()),
              item_px_reunmixed=changed, dressed_vs_jpg_crop=ds)
    json.dump(st, open(os.path.join(od, 'stats.json'), 'w'), indent=1)
    print(json.dumps(st))
