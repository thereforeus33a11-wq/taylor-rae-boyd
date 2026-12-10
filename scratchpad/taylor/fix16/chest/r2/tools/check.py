#!/usr/bin/env python3
"""check.py - final gates for the fix16 chest (levels, mirror, clothed = bare, masks, logo).
Writes work/check.json. Levels in front px (v14 frame); side levels mapped with the chest
transform y_front = y_side + 5.187 (align.json)."""
import json, os, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); FD = os.path.abspath(os.path.join(HERE, '..'))
sys.path.insert(0, HERE)
from measure_levels import measure, load, luma, ROOT, CHEST  # noqa: E402
from curves import Curves  # noqa: E402

bare = load(os.path.join(FD, 'bare_v16chest.png')); clo = load(os.path.join(FD, 'clothed_v16chest.png'))
b14 = load(os.path.join(ROOT, 'fix14', 'front', 'bare_v14.png')); c14 = load(os.path.join(ROOT, 'fix14', 'front', 'clothed_v14.png'))
mask = np.asarray(Image.open(os.path.join(CHEST, 'measure', 'allowed_mask.png')).convert('L')) > 127
res = {}
res['left'] = measure(bare, clo, 709)
res['right'] = measure(bare, clo, 891)
# visible top: first row where the form shading leaves the wall by >= 3 luma (dY, 1x)
dY = np.load(os.path.join(FD, 'work', 'debug_dY.npy'))
tops = {}
for x in (700, 709, 720, 735):
    col = dY[:, x - 600]; ys = np.arange(490, 490 + len(col))
    k = np.nonzero((np.abs(col) >= 3) & (ys > 500))[0]
    tops[x] = int(ys[k[0]])
res['visible_top'] = tops
# upper-pole smoothness: max luma step per px along columns, y 505-545, inside the mask
steps = {}
Yb = luma(bare)
for x in (680, 690, 700, 709, 720, 735, 750, 765):
    ok = mask[505:546, x]; d = np.abs(np.diff(Yb[505:546, x]))[ok[1:] & ok[:-1]]
    steps[x] = round(float(d.max()), 2)
res['upper_pole_max_step'] = steps
# width: lateral outer ink edge (measured) to the proxy footprint's medial edge on y 593
prox = np.load(os.path.join(FD, 'work', 'proxy.npz'))
B = prox['B']; SS = int(prox['grid'][4])
row = B[int((593.5 - 490) * SS)]
xsS = 600 + (np.arange(B.shape[1]) + 0.5) / SS
med = float(xsS[np.nonzero(row > 1e-4 * B.max())[0].max()])
lat_outer = res['left']['lateral_ink_x'] - 1.4
res['width'] = med - lat_outer
res['medial_edge_x'] = med
res['lateral_outer_x'] = lat_outer
res['top_to_fold'] = res['left']['fold'] - tops[709]
import proxy as PX  # noqa: E402
_, poly = PX.footprint_radius(PX.R_UP_FINAL)
poly = np.asarray(poly)
res['width_outline'] = dict(lateral=round(float(poly[:, 0].min()), 2), medial=round(float(poly[:, 0].max()), 2),
                            width=round(float(poly[:, 0].max() - poly[:, 0].min()), 2))
# hem at the apex columns 709-712 and the hem curve
C = Curves()
res['hem_curve_709_712'] = [[round(float(C.hem_top(x + 0.5)), 2), round(float(C.hem_bot(x + 0.5)), 2)] for x in (709, 712)]
res['tan_curve_709'] = round(float(C.tan(709.5)), 2)
# mirror: bare chest left vs right (pixel i <-> 1600 - i) inside the mask
xs = np.arange(639, 800)
L_ = bare[505:677, xs]; R_ = bare[505:677, 1600 - xs]
m_ = mask[505:677, xs] & mask[505:677, 1600 - xs]
res['bare_mirror_maxdiff'] = int(np.abs(L_ - R_).max(-1)[m_].max())
L4 = b14[505:677, xs]; R4 = b14[505:677, 1600 - xs]
res['v14_bare_mirror_maxdiff'] = int(np.abs(L4 - R4).max(-1)[m_].max())
from scipy import ndimage as ndi  # noqa: E402
asym4 = ndi.binary_dilation(np.abs(b14[505:677, xs] - b14[505:677, 1600 - xs]).max(-1) > 0, iterations=2)
dm = np.abs(L_ - R_).max(-1)
res['bare_mirror_maxdiff_where_v14_symmetric'] = int(dm[m_ & ~asym4].max())
res['bare_mirror_px_differing_where_v14_symmetric'] = int((dm[m_ & ~asym4] > 0).sum())
res['v14_asym_px_in_box'] = int((np.abs(L4 - R4).max(-1)[m_] > 0).sum())
# clothed = bare below the band bottom (x 684..916), rows below hem_bot + 1.5, inside the mask
dd = []
for x in range(684, 917):
    y0 = int(np.ceil(C.hem_bot(x + 0.5) + 1.5))
    sel = mask[y0:677, x]
    d = np.abs(clo[y0:677, x] - bare[y0:677, x]).max(-1)[sel]
    if len(d):
        dd.append(d.max())
res['clothed_vs_bare_below_band_maxdiff'] = int(max(dd))
# round 2: the same, only over pixels this job changed (v14's own clothed/bare differences of
# <= 1 level are left alone where nothing changed)
chg_any = (np.abs(bare - b14).max(-1) > 0) | (np.abs(clo - c14).max(-1) > 0)
dd2 = []
for x in range(684, 917):
    y0 = int(np.ceil(C.hem_bot(x + 0.5) + 1.5))
    sel = mask[y0:677, x] & chg_any[y0:677, x]
    d = np.abs(clo[y0:677, x] - bare[y0:677, x]).max(-1)[sel]
    if len(d):
        dd2.append(d.max())
res['clothed_vs_bare_below_band_maxdiff_changed_px'] = int(max(dd2))
res['v14_clothed_vs_bare_below_band_maxdiff'] = int(max(np.abs(c14[int(np.ceil(C.hem_bot(x + 0.5) + 1.5)):677, x] - b14[int(np.ceil(C.hem_bot(x + 0.5) + 1.5)):677, x]).max() for x in range(684, 917)))
# changed pixels outside the allowed mask / in the logo
chb = np.abs(bare - b14).max(-1) > 0; chc = np.abs(clo - c14).max(-1) > 0
res['changed_outside_mask'] = dict(bare=int((chb & ~mask).sum()), clothed=int((chc & ~mask).sum()))
lx0, ly0, lx1, ly1 = 845, 540, 913, 587
res['changed_in_logo_bbox'] = int(chc[ly0:ly1 + 1, lx0:lx1 + 1].sum())
res['changed_above_y505'] = int((chb | chc)[:505].sum())
res['target'] = dict(visible_top='535 +-4', nipple=579, hem='605 / 618 +-1', tan_line='627 +-2', fold='651 +-2', width='132 +-3', top_to_fold='116 +-4')
res['side_in_front_px'] = dict(breast_top=535.2, nipple=581.2, hem_top=605.2, hem_bottom=618.2, tan_line=634.2, fold=651.2)
json.dump(res, open(os.path.join(FD, 'work', 'check.json'), 'w'), indent=1)
print(json.dumps(res, indent=1))
