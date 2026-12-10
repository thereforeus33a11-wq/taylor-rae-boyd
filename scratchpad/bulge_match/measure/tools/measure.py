"""Bulge match: measurements of the display (fly-closed) side views, the front view, and the OG side views
(OG: numbers only, no image output). Frame: his-right is mirrored (x' = 1663 - x) so both side views face
image-left; y is unchanged. Writes MEASURE.json and overlay crops of the display set only."""
import json
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from skimage.filters import sato
from skimage.morphology import skeletonize

sys.path.insert(0, '.')
from common import (DISP, OG, OUT, W, H, md5, load, luma, figure_mask, front_edge, back_edge, smooth1d)

R = {}
P = {
    'L': DISP + 'clothed_hisleft.png',
    'R': DISP + 'clothed_hisright.png',
    'F': DISP + 'clothed_front.png',
    'B': DISP + 'clothed_back.png',
}
R['inputs'] = {
    'display_hisleft': {'path': P['L'], 'md5': md5(P['L'])},
    'display_hisright': {'path': P['R'], 'md5': md5(P['R'])},
    'display_front': {'path': P['F'], 'md5': md5(P['F'])},
    'display_back': {'path': P['B'], 'md5': md5(P['B'])},
    'og_hisleft_md5': md5(OG + 'clothed_hisleft.png'),
    'og_hisright_md5': md5(OG + 'clothed_hisright.png'),
}
R['frame'] = ('his-right mirrored horizontally: x_mirror = 1663 - x_original; y unchanged. Both side views then '
              'face image-left; smaller x = further forward.')

A = load(P['L'])
B = load(P['R'], mirror=True)
LA, LB = luma(A), luma(B)
mA, _, bgA = figure_mask(A)
mB, _, bgB = figure_mask(B)

Y0, Y1 = 1000, 2440
fa = front_edge(A, Y0, Y1)
fb = front_edge(B, Y0, Y1)
ba = back_edge(A, Y0, Y1)
bb = back_edge(B, Y0, Y1)


def arr(d, y0, y1):
    return np.array([d[y] if d.get(y) is not None else np.nan for y in range(y0, y1 + 1)])


def r1(v):
    return None if v is None or (isinstance(v, float) and np.isnan(v)) else round(float(v), 1)


# ---------------------------------------------------------------- anchors / registration
def head_top(m):
    c = m[:, 300:1400].sum(1)
    return int(np.where(c >= 5)[0].min())


def sole_bottom(m):
    c = m[:2470, 300:1400].sum(1)
    return int(np.where(c >= 5)[0].max())


def waist_top(L, f):
    """Row where the waistband top meets the front, sampled 10/15/25 px inside the front edge."""
    rows = {}
    for off in (10, 15, 25, 40, 60, 80, 100):
        x = int(round(f[1100])) + off
        col = L[1020:1130, x]
        for i in range(5, len(col)):
            if col[i] < 80 and col[i - 5] > 110:
                rows[off] = 1020 + i
                break
    corner = int(np.median([rows[o] for o in (10, 15, 25) if o in rows]))
    # slope of the band top over the first 100 px back from the front
    offs = sorted(rows)
    ys = [rows[o] for o in offs]
    slope = np.polyfit(offs, ys, 1)[0]
    return corner, rows, float(np.degrees(np.arctan(-slope)))


def waist_lower_seam(L, x):
    """The band's lower seam: first dark-line row (L<20) between 1095 and 1140 after a light stitch."""
    col = L[1090:1145, x]
    for i in range(2, len(col)):
        if col[i] < 20 and col[i - 1] < 40 and max(col[max(0, i - 6):i]) > 45:
            return 1090 + i
    return None


def navel(a, f):
    """Silver barbell: bright, low-chroma px near the front between y 880 and 1060."""
    L = luma(a)
    ch = a.max(2) - a.min(2)
    x0 = int(f.get(1040) or 680) - 60
    sub = (L[880:1060, x0:x0 + 110] > 185) & (ch[880:1060, x0:x0 + 110] < 22)
    lab, n = ndi.label(sub)
    if n == 0:
        return None
    sizes = ndi.sum(sub, lab, range(1, n + 1))
    k = int(np.argmax(sizes)) + 1
    ys, xs = np.where(lab == k)
    return {'x': [int(xs.min() + x0), int(xs.max() + x0)], 'y': [int(ys.min() + 880), int(ys.max() + 880)],
            'px': int(sizes[k - 1])}


def fit_dy(p1, p2, y0, y1, rng=20):
    out = []
    for dy in range(-rng, rng + 1):
        d = np.array([p1[y] - p2[y + dy] for y in range(y0, y1)
                      if p1.get(y) is not None and p2.get(y + dy) is not None])
        out.append((float(d.std()), dy, float(d.mean())))
    out.sort()
    s, dy, m = out[0]
    return {'dy_best': dy, 'dx_mean_at_best': round(m, 1), 'residual_std': round(s, 2)}


anchors = {}
anchors['head_top_row'] = [head_top(mA), head_top(mB)]
anchors['sole_bottom_row'] = [sole_bottom(mA), sole_bottom(mB)]
wa, wa_rows, wa_ang = waist_top(LA, fa)
wb, wb_rows, wb_ang = waist_top(LB, fb)
anchors['waistband_top_at_front_row'] = [wa, wb]
anchors['waistband_front_corner_x'] = [r1(fa[wa + 2]), r1(fb[wb + 2])]
anchors['waistband_top_rows_by_offset_from_front'] = {'hisleft': wa_rows, 'hisright': wb_rows}
anchors['waistband_top_angle_deg_rising_backward'] = [round(wa_ang, 1), round(wb_ang, 1)]
sa = [waist_lower_seam(LA, int(round(fa[1100])) + o) for o in (25, 45)]
sb = [waist_lower_seam(LB, int(round(fb[1100])) + o) for o in (25, 45)]
anchors['waistband_lower_seam_row_at_front+25/+45'] = {'hisleft': sa, 'hisright': sb}
anchors['waistband_depth_px_at_front+25'] = [sa[0] - wa_rows[25] if sa[0] else None,
                                            sb[0] - wb_rows[25] if sb[0] else None]
anchors['navel_barbell'] = {'hisleft': navel(A, fa), 'hisright': navel(B, fb)}

# butt: most backward point of the back edge 1100-1330
bA = arr(ba, 1100, 1330)
bB = arr(bb, 1100, 1330)
anchors['butt_back_most'] = {'hisleft': {'row': int(1100 + np.nanargmax(bA)), 'x': r1(np.nanmax(bA))},
                             'hisright': {'row': int(1100 + np.nanargmax(bB)), 'x': r1(np.nanmax(bB))}}


def junction(prof, y0, y1, sign):
    """Row of strongest concave bend (curvature) in an edge profile."""
    v = smooth1d(arr(prof, y0, y1), 4)
    d1 = np.gradient(v)
    d2 = np.gradient(d1)
    k = d2 / (1 + d1 ** 2) ** 1.5
    i = int(np.argmax(sign * k))
    return int(y0 + i), float(k[i])


ja = junction(ba, 1280, 1460, +1)
jb = junction(bb, 1280, 1460, +1)
anchors['butt_thigh_junction_row(back edge, max concave bend)'] = [ja[0], jb[0]]
# back of knee: min of back edge 1520-1720
kA = arr(ba, 1520, 1720)
kB = arr(bb, 1520, 1720)
anchors['back_of_knee_row(min back edge 1520-1720)'] = [int(1520 + np.nanargmin(kA)), int(1520 + np.nanargmin(kB))]
anchors['back_of_knee_x'] = [r1(np.nanmin(kA)), r1(np.nanmin(kB))]
# calf: max back edge 1720-1990
cA = arr(ba, 1720, 1990)
cB = arr(bb, 1720, 1990)
anchors['calf_back_most_row'] = [int(1720 + np.nanargmax(cA)), int(1720 + np.nanargmax(cB))]
anchors['calf_back_most_x'] = [r1(np.nanmax(cA)), r1(np.nanmax(cB))]
# kneecap: front-edge bump = min of (x - straight line 1560..1760)


def kneecap(prof):
    v = smooth1d(arr(prof, 1560, 1760), 3)
    ys = np.arange(1560, 1761)
    line = np.interp(ys, [1560, 1760], [v[0], v[-1]])
    i = int(np.argmin(v - line))
    return int(ys[i]), float((v - line)[i])


anchors['kneecap_front_row'] = [kneecap(fa)[0], kneecap(fb)[0]]
# boot top: largest forward jump of the front edge 1980-2070


def boot_top(prof):
    v = arr(prof, 1980, 2070)
    d = np.diff(v)
    i = int(np.nanargmin(d))
    return int(1981 + i), float(d[i])


anchors['boot_top_front_row(front-edge jump)'] = [boot_top(fa)[0], boot_top(fb)[0]]
tA = arr(fa, 2240, 2440)
tB = arr(fb, 2240, 2440)
anchors['toe_front_most'] = {'hisleft': {'row': int(2240 + np.nanargmin(tA)), 'x': r1(np.nanmin(tA))},
                             'hisright': {'row': int(2240 + np.nanargmin(tB)), 'x': r1(np.nanmin(tB))}}
hA = arr(ba, 2240, 2440)
hB = arr(bb, 2240, 2440)
anchors['heel_back_most'] = {'hisleft': {'row': int(2240 + np.nanargmax(hA)), 'x': r1(np.nanmax(hA))},
                             'hisright': {'row': int(2240 + np.nanargmax(hB)), 'x': r1(np.nanmax(hB))}}
R['anchors'] = anchors
R['anchors_note'] = 'pairs are [hisleft, hisright]; x in the mirrored frame'

reg = {}
reg['legs_front_edge_1330_1990'] = fit_dy(fa, fb, 1330, 1990)
reg['legs_back_edge_1300_2000'] = fit_dy(ba, bb, 1300, 2000)
reg['boots_back_edge_2240_2420'] = fit_dy(ba, bb, 2240, 2420)
reg['abdomen_front_edge_1100_1200'] = fit_dy(fa, fb, 1100, 1200, rng=8)
# leg depth (front-to-back) per row
depth_rows = list(range(1350, 2001, 50))
reg['leg_depth_px(back-front) rows'] = depth_rows
reg['leg_depth_hisleft'] = [r1(ba[y] - fa[y]) for y in depth_rows]
reg['leg_depth_hisright'] = [r1(bb[y] - fb[y]) for y in depth_rows]
R['registration'] = reg

# ---------------------------------------------------------------- crotch profile
PY0, PY1 = 1060, 1460
ys = np.arange(PY0, PY1 + 1)
xa = arr(fa, PY0, PY1)
xb = arr(fb, PY0, PY1)
xa_s = smooth1d(xa, 2.0)
xb_s = smooth1d(xb, 2.0)
THIGH_ROW = 1400


def bulge_stats(x_raw, x_s, wtop, name):
    out = {}
    corner = (float(x_s[wtop + 2 - PY0]), wtop + 2)
    thigh = (float(x_s[THIGH_ROW - PY0]), THIGH_ROW)
    out['chord'] = {'from_waistband_corner': [round(corner[0], 1), corner[1]],
                    'to_upper_thigh': [round(thigh[0], 1), thigh[1]]}
    # signed forward projection (positive = in front of the chord), perpendicular
    dx, dy = thigh[0] - corner[0], thigh[1] - corner[1]
    n = np.hypot(dx, dy)
    proj = ((x_s - corner[0]) * dy - (ys - corner[1]) * dx) / n * -1.0
    # with this sign, a point at smaller x than the chord gives a positive value
    out['proj'] = proj
    seg = (ys >= 1150) & (ys <= 1340)
    ip = int(np.argmax(np.where(seg, proj, -1e9)))
    out['max_projection_vs_chord_px'] = round(float(proj[ip]), 1)
    out['max_projection_row'] = int(ys[ip])
    # most forward x in 1150-1340
    jm = int(np.argmin(np.where(seg, x_s, 1e9)))
    out['most_forward_x_1150_1340'] = round(float(x_s[jm]), 1)
    out['most_forward_row'] = int(ys[jm])
    # local fly line above: x at 1150-1190
    fly = float(np.median(x_s[(ys >= 1150) & (ys <= 1190)]))
    out['fly_line_x_median_1150_1190'] = round(fly, 1)
    out['protrusion_vs_fly_line_px'] = round(fly - float(x_s[jm]), 1)
    # curvature
    d1 = np.gradient(x_s)
    d2 = np.gradient(d1)
    k = d2 / (1 + d1 ** 2) ** 1.5
    out['k'] = k
    seg2 = (ys >= 1180) & (ys <= 1340)
    out['curvature_at_most_forward_row_per_px'] = round(float(k[jm]), 4)
    out['max_convex_curvature_1180_1340'] = round(float(np.max(np.where(seg2, k, -9))), 4)
    out['max_convex_curvature_row'] = int(ys[int(np.argmax(np.where(seg2, k, -9)))])
    out['max_concave_curvature_1180_1340'] = round(float(np.min(np.where(seg2, k, 9))), 4)
    out['max_concave_curvature_row'] = int(ys[int(np.argmin(np.where(seg2, k, 9)))])
    out['x_range_1180_1340'] = [round(float(np.nanmin(x_raw[seg2])), 1), round(float(np.nanmax(x_raw[seg2])), 1)]
    return out


SA = bulge_stats(xa, xa_s, wa, 'L')
SB = bulge_stats(xb, xb_s, wb, 'R')

# his-right bulge top / peak / bottom from the profile
pk = SB['most_forward_row']
# top: last row above the peak where x is at its local back-most (start of the forward swell)
above = (ys >= 1150) & (ys < pk)
top = int(ys[above][int(np.argmax(xb_s[above]))])
# bottom: strongest concave bend below the peak, before 1340 (bulge meets thigh)
below = (ys > pk) & (ys <= 1340)
bot = int(ys[below][int(np.argmin(SB['k'][below]))])
circ_rows = (ys >= pk - 20) & (ys <= pk + 20)
# circle fit (algebraic) to the his-right bulge front around the peak
X = xb[circ_rows]
Yv = ys[circ_rows].astype(float)
Am = np.c_[2 * X, 2 * Yv, np.ones_like(X)]
bm = X ** 2 + Yv ** 2
c, *_ = np.linalg.lstsq(Am, bm, rcond=None)
rad = float(np.sqrt(c[2] + c[0] ** 2 + c[1] ** 2))
SB['bulge_rows'] = {'top': top, 'peak': pk, 'bottom': bot, 'height_px': bot - top}
SB['circle_fit_peak+-20_radius_px'] = round(rad, 1)
SB['circle_fit_centre'] = [round(float(c[0]), 1), round(float(c[1]), 1)]
SB['undercut_peak_to_thigh_at_bottom_px'] = round(float(xb_s[bot - PY0] - xb_s[pk - PY0]), 1)
SB['undercut_peak_to_thigh_at_+50_px'] = round(float(xb_s[bot + 50 - PY0] - xb_s[pk - PY0]), 1)
# his-left: same rows (registration says dy ~ 0 at the thigh; band corner differs by wa-wb)
for key, rr in (('same_rows', 0), ('shifted_by_waistband_offset', wa - wb)):
    t2, p2, b2 = top + rr, pk + rr, bot + rr
    SA['at_hisright_bulge_rows_' + key] = {
        'rows': [t2, p2, b2],
        'x_top_peak_bottom': [r1(xa_s[t2 - PY0]), r1(xa_s[p2 - PY0]), r1(xa_s[b2 - PY0])],
        'proj_top_peak_bottom': [r1(SA['proj'][t2 - PY0]), r1(SA['proj'][p2 - PY0]), r1(SA['proj'][b2 - PY0])],
        'curvature_peak': round(float(SA['k'][p2 - PY0]), 4),
    }
X = xa[circ_rows]
Am = np.c_[2 * X, 2 * Yv, np.ones_like(X)]
bm = X ** 2 + Yv ** 2
c2, *_ = np.linalg.lstsq(Am, bm, rcond=None)
SA['circle_fit_same_rows_radius_px'] = round(float(np.sqrt(c2[2] + c2[0] ** 2 + c2[1] ** 2)), 1)
SA['straightness_1180_1340'] = {}
seg2 = (ys >= 1180) & (ys <= 1340)
pfit = np.polyfit(ys[seg2], xa[seg2], 1)
res = xa[seg2] - np.polyval(pfit, ys[seg2])
SA['straightness_1180_1340'] = {'line_slope_px_per_row': round(float(pfit[0]), 4),
                                'max_abs_residual_px': round(float(np.max(np.abs(res))), 2),
                                'rms_residual_px': round(float(np.sqrt(np.mean(res ** 2))), 2)}

# Row table, mirrored difference, and a target profile for his-left
table = []
for y in range(1060, 1461, 5):
    i = y - PY0
    table.append({'y': y, 'hisleft_x': r1(xa[i]), 'hisright_mx': r1(xb[i]), 'diff_L_minus_R': r1(xa[i] - xb[i]),
                  'proj_L': r1(SA['proj'][i]), 'proj_R': r1(SB['proj'][i]),
                  'proj_diff_R_minus_L': r1(SB['proj'][i] - SA['proj'][i])})
R['profile_rows_every5'] = table
diff = xa - xb
R['profile_diff_summary'] = {
    'rows_1100_1200_mean_L_minus_R': r1(np.nanmean(diff[(ys >= 1100) & (ys <= 1200)])),
    'rows_bulge_top_bottom_max_L_minus_R': r1(np.nanmax(diff[(ys >= top) & (ys <= bot)])),
    'rows_bulge_top_bottom_row_of_max': int(ys[(ys >= top) & (ys <= bot)][int(np.nanargmax(diff[(ys >= top) & (ys <= bot)]))]),
    'rows_1320_1460_mean_L_minus_R': r1(np.nanmean(diff[(ys >= 1320) & (ys <= 1460)])),
    'proj_R_minus_L_max': r1(np.nanmax((SB['proj'] - SA['proj'])[(ys >= top) & (ys <= bot)])),
}

for S_ in (SA, SB):
    S_.pop('proj_arr', None)
projA = SA.pop('proj')
projB = SB.pop('proj')
kA_ = SA.pop('k')
kB_ = SB.pop('k')
R['bulge_profile'] = {'hisleft': SA, 'hisright': SB, 'thigh_row_used_for_chord': THIGH_ROW}

# target for his-left: his-right's bulge offset (x relative to its own fly line), laid onto his-left's fly line,
# then eased into his-left's own thigh line below the bulge.
off_fly = SA['fly_line_x_median_1150_1190'] - SB['fly_line_x_median_1150_1190']
tgt = []
for y in range(top - 10, bot + 31, 5):
    i = y - PY0
    t_abs = xb_s[i] + off_fly                       # his-right shape on his-left's fly line
    t_proj = xa_s[i] - (projB[i] - projA[i]) * 1.0  # his-right's chord projection on his-left's chord (approx)
    tgt.append({'y': y, 'hisleft_now': r1(xa_s[i]), 'target_fly_line_registered': r1(t_abs),
                'target_chord_projection_matched': r1(t_proj)})
R['hisleft_target_profile'] = {
    'fly_line_offset_L_minus_R_px': round(float(off_fly), 1),
    'rows': tgt,
    'note': ('fly_line_registered = his-right front edge + fly-line offset (same protrusion over the fly line); '
             'chord_projection_matched = his-left now minus the his-right minus his-left chord projection '
             '(same projection off the waistband-to-thigh chord). His-left thigh front at 1320-1460 sits '
             + str(abs(R['profile_diff_summary']['rows_1320_1460_mean_L_minus_R'])) +
             ' px further forward than his-right, so the two targets diverge below the peak.'),
}

# ---------------------------------------------------------------- skin, rips, hands


def skin_mask(a):
    L = luma(a)
    return ((a[..., 0] - a[..., 2]) > 22) & (L > 95) & (a[..., 0] > 140)


def comps(mask, y0, y1, x0, x1, min_px=40):
    sub = mask[y0:y1, x0:x1]
    lab, n = ndi.label(sub)
    out = []
    for k, sl in enumerate(ndi.find_objects(lab), 1):
        px = int((lab[sl] == k).sum())
        if px < min_px:
            continue
        yy, xx = np.where(lab == k)
        out.append({'bbox_x': [int(xx.min() + x0), int(xx.max() + x0)], 'bbox_y': [int(yy.min() + y0), int(yy.max() + y0)],
                    'px': px, 'centroid': [round(float(xx.mean() + x0), 1), round(float(yy.mean() + y0), 1)]})
    return out


skA, skB = skin_mask(A), skin_mask(B)
handA = comps(skA, 1080, 1560, 850, 1150, 150)
handB = comps(skB, 1080, 1560, 850, 1150, 150)
R['hand_skin_components_x850_1150_y1080_1560'] = {'hisleft': handA, 'hisright': handB}


def glove(a, sk, hand):
    """Glove = dark px directly above the finger skin, within the hand's x span, up to the forearm skin."""
    if not hand:
        return None
    big = max(hand, key=lambda d: d['px'])
    x0, x1 = big['bbox_x']
    yf = big['bbox_y'][0]
    L = luma(a)
    # walk up columns in the hand's x span; glove rows = dark (L<70) contiguous above the fingers
    tops, bots = [], []
    for x in range(x0, x1 + 1, 2):
        col = L[:, x]
        y = yf
        while y > 900 and not (col[y] < 70):
            y -= 1
        gb = y
        while y > 900 and col[y] < 90 and not sk[y, x]:
            y -= 1
        if gb - y > 20:
            tops.append(y)
            bots.append(gb)
    if not tops:
        return None
    return {'finger_skin_top_row': yf, 'finger_skin_bottom_row': big['bbox_y'][1],
            'finger_skin_x': big['bbox_x'], 'glove_top_row_median': int(np.median(tops)),
            'glove_bottom_row_median': int(np.median(bots))}


R['hands'] = {'hisleft': glove(A, skA, handA), 'hisright': glove(B, skB, handB)}


def nails_bottom(a, hand):
    if not hand:
        return None
    big = max(hand, key=lambda d: d['px'])
    x0, x1 = big['bbox_x']
    yb = big['bbox_y'][1]
    L = luma(a)
    sub = L[yb - 30:yb + 40, x0 - 5:x1 + 5] < 45
    ys_, xs_ = np.where(sub)
    if len(ys_) == 0:
        return None
    return int(ys_.max() + yb - 30)


R['hands']['nail_tip_lowest_row'] = [nails_bottom(A, handA), nails_bottom(B, handB)]

# rips: skin inside the legs, excluding the hand component boxes


def rips(a, sk, hand, f, b):
    m = sk.copy()
    for h in hand:
        m[h['bbox_y'][0] - 5:h['bbox_y'][1] + 40, h['bbox_x'][0] - 5:h['bbox_x'][1] + 5] = False
    m[:1100] = False
    m[2010:] = False
    out = comps(m, 1100, 2010, 560, 1150, 25)
    return sorted(out, key=lambda d: d['centroid'][1])


ripA = rips(A, skA, handA, fa, ba)
ripB = rips(B, skB, handB, fb, bb)
R['rip_skin_windows_y1100_2010'] = {'hisleft_count': len(ripA), 'hisright_count': len(ripB),
                                    'hisleft': ripA, 'hisright': ripB}

# ---------------------------------------------------------------- creases and shading near the crotch


def rip_exclusion(a, sk):
    L = luma(a)
    ch = a.max(2) - a.min(2)
    grey = (L > 55) & (ch < 30)
    near = ndi.binary_dilation(sk, iterations=14)
    ex = ndi.binary_dilation(sk | (grey & near), iterations=4)
    return ex


def ridges(L, fprof, ex, y0, y1, depth, black, thr):
    sub = L[y0:y1, 600:900]
    r = sato(sub, sigmas=[1.5, 2.5], black_ridges=black)
    zone = np.zeros_like(sub, bool)
    for y in range(y0, y1):
        xf = fprof.get(y)
        if xf is None:
            continue
        zone[y - y0, max(int(xf) + 6 - 600, 0):int(xf) + depth - 600] = True
    zone &= ~ex[y0:y1, 600:900]
    resp = np.where(zone, r, 0)
    bw = resp > thr
    sk = skeletonize(bw)
    lab, n = ndi.label(sk, structure=np.ones((3, 3)))
    out = []
    for k in range(1, n + 1):
        yy, xx = np.where(lab == k)
        if len(yy) < 15:
            continue
        cy, cx = yy.mean(), xx.mean()
        cov = np.cov(np.c_[xx - cx, yy - cy].T)
        w_, v_ = np.linalg.eigh(cov)
        vx, vy = v_[:, 1]
        ang = float(np.degrees(np.arctan2(abs(vx), abs(vy))))  # 0 = vertical, 90 = horizontal
        tilt = 'down-forward' if vx * vy < 0 else 'down-back'  # mirrored frame, forward = -x
        if ang < 12:
            tilt = 'vertical'
        out.append({'px': int(len(yy)), 'centroid': [round(cx + 600, 1), round(cy + y0, 1)],
                    'y': [int(yy.min() + y0), int(yy.max() + y0)], 'x': [int(xx.min() + 600), int(xx.max() + 600)],
                    'angle_from_vertical_deg': round(ang, 1), 'direction': tilt,
                    'mean_response': round(float(resp[yy, xx].mean()), 2)})
    return out, resp


exA = rip_exclusion(A, skA)
exB = rip_exclusion(B, skB)
CR_Y0, CR_Y1, CR_DEPTH = 1120, 1345, 110
# thresholds: same absolute values for both views
crA, respA = ridges(LA, fa, exA, CR_Y0, CR_Y1, CR_DEPTH, True, 6.0)
crB, respB = ridges(LB, fb, exB, CR_Y0, CR_Y1, CR_DEPTH, True, 6.0)
liA, _ = ridges(LA, fa, exA, CR_Y0, CR_Y1, CR_DEPTH, False, 6.0)
liB, _ = ridges(LB, fb, exB, CR_Y0, CR_Y1, CR_DEPTH, False, 6.0)
R['crease_lines'] = {
    'zone': 'rows %d-%d, from 6 px to %d px inside the front edge, rip windows and frayed rims excluded' % (CR_Y0, CR_Y1, CR_DEPTH),
    'method': 'Sato ridge filter (sigma 1.5, 2.5) on luma, threshold 6.0, skeleton, components >= 15 px',
    'dark_lines': {'hisleft_count': len(crA), 'hisright_count': len(crB), 'hisleft': crA, 'hisright': crB},
    'light_lines': {'hisleft_count': len(liA), 'hisright_count': len(liB), 'hisleft': liA, 'hisright': liB},
}

# Shading of the mound (his-right) and the same patch on his-left


def patch_stats(a, L, fprof, y0, y1, d0, d1, ex):
    vals = []
    rgb = []
    for y in range(y0, y1 + 1):
        xf = fprof[y]
        x0, x1 = int(np.ceil(xf)) + d0, int(np.ceil(xf)) + d1
        sel = ~ex[y, x0:x1]
        vals.append(L[y, x0:x1][sel])
        rgb.append(a[y, x0:x1][sel])
    v = np.concatenate(vals)
    c = np.concatenate(rgb)
    med = np.median(c, 0)
    return {'rows': [y0, y1], 'depth_from_front_px': [d0, d1], 'n_px': int(v.size),
            'luma_mean': round(float(v.mean()), 1), 'luma_p10': round(float(np.percentile(v, 10)), 1),
            'luma_p50': round(float(np.percentile(v, 50)), 1), 'luma_p90': round(float(np.percentile(v, 90)), 1),
            'luma_p99': round(float(np.percentile(v, 99)), 1), 'luma_std': round(float(v.std()), 1),
            'median_hex': '#%02X%02X%02X' % tuple(int(round(t)) for t in med)}


shade = {}
for nm, (d0, d1) in {'rim_2_8': (2, 8), 'mound_8_30': (8, 30), 'behind_30_60': (30, 60)}.items():
    shade[nm] = {}
    for part, (y0, y1) in {'upper_half': (top, (top + bot) // 2), 'lower_half': ((top + bot) // 2 + 1, bot)}.items():
        shade[nm][part] = {'hisleft': patch_stats(A, LA, fa, y0, y1, d0, d1, exA),
                           'hisright': patch_stats(B, LB, fb, y0, y1, d0, d1, exB)}


def vprofile(L, fprof, depth, y0, y1, step=5):
    return [round(float(np.mean(L[y - 2:y + 3, int(np.ceil(fprof[y])) + depth - 2:int(np.ceil(fprof[y])) + depth + 3])), 1)
            for y in range(y0, y1 + 1, step)]


shade['vertical_luma_profile_rows'] = list(range(top - 20, bot + 21, 5))
for d in (5, 12, 24, 40):
    shade['vertical_luma_at_depth_%d' % d] = {'hisleft': vprofile(LA, fa, d, top - 20, bot + 20),
                                              'hisright': vprofile(LB, fb, d, top - 20, bot + 20)}
# highlight location on his-right mound: brightest smoothed px inside rows top..bot, depth 3..40
Ls = ndi.gaussian_filter(LB, 2.0)
best = (-1, None)
for y in range(top, bot + 1):
    x0 = int(np.ceil(fb[y])) + 3
    seg = Ls[y, x0:x0 + 38].copy()
    seg[exB[y, x0:x0 + 38]] = -1
    j = int(np.argmax(seg))
    if seg[j] > best[0]:
        best = (float(seg[j]), (x0 + j, y, x0 + j - fb[y]))
shade['hisright_mound_highlight'] = {'luma_smoothed': round(best[0], 1), 'x': best[1][0], 'y': best[1][1],
                                     'depth_from_front_px': round(float(best[1][2]), 1)}
Ls2 = ndi.gaussian_filter(LA, 2.0)
best2 = (-1, None)
for y in range(top, bot + 1):
    x0 = int(np.ceil(fa[y])) + 3
    seg = Ls2[y, x0:x0 + 38].copy()
    seg[exA[y, x0:x0 + 38]] = -1
    j = int(np.argmax(seg))
    if seg[j] > best2[0]:
        best2 = (float(seg[j]), (x0 + j, y, x0 + j - fa[y]))
shade['hisleft_same_rows_highlight'] = {'luma_smoothed': round(best2[0], 1), 'x': best2[1][0], 'y': best2[1][1],
                                        'depth_from_front_px': round(float(best2[1][2]), 1)}
R['shading'] = shade

# outline darkness along the front edge (the drawn contour line) in the bulge rows


def outline(L, fprof, y0, y1):
    v = [float(np.min(L[y, int(np.floor(fprof[y])) - 1:int(np.floor(fprof[y])) + 4])) for y in range(y0, y1 + 1)]
    return {'min_luma_mean': round(float(np.mean(v)), 1), 'min_luma_max': round(float(np.max(v)), 1)}


R['front_outline_line'] = {'hisleft': outline(LA, fa, top, bot), 'hisright': outline(LB, fb, top, bot)}

# ---------------------------------------------------------------- other left/right features


def outseam(L, rows, fprof, bprof):
    """Light vertical seam: brightest thin ridge 60-200 px behind the front edge (luma minus 15 px median)."""
    out = {}
    for y in rows:
        x0 = int(fprof[y]) + 60
        x1 = int(min(bprof[y] - 20, fprof[y] + 230))
        prof = L[y - 2:y + 3, x0:x1].mean(0)
        base = ndi.median_filter(prof, 15)
        d = prof - base
        j = int(np.argmax(d))
        out[y] = {'x': x0 + j, 'contrast': round(float(d[j]), 1), 'depth_from_front': round(float(x0 + j - fprof[y]), 1)}
    return out


seam_rows = [1300, 1400, 1500, 1600, 1700, 1800, 1900]
R['outseam'] = {'hisleft': outseam(LA, seam_rows, fa, ba), 'hisright': outseam(LB, seam_rows, fb, bb)}

# ---------------------------------------------------------------- whole-image left/right agreement
R['mirror_pixel_agreement'] = {}
for nm, (y0, y1) in {'head_60_500': (60, 500), 'torso_500_1050': (500, 1050), 'pelvis_1050_1330': (1050, 1330),
                     'legs_1330_2000': (1330, 2000), 'boots_2000_2460': (2000, 2460)}.items():
    a_, b_ = mA[y0:y1], mB[y0:y1]
    R['mirror_pixel_agreement'][nm] = {'iou_figure_mask_no_shift': round(float((a_ & b_).sum() / (a_ | b_).sum()), 3),
                                       'figure_px_hisleft': int(a_.sum()), 'figure_px_hisright': int(b_.sum())}

json.dump(R, open(OUT + '_part1.json', 'w'), indent=1, default=lambda o: o.tolist() if hasattr(o, 'tolist') else str(o))
np.savez(OUT + 'tools/_profiles.npz', ys=ys, xa=xa, xb=xb, xa_s=xa_s, xb_s=xb_s, projA=projA, projB=projB,
         top=top, pk=pk, bot=bot, wa=wa, wb=wb)
print(json.dumps({k: R[k] for k in ('anchors', 'registration', 'bulge_profile', 'profile_diff_summary')}, indent=1,
                 default=str)[:12000])
