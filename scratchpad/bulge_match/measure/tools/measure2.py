"""Part 2: hands, rips, crease tracks, front-view bulge, OG side views (numbers only). Merges into MEASURE.json."""
import json
import sys

import numpy as np
from scipy import ndimage as ndi
from scipy.signal import find_peaks

sys.path.insert(0, '.')
from common import (DISP, OG, OUT, W, H, md5, load, luma, figure_mask, front_edge, back_edge, smooth1d)

R = json.load(open(OUT + '_part1.json'))
Z = np.load(OUT + 'tools/_profiles.npz')
top, pk, bot = int(Z['top']), int(Z['pk']), int(Z['bot'])

A = load(DISP + 'clothed_hisleft.png')
B = load(DISP + 'clothed_hisright.png', mirror=True)
LA, LB = luma(A), luma(B)
fa = front_edge(A, 1000, 2100)
fb = front_edge(B, 1000, 2100)
ba = back_edge(A, 1000, 2100)
bb = back_edge(B, 1000, 2100)


# ---------------------------------------------------------------- hands and rips
def skin_parts(a):
    L = luma(a)
    ch = a.max(2) - a.min(2)
    sk = ((a[..., 0] - a[..., 2]) > 22) & (L > 95) & (a[..., 0] > 140)
    maroon = ((a[..., 0] - a[..., 2]) > 12) & (L < 90) & (a[..., 0] > 1.4 * a[..., 2] + 4)
    grey = (ch < 25) & (L > 55) & (L < 175)
    y0, y1, x0, x1 = 1050, 2010, 600, 1150
    lab, n = ndi.label(sk[y0:y1, x0:x1])
    parts = []
    for k in range(1, n + 1):
        m = lab == k
        px = int(m.sum())
        if px < 25:
            continue
        ring = ndi.binary_dilation(m, iterations=4) & ~m
        yy, xx = np.where(m)
        parts.append({'x': [int(xx.min() + x0), int(xx.max() + x0)], 'y': [int(yy.min() + y0), int(yy.max() + y0)],
                      'px': px, 'cx': float(xx.mean() + x0), 'cy': float(yy.mean() + y0),
                      'ring_maroon': round(float(maroon[y0:y1, x0:x1][ring].mean()), 2),
                      'ring_grey': round(float(grey[y0:y1, x0:x1][ring].mean()), 2), 'mask': (m, y0, x0)})
    return parts, sk


def classify(a, parts):
    L = luma(a)
    # forearm: the large component touching the top of the search band (y0=1050) with a maroon outline
    fore = max([p for p in parts if p['y'][0] <= 1052 and p['ring_maroon'] > 0.5], key=lambda p: p['px'])
    fingers = [p for p in parts if p['ring_grey'] < 0.05 and p['y'][0] > fore['y'][1] + 20]
    fy0 = min(p['y'][0] for p in fingers)
    fy1 = max(p['y'][1] for p in fingers)
    fx0 = min(p['x'][0] for p in fingers)
    fx1 = max(p['x'][1] for p in fingers)
    zone = (fx0 - 50, fore['y'][1] - 10, fx1 + 10, fy1 + 10)
    hand, rips, other = [], [], []
    for p in parts:
        if p is fore or p['y'][0] <= 1052:
            other.append(p)
            continue
        inzone = zone[0] <= p['cx'] <= zone[2] and zone[1] <= p['cy'] <= zone[3]
        if p['ring_grey'] < 0.05 or (inzone and p['ring_grey'] < 0.3):
            hand.append(p)
        else:
            rips.append(p)
    # thumb = the front-most hand component (smallest x); fingers = the others
    thumb = min(hand, key=lambda p: p['x'][0])
    fing = [p for p in hand if p is not thumb]
    out = {
        'forearm_skin_bottom_row(glove top)': fore['y'][1], 'forearm_skin_x': fore['x'],
        'thumb_skin': {'x': thumb['x'], 'y': thumb['y']},
        'finger_skin_top_row(glove bottom, median of finger tops)': int(np.median([p['y'][0] for p in fing])),
        'finger_skin_bottom_row': max(p['y'][1] for p in fing),
        'finger_skin_x': [min(p['x'][0] for p in fing), max(p['x'][1] for p in fing)],
        'finger_components': len(fing),
    }
    out['glove_length_px'] = out['finger_skin_top_row(glove bottom, median of finger tops)'] - fore['y'][1]
    return out, rips


def rip_clusters(rips, gap=10):
    if not rips:
        return []
    m = np.zeros((H, W), bool)
    for p in rips:
        mm, y0, x0 = p['mask']
        m[y0:y0 + mm.shape[0], x0:x0 + mm.shape[1]] |= mm
    lab, n = ndi.label(ndi.binary_dilation(m, iterations=gap))
    out = []
    for k in range(1, n + 1):
        sel = (lab == k) & m
        yy, xx = np.where(sel)
        wins = sum(1 for p in rips if lab[int(round(p['cy'])), int(round(p['cx']))] == k)
        out.append({'x': [int(xx.min()), int(xx.max())], 'y': [int(yy.min()), int(yy.max())],
                    'skin_px': int(sel.sum()), 'skin_windows': wins})
    return sorted(out, key=lambda d: d['y'][0])


pa, skA = skin_parts(A)
pb, skB = skin_parts(B)
hA, rA = classify(A, pa)
hB, rB = classify(B, pb)
for h_, b_ in ((hA, ba), (hB, bb)):
    y = h_['finger_skin_top_row(glove bottom, median of finger tops)'] + 10
    h_['back_edge_x_at_finger_top+10'] = round(b_[y], 1)
keys = ['forearm_skin_bottom_row(glove top)', 'finger_skin_top_row(glove bottom, median of finger tops)',
        'finger_skin_bottom_row', 'glove_length_px']
dd = {k: hA[k] - hB[k] for k in keys}
dd['thumb_top_row'] = hA['thumb_skin']['y'][0] - hB['thumb_skin']['y'][0]
dd['finger_skin_front_x'] = hA['finger_skin_x'][0] - hB['finger_skin_x'][0]
R['hands'] = {'hisleft': hA, 'hisright': hB, 'diff_hisleft_minus_hisright': dd}
R.pop('hand_skin_components_x850_1150_y1080_1560', None)
clA, clB = rip_clusters(rA), rip_clusters(rB)
R['rip_skin_windows_y1100_2010'] = {
    'hisleft_windows': len(rA), 'hisright_windows': len(rB),
    'hisleft_clusters': clA, 'hisright_clusters': clB,
    'note': ('his-left view shows his left leg (canon: 5 clusters / 7 openings), his-right view shows his right leg '
             '(canon: 3 clusters / 6 openings incl. the big knee hole); a skin window is one skin-coloured blob, so '
             'a rip crossed by threads counts several windows.')}


# ---------------------------------------------------------------- crease tracks (row valleys / ridges)
def rip_exclusion(a, sk):
    L = luma(a)
    ch = a.max(2) - a.min(2)
    grey = (L > 55) & (ch < 30)
    near = ndi.binary_dilation(sk, iterations=16)
    return ndi.binary_dilation(sk | (grey & near), iterations=5)


def tracks(L, fprof, ex, y0, y1, d0, d1, dark=True, prom=7.0):
    Ls = ndi.gaussian_filter(L, 1.2)
    pts = []
    for y in range(y0, y1 + 1):
        xf = int(np.ceil(fprof[y]))
        seg = Ls[y, xf + d0:xf + d1]
        sig = -seg if dark else seg
        pk_, pr = find_peaks(sig, prominence=prom, width=(1, 12))
        for j, p in zip(pk_, pr['prominences']):
            x = xf + d0 + j
            if not ex[y, x]:
                pts.append((y, x, x - fprof[y], float(p)))
    # link rows into tracks
    trk = []
    for y, x, dpt, p in pts:
        best = None
        for t in trk:
            ly, lx = t['pts'][-1][0], t['pts'][-1][1]
            if 0 < y - ly <= 3 and abs(x - lx) <= 3:
                if best is None or abs(x - lx) < abs(x - best['pts'][-1][1]):
                    best = t
        if best is None:
            trk.append({'pts': [(y, x, dpt, p)]})
        else:
            best['pts'].append((y, x, dpt, p))
    out = []
    for t in trk:
        P = np.array(t['pts'])
        if P[-1, 0] - P[0, 0] < 12:
            continue
        slope = np.polyfit(P[:, 0], P[:, 1], 1)[0] if len(P) > 2 else 0.0
        out.append({'rows': [int(P[0, 0]), int(P[-1, 0])], 'x': [int(P[:, 1].min()), int(P[:, 1].max())],
                    'depth_from_front': [round(float(P[:, 2].min()), 1), round(float(P[:, 2].max()), 1)],
                    'dx_per_row': round(float(slope), 2),
                    'direction': 'vertical' if abs(slope) < 0.2 else ('down-back' if slope > 0 else 'down-forward'),
                    'mean_prominence': round(float(P[:, 3].mean()), 1), 'n_rows': int(len(P))})
    return sorted(out, key=lambda d: (d['rows'][0], d['x'][0]))


exA = rip_exclusion(A, skA)
exB = rip_exclusion(B, skB)
TY0, TY1 = top - 40, bot + 30
R['crease_tracks'] = {
    'method': ('per row, luma smoothed (sigma 1.2) from 3 to 90 px inside the front edge; valleys (dark) or peaks '
               '(light) with prominence >= 7 and width 1-12 px; rip skin and frayed rims (+5 px) excluded; points '
               'linked row to row (<= 3 px apart, <= 3 rows gap); tracks spanning >= 12 rows kept. Rows %d-%d '
               '(his-right bulge top-40 to bottom+30). Same rows on both views.' % (TY0, TY1)),
    'dark': {'hisleft': tracks(LA, fa, exA, TY0, TY1, 3, 90, True), 'hisright': tracks(LB, fb, exB, TY0, TY1, 3, 90, True)},
    'light': {'hisleft': tracks(LA, fa, exA, TY0, TY1, 3, 90, False), 'hisright': tracks(LB, fb, exB, TY0, TY1, 3, 90, False)},
}
for k in ('dark', 'light'):
    R['crease_tracks'][k]['count'] = [len(R['crease_tracks'][k]['hisleft']), len(R['crease_tracks'][k]['hisright'])]
R.pop('crease_lines', None)

# near-thigh front line: the light rim line with a dark line just in front of it, absolute x 690-750


def thigh_line(L, ex, y0, y1):
    Ls = ndi.gaussian_filter(L, 1.0)
    lt, dk = [], []
    for y in range(y0, y1 + 1):
        seg = Ls[y, 690:751]
        pk_, pr = find_peaks(seg, prominence=12, width=(1, 8))
        c = [(690 + j, p) for j, p in zip(pk_, pr['prominences']) if not ex[y, 690 + j]]
        if not c:
            continue
        x, p = max(c, key=lambda t: t[1])
        d = Ls[y, x - 9:x]
        lt.append(x)
        dk.append(x - 9 + int(np.argmin(d)))
    return {'rows': [y0, y1], 'n_rows_found': len(lt), 'light_line_x_median': float(np.median(lt)) if lt else None,
            'dark_line_x_median': float(np.median(dk)) if dk else None}


R['near_thigh_front_line'] = {'hisleft': thigh_line(LA, exA, 1270, 1340), 'hisright': thigh_line(LB, exB, 1270, 1340),
                              'note': 'thin dark line + light rim line just behind it, running down the thigh front '
                                      'behind the crotch strip; x in the mirrored frame'}

# ---------------------------------------------------------------- front view bulge
F = load(DISP + 'clothed_front.png')
LF = luma(F)
LFs = ndi.gaussian_filter(LF, 1.5)
# centre seam: darkest narrow valley 800-860, rows 1215-1260
seam_x = []
for y in range(1215, 1261):
    seg = LFs[y, 800:861]
    pk_, pr = find_peaks(-seg, prominence=5, width=(1, 8))
    if len(pk_):
        j = pk_[int(np.argmax(pr['prominences']))]
        seam_x.append(800 + j)
seam = int(np.median(seam_x))
# thigh gap top at the seam
col = LF[1250:1420, seam - 3:seam + 4].mean(1)
gap_top = int(1250 + np.where(col > 120)[0][0])
# U crease: per row, the strongest valley on each side of the seam (luma smoothed sigma 2)
LFs2 = ndi.gaussian_filter(LF, 2.0)
Urows = []
for y in range(1215, gap_top):
    seg = LFs2[y, 730:931]
    pk_, pr = find_peaks(-seg, prominence=3, width=(1, 40))
    xs = 730 + pk_
    lv = [(x, p) for x, p in zip(xs, pr['prominences']) if 765 <= x <= seam - 20 and p >= 8]
    rv = [(x, p) for x, p in zip(xs, pr['prominences']) if seam + 20 <= x <= 910 and p >= 3]
    lx = max(lv, key=lambda t: t[1])[0] if lv else None
    rx = max(rv, key=lambda t: t[1])[0] if rv else None
    Urows.append({'y': y, 'left_x': int(lx) if lx is not None else None, 'right_x': int(rx) if rx is not None else None,
                  'width': int(rx - lx) if lx is not None and rx is not None else None})
widths = [(u['width'], u['y']) for u in Urows if u['width'] and 1235 <= u['y'] <= gap_top]
wmax = max(widths)
# U bottom: darkest row at the seam +-12 between 1270 and gap_top
cb = LFs[1270:gap_top, seam - 12:seam + 13].mean(1)
ubot = int(1270 + np.argmin(cb))
# top: fly J-stitch bottom = last light ridge (stitch) row near the seam (+5..+45) above 1240
stitch_rows = []
for y in range(1150, 1250):
    seg = LFs[y, seam + 3:seam + 50]
    pk_, pr = find_peaks(seg, prominence=6, width=(1, 5))
    if len(pk_):
        stitch_rows.append(y)
jbot = max(stitch_rows) if stitch_rows else None
# sheen of the mound: brightest smoothed px rows 1195-1280, x seam-60..seam+60 (excluding the seam +-3)
Lb = ndi.gaussian_filter(LF, 3.0)
reg = Lb[1195:1281, seam - 60:seam + 61].copy()
reg[:, 57:64] = 0
iy, ix = np.unravel_index(np.argmax(reg), reg.shape)
left_half = Lb[1215:1280, seam - 50:seam - 4].mean()
right_half = Lb[1215:1280, seam + 4:seam + 50].mean()
R['front_view_bulge'] = {
    'centre_seam_x': seam, 'thigh_gap_top_row_at_seam': gap_top,
    'U_crease_bottom_row_at_seam': ubot,
    'fly_J_stitch_lowest_row': jbot,
    'U_widest': {'width_px': int(wmax[0]), 'row': int(wmax[1]),
                 'left_x': next(u['left_x'] for u in Urows if u['y'] == wmax[1]),
                 'right_x': next(u['right_x'] for u in Urows if u['y'] == wmax[1])},
    'U_rows_every5': [u for u in Urows if u['y'] % 5 == 0],
    'U_width_rows_1240_1270': {str(u['y']): u['width'] for u in Urows if u['y'] in (1240, 1245, 1250, 1255, 1260, 1265, 1270)},
    'height_px(J-stitch bottom to U bottom)': (ubot - jbot) if jbot else None,
    'height_px(canon top 1205 to U bottom)': ubot - 1205,
    'centre_of_U_at_widest_row': None,
    'sheen_peak': {'x': int(seam - 60 + ix), 'y': int(1195 + iy), 'luma_smoothed': round(float(reg[iy, ix]), 1)},
    'mean_luma_rows1215_1280': {'image_left_of_seam(his right)': round(float(left_half), 1),
                                'image_right_of_seam(his left)': round(float(right_half), 1)},
    'canon_HIM_DETAILS': 'centred, x about 770-880, y about 1205-1298, about 100-120 wide x about 90 tall',
}
u = R['front_view_bulge']['U_widest']
R['front_view_bulge']['centre_of_U_at_widest_row'] = round((u['left_x'] + u['right_x']) / 2, 1)

# ---------------------------------------------------------------- OG side views: numbers only
OA = load(OG + 'clothed_hisleft.png')
OB = load(OG + 'clothed_hisright.png', mirror=True)
ofa = front_edge(OA, 1040, 1460)
ofb = front_edge(OB, 1040, 1460)
ys = np.arange(1040, 1461)
oxa = np.array([ofa[y] for y in ys])
oxb = np.array([ofb[y] for y in ys])
dxa = np.array([fa[y] for y in ys])
dxb = np.array([fb[y] for y in ys])
oxa_s, oxb_s = smooth1d(oxa, 2), smooth1d(oxb, 2)


def seg_stats(v, y0, y1):
    s = (ys >= y0) & (ys <= y1)
    return [round(float(v[s].min()), 1), round(float(v[s].max()), 1)]


og = {}
og['front_edge_x_ranges'] = {
    'hisleft_OG': {'1110_1209': seg_stats(oxa, 1110, 1209), '1210_1272': seg_stats(oxa, 1210, 1272),
                   '1273_1340': seg_stats(oxa, 1273, 1340), '1341_1460': seg_stats(oxa, 1341, 1460)},
    'hisright_OG_mirrored': {'1110_1209': seg_stats(oxb, 1110, 1209), '1210_1272': seg_stats(oxb, 1210, 1272),
                             '1273_1340': seg_stats(oxb, 1273, 1340), '1341_1460': seg_stats(oxb, 1341, 1460)},
}
# OG his-right bulge (same detector as display)
s = (ys >= 1190) & (ys <= 1340)
og['hisright_OG_most_forward'] = {'x': round(float(oxb_s[s].min()), 1), 'row': int(ys[s][np.argmin(oxb_s[s])])}
og['hisleft_OG_most_forward_1210_1340'] = {'x': round(float(oxa_s[(ys >= 1210) & (ys <= 1340)].min()), 1),
                                           'row': int(ys[(ys >= 1210) & (ys <= 1340)][np.argmin(oxa_s[(ys >= 1210) & (ys <= 1340)])])}
og['hisleft_OG_most_forward_1273_1340'] = {'x': round(float(oxa_s[(ys >= 1273) & (ys <= 1340)].min()), 1),
                                           'row': int(ys[(ys >= 1273) & (ys <= 1340)][np.argmin(oxa_s[(ys >= 1273) & (ys <= 1340)])])}
# OG thigh offset and the bulge zone below the old flap
og['OG_L_minus_R_mean_rows_1320_1460'] = round(float(np.mean((oxa - oxb)[(ys >= 1320)])), 1)
og['OG_L_minus_R_at_rows'] = {int(y): round(float(oxa[y - 1040] - oxb[y - 1040]), 1)
                              for y in (1230, 1240, 1250, 1260, 1270, 1280, 1290, 1300, 1310)}
og['OG_vs_display_front_edge_max_abs_diff'] = {
    'hisleft_rows_1273_1460': round(float(np.max(np.abs(oxa - dxa)[ys >= 1273])), 2),
    'hisright_rows_1251_1460': round(float(np.max(np.abs(oxb - dxb)[ys >= 1251])), 2),
    'hisleft_rows_1210_1272': round(float(np.max(np.abs(oxa - dxa)[(ys >= 1210) & (ys <= 1272)])), 2),
    'hisright_rows_1210_1250': round(float(np.max(np.abs(oxb - dxb)[(ys >= 1210) & (ys <= 1250)])), 2),
}
# pixel equality in the crotch box outside the fly edit
for nm, o, d, y0 in (('hisleft', OA, A, 1273), ('hisright', OB, B, 1251)):
    box = (slice(y0, 1460), slice(600, 900))
    og['OG_vs_display_pixels_differing_x600_900_rows_%d_1459_%s' % (y0, nm)] = int(np.any(o[box] != d[box], axis=2).sum())
# projection vs chord on OG (same chord rule: waistband corner row from display, thigh row 1400)
for nm, v, wrow in (('hisleft', oxa_s, R['anchors']['waistband_top_at_front_row'][0]),
                    ('hisright', oxb_s, R['anchors']['waistband_top_at_front_row'][1])):
    c = (v[wrow + 2 - 1040], wrow + 2)
    t = (v[1400 - 1040], 1400)
    dx, dy = t[0] - c[0], t[1] - c[1]
    n = np.hypot(dx, dy)
    proj = -((v - c[0]) * dy - (ys - c[1]) * dx) / n
    s2 = (ys >= 1210) & (ys <= 1340)
    og['OG_%s_max_projection_vs_chord_rows_1210_1340' % nm] = {'px': round(float(proj[s2].max()), 1),
                                                               'row': int(ys[s2][np.argmax(proj[s2])])}
og['OG_front_edge_rows_every5'] = [{'y': int(y), 'hisleft_OG': round(float(oxa[y - 1040]), 1),
                                    'hisright_OG_mx': round(float(oxb[y - 1040]), 1),
                                    'hisleft_display': round(float(dxa[y - 1040]), 1),
                                    'hisright_display_mx': round(float(dxb[y - 1040]), 1)}
                                   for y in range(1180, 1346, 5)]
R['og_numbers_only'] = og
R['og_note'] = 'OG pixels read by code only; no OG image was viewed, cropped, saved or printed.'

json.dump(R, open(OUT + 'MEASURE.json', 'w'), indent=1)
print(json.dumps({k: R[k] for k in ('hands', 'rip_skin_windows_y1100_2010', 'front_view_bulge', 'og_numbers_only')},
                 indent=1)[:9000])
print(json.dumps(R['crease_tracks'], indent=0)[:6000])
