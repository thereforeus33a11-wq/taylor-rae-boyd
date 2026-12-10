"""gate_pockets.py: hole and halo numbers for every item-off picture (uses the merged set in under/final).
  pockets: 4-connected regions of flat background (within 3 levels) that do not reach the edge of the item's zone,
           touch the item's footprint, and were not background in the dressed picture; count, total px, largest
  fringe: pixels of the item-off picture 1.5-6 px outside every drawn layer (alpha > 127) and inside the footprint
          that differ from the background by more than 3 levels (a halo left behind)
writes under/final/pockets.json
usage: python3 gate_pockets.py --out ../under [--only nails/R nails/L]"""
import argparse, json, os
import numpy as np, cv2
from PIL import Image
import ulib
ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); ap.add_argument('--only', nargs='*'); a = ap.parse_args()
U = a.out; F = os.path.join(U, 'final')
L = ulib.Layers()
mj = json.load(open(os.path.join(F, 'merge.json')))
merged = {n: np.asarray(Image.open(os.path.join(F, 'layers', L.parts[n]['file'])).convert('RGBA')) for n in mj['changed'] if n != 'p_septum'}
under = {n: np.asarray(Image.open(os.path.join(U, v['file'])).convert('RGBA')) for n, v in mj['under'].items()}
ITEMS = [('ears/p_helix_L', ['p_helix_L'], ['skin_ear_under_helix_L'], (975, 335, 1030, 395)),
         ('ears/p_midhoop_L', ['p_midhoop_L'], ['skin_ear_under_midhoop_L'], (970, 360, 1030, 420)),
         ('ears/p_lobe_L', ['p_lobe_L'], ['skin_ear_under_lobe_L'], (935, 400, 995, 465)),
         ('ears/p_rim_R', ['p_rim_R'], ['skin_ear_under_rim_R'], (660, 385, 720, 445)),
         ('ears/p_lobe_R', ['p_lobe_R'], ['skin_ear_under_lobe_R'], (700, 420, 770, 480)),
         ('navel', ['p_navel_skull'], ['skin_navel_under'], (785, 940, 895, 1025)),
         ('nails/R', ['nails_R'], ['skin_tips_R'], (210, 1130, 345, 1300)),
         ('nails/L', ['nails_L'], ['skin_tips_L'], (1328, 1130, 1462, 1300)),
         ('neck_under', ['choker'], ['skin_neck_under'], (770, 470, 925, 570)),
         ('hands_R', ['gloves_R'], ['skin_hands_under_R'], (250, 1050, 460, 1300)),
         ('hands_L', ['gloves_L'], ['skin_hands_under_L'], (1210, 1050, 1420, 1300)),
         ('feet_R/boot_off', ['boots_R'], ['socks_R'], (440, 1950, 730, 2496)),
         ('feet_R/sock_off', ['boots_R'], ['skin_feet_R'], (440, 1950, 730, 2496)),
         ('feet_L/boot_off', ['boots_L'], ['socks_L'], (935, 1950, 1220, 2496)),
         ('feet_L/sock_off', ['boots_L'], ['skin_feet_L'], (935, 1950, 1220, 2496))]


if a.only:
    ITEMS = [t for t in ITEMS if t[0] in a.only]


def lay(n):
    return under[n] if n in under else (merged[n] if n in merged else L.rgba(n))


def compose(off, on, box):
    names = [n for n in L.built() if n not in merged and n not in off and n != 'p_septum']
    extra = {n: (L.z(n), v) for n, v in merged.items() if n not in off}
    for n in ['jeans_ankles_R', 'jeans_ankles_L'] + on:
        extra[n] = (L.z(n), under[n])
    return ulib.composite(L, names, extra=extra, box=box)


res = {}
for folder, off, on, box in ITEMS:
    x0, y0, x1, y1 = [int(v) for v in box]
    pad = 12; bx = (max(0, x0 - pad), max(0, y0 - pad), min(L.W, x1 + pad), min(L.H, y1 + pad)); X0, Y0, X1, Y1 = bx
    o, _ = compose(off, on, bx); d, _ = compose([], [], bx)
    foot = np.zeros((Y1 - Y0, X1 - X0), bool)
    for n in off: foot |= lay(n)[Y0:Y1, X0:X1, 3] > 0
    isbg = np.abs(o - L.bg).max(2) <= 3; wasbg = np.abs(d - L.bg).max(2) <= 3
    n_, lab, st, _ = cv2.connectedComponentsWithStats(isbg.astype(np.uint8), 4)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    sizes = []
    for i in range(1, n_):
        if i in border: continue
        m = lab == i
        if (m & foot).any() and not (m & wasbg).all():
            sizes.append(int(st[i, 4]))
    drawn = np.zeros(foot.shape, bool)
    for n in [x for x in L.built() if x not in off and x != 'p_septum'] + on + ['jeans_ankles_R', 'jeans_ankles_L']:
        drawn |= lay(n)[Y0:Y1, X0:X1, 3] > 127
    dist = cv2.distanceTransform((~drawn).astype(np.uint8), cv2.DIST_L2, 3)
    fr = foot & (dist > 1.5) & (dist <= 6) & ~isbg
    res[folder] = dict(pockets=len(sizes), pocket_px=sum(sizes), largest_pocket_px=max(sizes) if sizes else 0,
                       fringe_px=int(fr.sum()))
    print(folder, res[folder])
if a.only:
    old = json.load(open(os.path.join(F, 'pockets.json')))
    old.update(res)
    res = old
json.dump(res, open(os.path.join(F, 'pockets.json'), 'w'), indent=1)
