"""What a mirrored his-left arm/hand transplant would uncover / newly cover on his-right (display set).
Reads _arm.json + _arm_masks.pkl. Read-only on images. -> _arm_rebuild.json"""
import json
import pickle
import sys

import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, '.')
from common import DISP, OUT, W, H, load, luma
from armlib import r1, masks

MIR = W - 1
J = json.load(open(OUT + 'tools/_arm.json'))
PK = pickle.load(open(OUT + 'tools/_arm_masks.pkl', 'rb'))
MK = PK['MK']
A = load(DISP + 'clothed_hisleft.png')
B = load(DISP + 'clothed_hisright.png', mirror=True)
LA, LB = luma(A), luma(B)
_, skA, _, _ = masks(A)
_, skB, _, _ = masks(B)

JUNCTION = 790  # first row where his-left's full-width bare arm is below its tee


def arm_mask(mk, y_from):
    m = np.zeros((H, W), bool)
    for y, (x0, x1) in mk['arm'].items():
        if y >= y_from:
            m[y, x0:x1 + 1] = True
    m |= mk['hand']
    m[:y_from] = False
    # include the outline ring (cel line) so masks cover the drawn line too
    return ndi.binary_dilation(m, iterations=3) & (np.arange(H)[:, None] >= y_from)


MA = arm_mask(MK['hisleft'], JUNCTION)
MB = arm_mask(MK['hisright'], JUNCTION)


def shift(m, dx, dy):
    out = np.zeros_like(m)
    ys, xs = np.where(m)
    ys2, xs2 = ys + dy, xs + dx
    ok = (ys2 >= 0) & (ys2 < H) & (xs2 >= 0) & (xs2 < W)
    out[ys2[ok], xs2[ok]] = True
    return out


def box(m):
    ys, xs = np.where(m)
    return [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]


def obox(b):
    """mirrored box -> his-right original image box"""
    return [MIR - b[2], b[1], MIR - b[0], b[3]]


def classify(img_mask_cur, y, x, side):
    """Class of what lies next to the current arm on this row (front side: look left; back side: look right)."""
    step = -1 if side == 'front' else 1
    xx = x
    while 0 < xx < W - 1 and img_mask_cur[y, xx]:
        xx += step
    xx += step * 3
    p = B[y, xx]
    L = float(LB[y, xx])
    ch = p.max() - p.min()
    if p[0] - p[2] > 18 and L > 85:
        return 'skin'
    if abs(L - 177) < 14 and ch < 12:
        return 'background'
    if ch <= 3.5 and L < 40:
        return 'tee_or_black'
    return 'denim'


res = {'junction_row': JUNCTION,
       'note': 'masks = tracked arm skin rows >= junction + glove/thumb/fingers/nails, dilated 3 px for the cel line'}
for dx, dy in ((2, 0), (5, 0), (2, -10), (2, -26)):
    T = shift(MA, dx, dy)
    unc = MB & ~T
    new = T & ~MB
    key = 'dx%+d_dy%+d' % (dx, dy)
    o = {'target_box_mirrored': box(T), 'target_box_hisright_original': obox(box(T)),
         'uncovered_px': int(unc.sum()), 'newly_covered_px': int(new.sum())}
    if dy == 0:
        lab, n = ndi.label(unc)
        comps = []
        for k in range(1, n + 1):
            m = lab == k
            if m.sum() < 40:
                continue
            ys, xs = np.where(m)
            cls = {}
            for y, x in zip(ys[::7], xs[::7]):
                # which side of the current arm is this pixel on?
                row = np.where(MB[y])[0]
                side = 'front' if x - row.min() < row.max() - x else 'back'
                c = classify(MB, y, x, side)
                cls[c] = cls.get(c, 0) + 1
            b = box(m)
            comps.append({'box_mirrored': b, 'box_hisright_original': obox(b), 'px': int(m.sum()),
                          'neighbour_class_samples': cls})
        comps.sort(key=lambda c: -c['px'])
        o['uncovered_components'] = comps
        lab, n = ndi.label(new)
        comps = []
        for k in range(1, n + 1):
            m = lab == k
            if m.sum() < 40:
                continue
            b = box(m)
            comps.append({'box_mirrored': b, 'box_hisright_original': obox(b), 'px': int(m.sum())})
        comps.sort(key=lambda c: -c['px'])
        o['newly_covered_components'] = comps
    res[key] = o
    if key == 'dx+2_dy+0':
        T2, UNC, NEW = T, unc, new

# ------------------------------------------------ structures on his-right near the hand (mirrored frame)
S = {}
cur = MB
# waistband top + lower seam rows per column (columns not under the current arm/hand at the band rows)
wb = {}
for x in range(770, 1011, 10):
    col = LB[980:1150, x]
    top = None
    for i in range(3, len(col)):
        if col[i] < 60 and col[i - 3] > 110:
            top = 980 + i
            break
    if top is None:
        wb[str(x)] = None
        continue
    seg = LB[top + 40:top + 75, x]
    seam = int(top + 40 + np.argmin(seg))
    under = bool(cur[top:seam + 1, x].any())
    wb[str(x)] = {'top': top, 'lower_seam': seam, 'under_current_arm_or_hand': under,
                  'under_target_dx2': bool(T2[top:seam + 1, x].any())}
S['waistband_by_column'] = wb
# back tab: tan patch near the band
sub = B[1060:1120, 805:850]
tan = ((sub[..., 0] - sub[..., 2]) > 25) & (luma(sub) > 80)
lab, n = ndi.label(tan)
sizes = ndi.sum(tan, lab, range(1, n + 1))
k = int(np.argmax(sizes)) + 1
ys, xs = np.where(lab == k)
tb = [int(xs.min() + 805), int(ys.min() + 1060), int(xs.max() + 805), int(ys.max() + 1060)]
S['back_tab'] = {'box_mirrored': tb, 'box_hisright_original': obox(tb), 'px': int(sizes[k - 1]),
                 'mean_rgb': [r1(v) for v in sub[lab == k].mean(0)],
                 'under_current': bool(cur[tb[1]:tb[3] + 1, tb[0]:tb[2] + 1].any()),
                 'under_target_dx2': bool(T2[tb[1]:tb[3] + 1, tb[0]:tb[2] + 1].any()),
                 'gap_to_current_arm_px': int(min(np.where(cur[y])[0].min() for y in range(tb[1], tb[3] + 1)
                                                  if cur[y].any()) - tb[2]) if cur[tb[1]:tb[3] + 1].any() else None,
                 'gap_to_target_arm_px': int(min(np.where(T2[y])[0].min() for y in range(tb[1], tb[3] + 1)
                                                 if T2[y].any()) - tb[2]) if T2[tb[1]:tb[3] + 1].any() else None}
# pocket welt: thin light diagonal line behind the arm, rows 1100-1135, x 950-1005
th = ndi.gaussian_filter(LB, 0.8) - ndi.gaussian_filter(LB, 4)
win = th[1100:1140, 945:1010]
m = win > 8
lab, n = ndi.label(m)
sizes = ndi.sum(m, lab, range(1, n + 1))
k = int(np.argmax(sizes)) + 1
ys, xs = np.where(lab == k)
wbx = [int(xs.min() + 945), int(ys.min() + 1100), int(xs.max() + 945), int(ys.max() + 1100)]
pw = np.polyfit(xs + 945, ys + 1100, 1)
S['back_pocket_welt'] = {'box_mirrored': wbx, 'box_hisright_original': obox(wbx), 'px': int(sizes[k - 1]),
                         'slope_deg(+ = back end lower)': r1(np.degrees(np.arctan(pw[0]))),
                         'gap_to_target_arm_back_edge_px': int(wbx[0] - max(np.where(T2[y])[0].max()
                                                                         for y in range(wbx[1], wbx[3] + 1) if T2[y].any())),
                         'gap_to_current_arm_back_edge_px': int(wbx[0] - max(np.where(cur[y])[0].max()
                                                                          for y in range(wbx[1], wbx[3] + 1) if cur[y].any()))}
# side seam: ridge track up from 1540
seam = J['side_seam_track_up_from_1540(ridge x, strength)']['hisright']
pts = [(int(y), v[0]) for y, v in seam.items() if v[0] is not None and v[1] > 8 and int(y) >= 1320]
py = np.polyfit([p[0] for p in pts], [p[1] for p in pts], 1)
S['side_seam'] = {'visible_rows': [min(p[0] for p in pts), max(p[0] for p in pts)],
                  'x_at': {str(y): r1(np.polyval(py, y)) for y in (1100, 1200, 1300, 1400, 1500)},
                  'slope_px_per_100_rows': r1(100 * py[0]),
                  'note': 'not visible above 1310 (fingers 1214-1298 and the light band at ~1300); line extrapolated',
                  'rows_hidden_by_target_dx2_at_extrapolated_x': None}
hid = [y for y in range(1040, 1560) if T2[y, int(round(np.polyval(py, y)))]]
S['side_seam']['rows_hidden_by_target_dx2_at_extrapolated_x'] = [min(hid), max(hid)] if hid else None
hidc = [y for y in range(1040, 1560) if cur[y, int(round(np.polyval(py, y)))]]
S['side_seam']['rows_hidden_by_current_at_extrapolated_x'] = [min(hidc), max(hidc)] if hidc else None
# his-left seam for the guide (mirror frame), visible rows only
seamL = J['side_seam_track_up_from_1540(ridge x, strength)']['hisleft']
S['side_seam_hisleft_guide'] = {y: v for y, v in seamL.items() if int(y) % 20 == 0}
# light horizontal band ~1300 on his-right
rows = {}
for y in range(1270, 1341, 2):
    seg = LB[y, 790:990]
    msk = ~cur[y, 790:990] & ~skB[y, 790:990]
    rows[y] = float(seg[msk].mean()) if msk.sum() > 20 else None
base = np.nanmedian([v for y, v in rows.items() if v is not None and (y < 1285 or y > 1320)])
band = [y for y, v in rows.items() if v is not None and v > base + 4]
S['light_horizontal_band_near_1300'] = {'row_mean_luma_x790_990_every2': {str(k): r1(v) for k, v in rows.items()},
                                        'baseline_luma': r1(base),
                                        'rows_above_baseline+4': [min(band), max(band)] if band else None}
# denim sheen patches (mean / p10 / p90 luma), his-right and the mirrored his-left at the same places
pat = {'front_of_old_glove x780-800 y1110-1260': (780, 800, 1110, 1260),
       'old_glove_zone x800-868 y1100-1215 (hisleft only: his-right is glove here)': (800, 868, 1100, 1215),
       'behind_hand x925-960 y1110-1260': (925, 960, 1110, 1260),
       'above_cuff x860-930 y1040-1090': (860, 930, 1040, 1090),
       'below_tips x840-930 y1300-1340': (840, 930, 1300, 1340)}
S['denim_luma_patches'] = {}
for nm, (x0, x1, y0, y1) in pat.items():
    o = {}
    for vn, Lm, mk in (('hisright', LB, MB), ('hisleft', LA, MA)):
        seg = Lm[y0:y1, x0:x1]
        msk = ~mk[y0:y1, x0:x1]
        v = seg[msk]
        o[vn] = [r1(v.mean()), r1(np.percentile(v, 10)), r1(np.percentile(v, 90)), int(msk.sum())] if len(v) > 50 else None
    S['denim_luma_patches'][nm] = o
res['hisright_structures'] = S
json.dump(res, open(OUT + 'tools/_arm_rebuild.json', 'w'), indent=1)
pickle.dump({'T2': T2, 'UNC': UNC, 'NEW': NEW, 'MA': MA, 'MB': MB}, open(OUT + 'tools/_arm_rebuild.pkl', 'wb'))
print(json.dumps({k: v for k, v in res.items() if k != 'hisright_structures'}, indent=0)[:4000])
print(json.dumps(S, indent=0)[:5000])

# ------------------------------------------------ refinements (appended)
S2 = {}
# welt: per-column ridge max in rows 1100-1132, x 955-1008
pts = []
for x in range(955, 1009):
    col = th[1100:1133, x]
    i = int(np.argmax(col))
    if col[i] > 3:
        pts.append((x, 1100 + i, float(col[i])))
xs_ = np.array([p[0] for p in pts]); ys_ = np.array([p[1] for p in pts])
pw = np.polyfit(xs_, ys_, 1)
res_w = np.abs(np.polyval(pw, xs_) - ys_)
keep = res_w < 4
pw = np.polyfit(xs_[keep], ys_[keep], 1)
wb2 = [int(xs_[keep].min()), int(ys_[keep].min()) - 3, int(xs_[keep].max()), int(ys_[keep].max()) + 3]
S2['back_pocket_welt'] = {'ridge_box_mirrored(+-3 rows)': wb2, 'box_hisright_original': obox(wb2),
                          'line_y_at_x': {str(x): r1(np.polyval(pw, x)) for x in (wb2[0], (wb2[0] + wb2[2]) // 2, wb2[2])},
                          'slope_deg(- = back end higher)': r1(np.degrees(np.arctan(pw[0]))),
                          'columns_found': int(keep.sum()),
                          'gap_front_end_to_target_arm_back_edge_px': int(wb2[0] - max(np.where(T2[y])[0].max() for y in range(wb2[1], wb2[3] + 1) if T2[y].any())),
                          'gap_front_end_to_current_arm_back_edge_px': int(wb2[0] - max(np.where(MB[y])[0].max() for y in range(wb2[1], wb2[3] + 1) if MB[y].any()))}
# dark horizontal band below the current fingertips
up = LB[1284:1298].mean(0)
mid = LB[1304:1318].mean(0)
lo = LB[1322:1336].mean(0)
diff = ndi.uniform_filter1d(mid - 0.5 * (up + lo), 9)
cols = [x for x in range(700, 1040) if diff[x] < -3 and not MB[1300:1320, x].any() and not skB[1300:1320, x].any()]
runs_ = []
for x in cols:
    if runs_ and x == runs_[-1][1] + 1:
        runs_[-1][1] = x
    else:
        runs_.append([x, x])
rowp = {}
for y in range(1290, 1335, 2):
    rowp[str(y)] = r1(LB[y, 800:925][~MB[y, 800:925]].mean())
S2['dark_band_below_current_fingertips'] = {
    'rows_darker': [1302, 1318], 'mean_luma_x800_925_every2': rowp,
    'columns_darker_by_3plus(mid rows vs rows above/below)': runs_,
    'box_hisright_original_for_main_run': obox([max(runs_, key=lambda r: r[1] - r[0])[0], 1300,
                                                max(runs_, key=lambda r: r[1] - r[0])[1], 1320]) if runs_ else None,
    'share_of_band_cols_790_925_under_target_dx2': r1(np.mean([T2[1300:1320, x].any() for x in range(790, 926)]))}
# denim luma grid around the hand: rows 1100-1300 step 20, x 760-1000 step 10, hand/arm px -> None
grid = {}
Ls = ndi.uniform_filter(LB, 5)
LsA = ndi.uniform_filter(LA, 5)
for y in range(1100, 1301, 20):
    grid[str(y)] = {'hisright': [None if MB[y, x] or skB[y, x] else int(Ls[y, x]) for x in range(760, 1001, 10)],
                    'hisleft_mirror_guide': [None if MA[y, x] or skA[y, x] else int(LsA[y, x]) for x in range(760, 1001, 10)]}
S2['denim_luma_grid(5x5 mean)'] = {'x': list(range(760, 1001, 10)), 'rows': grid}
# front pocket opening curve (light ridge) x 750-870, rows 1115-1175
pp = []
for x in range(750, 871):
    col = th[1115:1176, x]
    i = int(np.argmax(col))
    pp.append([x, 1115 + i if col[i] > 4 else None, r1(col[i]), bool(MB[1115 + i, x])])
S2['front_pocket_curve_ridge_every5'] = [p for p in pp if p[0] % 5 == 0]
# rips proximity: his-right skin px outside the arm/hand mask, rows 1240-1560, x 700-1000
rip = skB.copy()
rip[MB] = False
rip[:1240] = False
rip[1560:] = False
rip[:, :700] = False
rip[:, 1000:] = False
dT = ndi.distance_transform_edt(~T2)
dC = ndi.distance_transform_edt(~MB)
S2['rips_min_distance_px'] = {'to_target_dx2': r1(dT[rip].min()), 'to_current': r1(dC[rip].min()),
                              'nearest_rip_px_to_target': [int(v) for v in np.unravel_index(np.argmin(np.where(rip, dT, 1e9)), dT.shape)[::-1]]}
# waistband lines (fit on columns clear of the current arm/hand)
wbc = S['waistband_by_column']
ok = [(int(x), v['top'], v['lower_seam']) for x, v in wbc.items() if v and not v['under_current_arm_or_hand']]
front_ok = [p for p in ok if p[0] <= 850]
back_ok = [p for p in ok if 955 <= p[0] <= 975]
allt = front_ok + back_ok
pt = np.polyfit([p[0] for p in allt], [p[1] for p in allt], 1)
ps = np.polyfit([p[0] for p in front_ok], [p[2] for p in front_ok], 1)
S2['waistband_lines'] = {'top_fit_cols': [p[0] for p in allt],
                         'top_y_at_x': {str(x): r1(np.polyval(pt, x)) for x in (840, 860, 880, 900, 920, 940, 960)},
                         'top_angle_deg_rising_backward': r1(-np.degrees(np.arctan(pt[0]))),
                         'lower_seam_front_cols': [p[0] for p in front_ok],
                         'lower_seam_y_at_x(front fit, extrapolated)': {str(x): r1(np.polyval(ps, x)) for x in (840, 860, 880)},
                         'note': 'columns 856-947 are under his-right forearm today; top line from the clear columns on both sides'}
res['hisright_structures_2'] = S2
json.dump(res, open(OUT + 'tools/_arm_rebuild.json', 'w'), indent=1)
print(json.dumps(S2)[:6000])
