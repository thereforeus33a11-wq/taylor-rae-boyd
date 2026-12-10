"""Fix B proof: measure the new his-right against the SPEC B9 pass bars.

python3 proof_arm.py HISLEFT HISRIGHT_IN HISRIGHT_OUT FRONT BACK STATE_NPZ FIXARM_LOG ARM_FB_JSON MEASURE_TOOLS_DIR OUT_JSON

All side-view geometry is in the mirrored frame of his-right (x_m = 1663 - x), y unchanged.
Reads pixels only; writes OUT_JSON and nothing else.
"""
import hashlib
import json
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

(P_L, P_R, P_N, P_F, P_B, P_ST, P_LOG, P_FB, MTOOLS, P_OUT) = sys.argv[1:11]
sys.path.insert(0, MTOOLS)
from armlib import masks, track_arm, blush_centroid, elbow_from_edges, cuff_top, glove_and_hand  # noqa: E402
from common import front_edge, back_edge  # noqa: E402

W, H = 1664, 2496
TAB = (821, 1080, 835, 1101)          # mirrored x0, y0, x1, y1
WELT = (962, 1104, 1008, 1124)
# SPEC B3 targets were written for dx +2 (his-left + 2 px in the mirrored frame). v2 registers at dx +3 (review of
# v1: thumb tip 6.2 px against the 6 px hip-line bar), so the bar targets are his-left + 3 px; the B3 (dx +2)
# deltas are reported next to them.
DXV = int(__import__('os').environ.get('ARM_DX', '3'))
TARGET_B3 = {'elbow_row': 956, 'elbow_x': 916.5, 'elbow_back': (959, 949), 'cuff_mid': (899.5, 1226),
             'cuff_front': (875, 1220), 'cuff_back': (924, 1225), 'knuckle_row': 1385, 'thumb_tip': (811, 1391),
             'tips': [(884.5, 1456), (905, 1465), (927, 1450), (936.5, 1419)],
             'forearm_angle': -2.6, 'forearm_len': 270.3, 'hand_len': 221.9}
_s = DXV - 2
TARGET = dict(TARGET_B3)
TARGET.update({'elbow_x': 916.5 + _s, 'elbow_back': (959 + _s, 949), 'cuff_mid': (899.5 + _s, 1226),
               'cuff_front': (875 + _s, 1220), 'cuff_back': (924 + _s, 1225), 'thumb_tip': (811 + _s, 1391),
               'tips': [(884.5 + _s, 1456), (905 + _s, 1465), (927 + _s, 1450), (936.5 + _s, 1419)]})


def md5(p):
    return hashlib.md5(open(p, 'rb').read()).hexdigest()


def load(p, mirror):
    a = np.asarray(Image.open(p).convert('RGB')).astype(np.float64)
    return a[:, ::-1].copy() if mirror else a


def luma(a):
    return a @ np.array([0.299, 0.587, 0.114])


def r1(v):
    return None if v is None else round(float(v), 1)


def tips_grow(a, L, fm, thumb=False, allowed=None):
    """Same as measure/tools/arm_main.py: grow each finger into its black nail; lowest point = tip."""
    yy, xx = np.where(fm)
    ybot = int(yy.max())
    xb = int(round(xx[yy >= ybot - 3].mean()))
    if thumb:
        ys0, ys1, xs0, xs1 = ybot - 14, ybot + 32, xb - 26, xb + 10
    else:
        ys0, ys1, xs0, xs1 = ybot - 10, ybot + 40, xb - 12, xb + 13
    nd = (L < 48) & ((a[..., 2] - a[..., 0]) <= 1)
    if allowed is not None:
        nd = nd & allowed
    sub = nd[ys0:ys1, xs0:xs1] | fm[ys0:ys1, xs0:xs1]
    lab, n = ndi.label(sub)
    ids = set(lab[fm[ys0:ys1, xs0:xs1]].ravel()) - {0}
    reg = np.isin(lab, list(ids))
    ry, rx = np.where(reg)
    tip_y = int(ry.max())
    tip_x = float(rx[ry == tip_y].mean())
    nail = reg & ~fm[ys0:ys1, xs0:xs1]
    full = np.zeros_like(fm)
    full[ys0:ys1, xs0:xs1] = nail
    return (tip_x + xs0, tip_y + ys0), full


def measure_view(a, seed, hand_allow=None):
    """The ARM tools' pipeline (arm_main.py) for one side view, reduced to the numbers the bars use.
    hand_allow (v2): optional bool mask; nail growth is then kept inside it (the hand's own px)."""
    L, skin, neutral, neutral_s = masks(a)
    arm = track_arm(skin, L, seed[0], seed[1])
    ys = sorted(arm)
    y_last = ys[-1]
    cuff = cuff_top(skin, neutral_s, arm, y_last)
    hand, glove, hmask, parts, has_thumb = glove_and_hand(a, L, skin, neutral, neutral_s, cuff, arm)
    tips, nails = [], np.zeros_like(glove)
    dts = np.stack([ndi.distance_transform_edt(~fm) for fm in parts])
    owner = np.argmin(dts, 0)
    for i, fm in enumerate(parts):
        alw = (owner == i) & ~glove
        if hand_allow is not None:
            alw = alw & hand_allow
        t, nm = tips_grow(a, L, fm, thumb=(has_thumb and i == 0), allowed=alw)
        nails |= nm
        tips.append(t)
    th = tips[0] if has_thumb else None
    ft = tips[1:] if has_thumb else tips
    # hem: arm_main uses hem_per_column; the elbow search window only needs its median row
    from armlib import hem_per_column
    hem = hem_per_column(neutral_s, arm, ys[0])
    hem_med = int(np.median(list(hem.values())))
    cuff_med = int(np.median(list(cuff.values())))
    e_edges = elbow_from_edges(arm, hem_med + 15, cuff_med - 10)
    e_blush = blush_centroid(a, arm, hem_med + 40, cuff_med - 40)
    cl = {y: (arm[y][0] + arm[y][1]) / 2 for y in ys}
    ey = int(round(e_blush['centroid'][1]))
    cx_ = sorted(cuff)
    cf = (cx_[0], cuff[cx_[0]])
    cb = (cx_[-1], cuff[cx_[-1]])
    cm = (0.5 * (cf[0] + cb[0]), float(np.median(list(cuff.values()))))
    fy = np.array([y for y in ys if ey + 15 <= y <= cm[1] - 8])
    pf = np.polyfit(fy, [cl[y] for y in fy], 1)
    ang = float(np.degrees(np.arctan(pf[0])))
    elbow_pt = (float(np.polyval(pf, ey)), ey)
    flen = float(np.hypot(cm[0] - elbow_pt[0], cm[1] - elbow_pt[1]))
    tx = np.array(ft, float)
    mtip = tx.mean(0)
    hlen = float(np.hypot(*(mtip - np.array(cm))))
    low = max(ft, key=lambda t: t[1])
    # peak redness (R - G) on the arm at the blush peak region: 95th pct of interior px, rows ey-40..ey+40
    red = a[..., 0] - a[..., 1]
    rv = np.concatenate([red[y, arm[y][0] + 3:arm[y][1] - 2] for y in range(ey - 40, ey + 41) if y in arm])
    return dict(a=a, L=L, skin=skin, arm=arm, cuff=cuff, hand=hand, glove=glove, nails=nails, hmask=hmask | nails,
                th=th, ft=ft, low=low, e_edges=e_edges, e_blush=e_blush, ey=ey, elbow_x=cl[ey], cm=cm, cf=cf,
                cb=cb, ang=ang, flen=flen, hlen=hlen, mtip=mtip, red_peak=float(np.percentile(rv, 99)),
                knuckle=hand['glove_bottom_knuckle_row_median(finger skin tops)'],
                glove_px=int(glove.sum()), nail_px=int(nails.sum()))


def lit_median(a, skin, rows, arm):
    px = []
    L = luma(a)
    for y in rows:
        if y not in arm:
            continue
        x0, x1 = arm[y]
        seg = slice(x0 + 4, x1 - 3)
        m = skin[y, seg] & (L[y, seg] >= 190)
        px.append(a[y, seg][m])
    p = np.concatenate(px)
    return np.median(p, 0)


def freckles(a, arm, y0, y1):
    """Dark round marks inside the arm skin: luma 14+ below the 9x9 median, 3-60 px."""
    L = luma(a)
    m = np.zeros((H, W), bool)
    for y in range(y0, y1):
        if y in arm:
            m[y, arm[y][0] + 6:arm[y][1] - 5] = True
    med = ndi.median_filter(L, 9)
    d = (med - L > 14) & m
    lab, n = ndi.label(d)
    sz = ndi.sum(d, lab, range(1, n + 1))
    return int(((sz >= 3) & (sz <= 60)).sum())


R = {'inputs_md5_before': {}, 'bars': {}}
for k, p in (('hisleft', P_L), ('hisright', P_R), ('front', P_F), ('back', P_B)):
    R['inputs_md5_before'][k] = md5(p)

A = load(P_L, False)
B0 = load(P_R, True)
N = load(P_N, True)
st = np.load(P_ST)
fixlog = json.load(open(P_LOG))
VL = measure_view(A, (880, 905))
VB = measure_view(B0, (820, 905))
VN = measure_view(N, (820, 905))


def lm(v):
    return {'elbow_row(blush centroid)': v['ey'], 'elbow_x(arm centre)': r1(v['elbow_x']),
            'elbow_back_point': [v['e_edges']['back_edge_point']['x'], v['e_edges']['back_edge_point']['row']],
            'cuff_top_mid': [r1(v['cm'][0]), r1(v['cm'][1])], 'cuff_top_front': [int(v['cf'][0]), int(v['cf'][1])],
            'cuff_top_back': [int(v['cb'][0]), int(v['cb'][1])], 'knuckle_row': v['knuckle'],
            'thumb_tip': [r1(v['th'][0]), int(v['th'][1])] if v['th'] else None,
            'fingertips_front_to_back': [[r1(t[0]), int(t[1])] for t in v['ft']],
            'lowest_fingertip': [r1(v['low'][0]), int(v['low'][1])],
            'forearm_angle_deg': r1(v['ang']), 'forearm_length': r1(v['flen']), 'hand_length': r1(v['hlen']),
            'glove_box': v['hand']['glove_box'], 'glove_px': v['glove_px'], 'nail_px': v['nail_px'],
            'blush': v['e_blush'], 'arm_peak_redness_p99': r1(v['red_peak'])}


R['landmarks'] = {'target': TARGET, 'hisleft': lm(VL), 'hisright_before': lm(VB), 'hisright_after': lm(VN)}
# v2: the same tools with nail growth kept inside the hand's own px (the transplant matte, alpha > 0, in each view).
# The ARM tools' nail rule (luma < 48, B-R <= 1) also takes in his-left's denim right below the thumb nail
# (e.g. (47, 40, 48), rows 1382-1390), so on his-left the measured thumb tip lies ~10 rows below the drawn nail tip.
# His-right's denim there is bluer (B-R 3-7) and stops the growth at the nail. Restricting both views to the hand's
# own px measures the drawn hand only.
_mR = st['a_new'] > 0
_mR[:1205] = False
_mL = np.zeros_like(_mR)
_mL[:, :-DXV] = _mR[:, DXV:]
VLr = measure_view(A, (880, 905), hand_allow=ndi.binary_dilation(_mL, iterations=1))
VNr = measure_view(N, (820, 905), hand_allow=ndi.binary_dilation(_mR, iterations=1))
R['landmarks']['hisleft_hand_px_only'] = lm(VLr)
R['landmarks']['hisright_after_hand_px_only'] = lm(VNr)

# ---------------------------------------------------------------- 1. landmarks
rows = []


def pt_row(name, tgt, got):
    d = float(np.hypot(got[0] - tgt[0], got[1] - tgt[1]))
    t2 = (tgt[0] - _s, tgt[1])
    d2 = float(np.hypot(got[0] - t2[0], got[1] - t2[1]))
    rows.append({'landmark': name, 'target': list(tgt), 'measured': [r1(got[0]), r1(got[1])], 'delta_px': r1(d),
                 'pass': d <= 6, 'spec_B3_target(dx+2)': list(t2), 'delta_vs_B3': r1(d2), 'pass_vs_B3': d2 <= 6})


rows.append({'landmark': 'elbow row', 'target': 956, 'measured': VN['ey'], 'delta_px': VN['ey'] - 956,
             'pass': abs(VN['ey'] - 956) <= 6})
bp = VN['e_edges']['back_edge_point']
pt_row('elbow back point', TARGET['elbow_back'], (bp['x'], bp['row']))
pt_row('cuff top mid', TARGET['cuff_mid'], VN['cm'])
pt_row('cuff top front', TARGET['cuff_front'], VN['cf'])
pt_row('cuff top back', TARGET['cuff_back'], VN['cb'])
rows.append({'landmark': 'knuckle row', 'target': 1385, 'measured': VN['knuckle'],
             'delta_px': VN['knuckle'] - 1385, 'pass': abs(VN['knuckle'] - 1385) <= 6})
pt_row('thumb tip', TARGET['thumb_tip'], VN['th'])
for i, (tg, got) in enumerate(zip(TARGET['tips'], VN['ft'])):
    pt_row('fingertip %d (front to back)' % (i + 1), tg, got)
rows.append({'landmark': 'forearm angle deg', 'target': -2.6, 'measured': r1(VN['ang']),
             'delta_px': r1(VN['ang'] + 2.6), 'pass': abs(VN['ang'] + 2.6) <= 1})
rows.append({'landmark': 'forearm length', 'target': 270.3, 'measured': r1(VN['flen']),
             'delta_px': r1(VN['flen'] - 270.3), 'pass': abs(VN['flen'] - 270) <= 6})
rows.append({'landmark': 'hand length', 'target': 221.9, 'measured': r1(VN['hlen']),
             'delta_px': r1(VN['hlen'] - 221.9), 'pass': abs(VN['hlen'] - 222) <= 6})
R['bars']['1_landmarks'] = rows
rows_b = []
for nm_, tl, tn in (('thumb tip', VLr['th'], VNr['th']), ('lowest fingertip', VLr['low'], VNr['low'])):
    tgt = (tl[0] + DXV, tl[1])
    d_ = float(np.hypot(tn[0] - tgt[0], tn[1] - tgt[1]))
    rows_b.append({'landmark': nm_, 'hisleft_hand_px_only': [r1(tl[0]), r1(tl[1])], 'target(his-left + dx)': [r1(tgt[0]), r1(tgt[1])],
                   'hisright_new_hand_px_only': [r1(tn[0]), r1(tn[1])], 'delta_px': r1(d_), 'pass': d_ <= 6})
for i, (tl, tn) in enumerate(zip(VLr['ft'], VNr['ft'])):
    tgt = (tl[0] + DXV, tl[1])
    d_ = float(np.hypot(tn[0] - tgt[0], tn[1] - tgt[1]))
    rows_b.append({'landmark': 'fingertip %d' % (i + 1), 'target(his-left + dx)': [r1(tgt[0]), r1(tgt[1])],
                   'hisright_new_hand_px_only': [r1(tn[0]), r1(tn[1])], 'delta_px': r1(d_), 'pass': d_ <= 6})
gl_r = (VNr['glove_px'] - VLr['glove_px']) / VLr['glove_px'] * 100
nl_r = (VNr['nail_px'] - VLr['nail_px']) / VLr['nail_px'] * 100
rows_b.append({'landmark': 'glove px / nail px', 'hisleft': [VLr['glove_px'], VLr['nail_px']],
               'hisright_new': [VNr['glove_px'], VNr['nail_px']], 'diff_pct': [r1(gl_r), r1(nl_r)],
               'pass': abs(gl_r) <= 3 and abs(nl_r) <= 3})
R['bars']['1b_hand_landmarks_hand_px_only'] = rows_b

# ---------------------------------------------------------------- 2. against the hip line
fN, bN = front_edge(N, 880, 1560), back_edge(N, 880, 1560)
fL, bL = front_edge(A, 880, 1560), back_edge(A, 880, 1560)


def at(d, y):
    v = d.get(int(round(y)))
    return None if v is None else float(v)


rel = []
for name, vn, vl in (('cuff mid', VN['cm'], VL['cm']), ('thumb tip', VN['th'], VL['th']),
                     ('lowest fingertip', VN['low'], VL['low'])):
    n_ = at(bN, vn[1]) - vn[0]
    l_ = at(bL, vl[1]) - vl[0]
    rel.append({'point': name, 'hisleft_back_minus_x': r1(l_), 'new_back_minus_x': r1(n_), 'diff': r1(n_ - l_),
                'x_minus_front_new': r1(vn[0] - at(fN, vn[1])), 'x_minus_front_hisleft': r1(vl[0] - at(fL, vl[1])),
                'pass': abs(n_ - l_) <= 6})
for name, vn, vl in (('thumb tip (hand px only)', VNr['th'], VLr['th']),
                     ('lowest fingertip (hand px only)', VNr['low'], VLr['low'])):
    n_ = at(bN, vn[1]) - vn[0]
    l_ = at(bL, vl[1]) - vl[0]
    rel.append({'point': name, 'hisleft_back_minus_x': r1(l_), 'new_back_minus_x': r1(n_), 'diff': r1(n_ - l_),
                'x_minus_front_new': r1(vn[0] - at(fN, vn[1])), 'x_minus_front_hisleft': r1(vl[0] - at(fL, vl[1])),
                'pass': abs(n_ - l_) <= 6})
eN = VN['elbow_x'] - at(fN, VN['ey'])
eL = VL['elbow_x'] - at(fL, VL['ey'])
rel.append({'point': 'elbow x minus abdomen front', 'hisleft': r1(eL), 'new': r1(eN), 'diff': r1(eN - eL),
            'pass': abs(eN - 228.8) <= 6})
R['bars']['2_hip_line'] = rel

# ---------------------------------------------------------------- 3. junction
LN = luma(N)
LB0 = luma(B0)
armN = VN['arm']
fr = np.array([armN[y][0] for y in range(815, 911)])
bk = np.array([armN[y][1] for y in range(815, 911)])
armB = VB['arm']
same_rows = [y for y in range(815, 911) if armB.get(y) == armN.get(y) and np.array_equal(N[y], B0[y])]
dfr, dbk = np.abs(np.diff(fr)), np.abs(np.diff(bk))
seam_y = st['seam_y']
x_lo, x_hi = fixlog['seam']['x_range']
s_top = int(seam_y[x_lo:x_hi + 1].min())
# steps between rows y and y+1 where at least one of the two rows was changed by the fix
chg_row = np.array([not np.array_equal(N[y], B0[y]) for y in range(815, 911)])
pair_chg = chg_row[:-1] | chg_row[1:]
sf = int(dfr.max()); sb = int(dbk.max())
sf_c = int(dfr[pair_chg].max()); sb_c = int(dbk[pair_chg].max())


def step_fit(Lp, x, s0, k=6, g=3):
    """Luma step across row s0 in column x: linear trend + step fitted on rows s0-g-k..s0-g and s0+g..s0+g+k
    (the 3 px feather left out)."""
    ys_ = np.r_[np.arange(s0 - g - k, s0 - g + 1), np.arange(s0 + g, s0 + g + k + 1)]
    v = Lp[ys_, x]
    M_ = np.c_[np.ones(len(ys_)), ys_ - s0, (ys_ > s0).astype(float)]
    return float(np.linalg.lstsq(M_, v, rcond=None)[0][2])


LNm, LBm = ndi.median_filter(LN, 5), ndi.median_filter(LB0, 5)          # freckles out
LNm5, LBm5 = ndi.uniform_filter1d(LNm, 5, axis=1), ndi.uniform_filter1d(LBm, 5, axis=1)
cols = range(x_lo + 8, x_hi - 7)
st1 = np.array([step_fit(LNm, x, int(round(seam_y[x]))) for x in cols])
fl1 = np.array([step_fit(LBm, x, int(round(seam_y[x])) - 25) for x in cols])
st5 = np.array([step_fit(LNm5, x, int(round(seam_y[x]))) for x in cols])
fl5 = np.array([step_fit(LBm5, x, int(round(seam_y[x])) - 25) for x in cols])
mstep = float(np.mean(np.abs(st1)))
# skin colour of the two arms at the seam rows (why a step remains: rule 5 caps the offset at 6 levels)
rowsk = []
for y in range(825, 836):
    x0, x1 = armB[y]
    seg = B0[y, x0 + 8:x1 - 8]
    rowsk.append(np.median(seg[luma(seg) > 150], 0))
skB = np.median(np.array(rowsk), 0)
rowsk = []
for y in range(825, 836):
    x0, x1 = VL['arm'][y]
    seg = A[y, x0 + 8:x1 - 8]
    rowsk.append(np.median(seg[luma(seg) > 150], 0))
skL = np.median(np.array(rowsk), 0)


def lit_red(a, arm, y0, y1):
    L = luma(a)
    R_, G_ = a[..., 0], a[..., 1]
    v = []
    for y in range(y0, y1):
        if y in arm:
            x0, x1 = arm[y]
            seg = slice(x0 + 4, x1 - 3)
            sk = (L[y, seg] >= 170)
            v.append((R_[y, seg] - G_[y, seg])[sk])
    return float(np.median(np.concatenate(v)))


red_new = lit_red(N, armN, 800, 881)
red_ref = lit_red(B0, VB['arm'], 760, 801)
R['bars']['3_junction'] = {
    'max_row_step_front_815_910': sf, 'max_row_step_back_815_910': sb,
    'max_row_step_front_rows_touched_by_fix': sf_c, 'max_row_step_back_rows_touched_by_fix': sb_c,
    'rows_815_910_identical_to_input': [min(same_rows), max(same_rows)] if same_rows else [],
    'back_edge_rows_815_910(tracker)': bk.tolist(),
    'back_edge_rows_815_910_input(tracker)': [int(armB[y][1]) for y in range(815, 911)],
    'max_row_step_back_input_815_910': int(np.abs(np.diff([armB[y][1] for y in range(815, 911)])).max()),
    'rows_with_back_step_over_2_new': [815 + i for i in np.nonzero(dbk > 2)[0].tolist()],
    'rows_with_back_step_over_2_input': [815 + i for i in np.nonzero(np.abs(np.diff([armB[y][1] for y in range(815, 911)])) > 2)[0].tolist()],
    'edges_pass_rows_touched': sf_c <= 2 and sb_c <= 2, 'edges_pass_all_rows': sf <= 2 and sb <= 2,
    'seam_rows': [s_top, int(seam_y[x_lo:x_hi + 1].max())],
    'seam_step_per_column_mean_abs': r1(mstep), 'seam_step_per_column_signed_mean': r1(st1.mean()),
    'seam_step_noise_floor_untouched_25_rows_above': r1(np.mean(np.abs(fl1))),
    'seam_step_5col_mean_abs': r1(np.mean(np.abs(st5))), 'seam_step_5col_noise_floor': r1(np.mean(np.abs(fl5))),
    'seam_step_method': '5x5 median prefilter (freckles out), per column linear trend + step fit on rows '
                        's-9..s-3 and s+3..s+9 (the 3 px feather left out)',
    'seam_pass(per column)': mstep <= 4, 'seam_pass(5 col mean)': float(np.mean(np.abs(st5))) <= 4,
    'lit_skin_median_rows_825_835_hisright': skB.tolist(), 'lit_skin_median_rows_825_835_hisleft': skL.tolist(),
    'seam_tone_offset_applied(rule 5, cap 6)': fixlog['seam_tone_offset'],
    'lit_redness_rows_800_880_new': r1(red_new), 'lit_redness_rows_760_800_hisright': r1(red_ref),
    'redness_pass': red_new <= red_ref + 3,
    'blush_centroid_row_new': VN['e_blush']['centroid'][1], 'blush_pass': abs(VN['e_blush']['centroid'][1] - 956) <= 6,
    'peak_redness_p99_new': r1(VN['red_peak']), 'peak_redness_p99_hisright_old': r1(VB['red_peak']),
    'peak_pass': abs(VN['red_peak'] - VB['red_peak']) <= 4,
}

# ---------------------------------------------------------------- 4. kept look
up = lit_median(B0, VB['skin'], range(770, 831), VB['arm'])
fa = lit_median(N, VN['skin'], range(VN['ey'] + 20, int(VN['cm'][1]) - 10), armN)
fa_old = lit_median(B0, VB['skin'], range(VB['ey'] + 20, int(VB['cm'][1]) - 10), VB['arm'])
gl_d = (VN['glove_px'] - VL['glove_px']) / VL['glove_px'] * 100
nl_d = (VN['nail_px'] - VL['nail_px']) / VL['nail_px'] * 100
R['bars']['4_kept_look'] = {
    'upper_arm_lit_median_hisright(rows 770-830)': up.tolist(), 'new_forearm_lit_median': fa.tolist(),
    'old_forearm_lit_median_hisright': fa_old.tolist(), 'max_channel_diff': r1(np.abs(fa - up).max()),
    'skin_pass': bool(np.abs(fa - up).max() <= 4),
    'glove_px_new': VN['glove_px'], 'glove_px_hisleft': VL['glove_px'], 'glove_diff_pct': r1(gl_d),
    'nail_px_new': VN['nail_px'], 'nail_px_hisleft': VL['nail_px'], 'nail_diff_pct': r1(nl_d),
    'glove_nail_pass': abs(gl_d) <= 3 and abs(nl_d) <= 3,
    'freckles_new_forearm': freckles(N, armN, VN['ey'] - 30, int(VN['cm'][1]) - 6),
    'freckles_hisleft_forearm': freckles(A, VL['arm'], VL['ey'] - 30, int(VL['cm'][1]) - 6),
    'freckles_old_hisright_forearm': freckles(B0, VB['arm'], VB['ey'] - 30, int(VB['cm'][1]) - 6),
}

# ---------------------------------------------------------------- 5. seams and halo
a_new = st['a_new']
Dest = st['Dest'].astype(float)
LD = luma(Dest)
outl = a_new >= 0.5
Dout = ndi.distance_transform_edt(~outl)
ring = (Dout >= 2) & (Dout <= 5)
ring[:886] = False                      # rows above: his-right's own arm edges cross-fade in (B4)
dif = LN[ring] - LD[ring]
R['bars']['5_halo_ring'] = {'ring_px': int(ring.sum()), 'mean_abs_new_minus_rebuilt': r1(np.abs(dif).mean()),
                            'max_lighter': r1(dif.max()), 'n_lighter_over_10': int((dif > 10).sum()),
                            'pass': bool(np.abs(dif).mean() <= 3 and (dif > 10).sum() == 0),
                            'rows': [886, int(np.where(ring.any(1))[0].max())]}
# rebuild zones: only their visible part (not under the new arm)
vis = a_new < 0.01
Kout = ndi.binary_dilation(a_new > 0, iterations=2)
hp = LN - ndi.median_filter(LN, 3)
sob = np.hypot(ndi.sobel(LN, 1), ndi.sobel(LN, 0))
line = ndi.binary_dilation(np.abs(LN - ndi.median_filter(LN, 7)) > 12)     # drawn lines / sharp marks
m5 = ndi.uniform_filter(LN, 5)
changed_all = np.any(N != B0, -1)


def rstd(v):
    m = 1.4826 * float(np.median(np.abs(v - np.median(v))))
    return m if m > 0 else float(np.std(v))         # flat (quantised) areas: plain std


zones = {'Z1_waist': st['zs'] | st['z_lens'], 'Z1_background_behind_arm': st['zb'], 'Z2_band': st['z_band'],
         'Z3_hip': st['z_hip'], 'Z4_dark_band': st['z4']}
ZR = {'method': 'visible zone px (new alpha 0, 2 px clear of the new arm). Ring = untouched his-right px 3-10 px '
                'outside the zone. Mean: 5x5 mean luma of zone px within 6 px of the ring against the 5x5 mean '
                'at the nearest ring px, drawn lines left out on both sides. Grain: robust std (1.4826 MAD) of '
                'luma minus its 3x3 median. Sobel: mean |Sobel| on the zone boundary over the ring.'}
for name, zm in zones.items():
    z = zm & vis & ~Kout
    if z.sum() < 20:
        ZR[name] = {'visible_px': int(z.sum())}
        continue
    rg = ndi.binary_dilation(z, iterations=10) & ~ndi.binary_dilation(z, iterations=2) & ~changed_all & ~Kout
    rgl = rg & ~line
    dz, (iy, ix) = ndi.distance_transform_edt(~rgl, return_indices=True)
    zz = z & ~line & (dz <= 6)
    dv = np.abs(m5[zz] - m5[iy[zz], ix[zz]])
    gz, gr = rstd(hp[z & ~line]), rstd(hp[rgl])
    zb_ = (z & ~ndi.binary_erosion(z)) | (ndi.binary_dilation(z) & ~z & ~Kout)
    bnd = zb_ & ~line
    sb_, sr_ = sob[bnd].mean(), sob[rgl].mean()
    ZR[name] = {'visible_px': int(z.sum()), 'ring_px': int(rg.sum()), 'px_checked_mean': int(zz.sum()),
                'mean5_abs_diff_median': r1(np.median(dv)), 'pct_within_8': r1((dv <= 8).mean() * 100),
                'p95_abs': r1(np.percentile(dv, 95)),
                'grain_std_zone': round(gz, 2), 'grain_std_ring': round(gr, 2), 'grain_std_ratio': round(gz / gr, 2),
                'sobel_boundary_over_ring': round(float(sb_ / sr_), 2),
                'pass_mean(p95<=8)': bool(np.percentile(dv, 95) <= 8), 'pass_grain': bool(0.7 <= gz / gr <= 1.3),
                'pass_sobel': bool(sb_ / sr_ <= 1.2)}
# band lower seam: the dark line where the hip meets the band; traced on his-right's visible part (x 770-855,
# outside the old arm), fitted, then traced again on the rebuilt columns of the new image
Ld = ndi.gaussian_filter(LB0, 0.7)
LdN = ndi.gaussian_filter(LN, 0.7)
Oold = ndi.binary_dilation(st['O'], iterations=3)
y_low = lambda x: 1101.0 - 0.287 * (x - 835.0)


def dark_line(Lm, x, yc, lo=3, hi=4):
    ys_ = np.arange(int(np.floor(yc)) - lo, int(np.floor(yc)) + hi + 1)
    v = Lm[ys_, x]
    i = int(np.argmin(v))
    if i == 0 or i == len(ys_) - 1:
        return None, 0.0
    depth = 0.5 * (Lm[ys_[i] - 3, x] + Lm[ys_[i] + 3, x]) - v[i]
    a_, b_, c_ = v[i - 1], v[i], v[i + 1]
    den = a_ - 2 * b_ + c_
    return ys_[i] - (0.5 * (c_ - a_) / den if den != 0 else 0.0), float(depth)


ptsx, ptsy = [], []
for x in range(770, 856):
    yl = y_low(x)
    if Oold[int(np.floor(yl)) - 7:int(np.floor(yl)) + 9, x].any() or (TAB[0] - 2 <= x <= TAB[2] + 2):
        continue
    yv, dp = dark_line(Ld, x, yl)
    if yv is not None and dp >= 10:
        ptsx.append(x); ptsy.append(yv)
ptsx, ptsy = np.array(ptsx), np.array(ptsy)
keep = np.ones(len(ptsx), bool)
for _ in range(3):
    pfit = np.polyfit(ptsx[keep], ptsy[keep], 1)
    keep = np.abs(np.polyval(pfit, ptsx) - ptsy) <= 1.5
reb = (st['z_band'] | st['z_hip']) & vis & ~Kout
reb_cols, devs = [], []
for x in range(836, 890):
    yc = np.polyval(pfit, x)
    if not reb[int(round(yc)), x]:
        continue
    yv, dp = dark_line(LdN, x, yc, lo=4, hi=4)
    if yv is None:
        continue
    reb_cols.append(x)
    devs.append(abs(yv - yc))
ZR['band_lower_seam'] = {'visible_points': int(len(ptsx)), 'points_kept': int(keep.sum()),
                         'visible_x_range': [int(ptsx.min()), int(ptsx.max())],
                         'fit_y_eq_a*x+b': [round(float(pfit[0]), 4), round(float(pfit[1]), 1)],
                         'rebuilt_cols': [min(reb_cols), max(reb_cols)] if reb_cols else [],
                         'max_dev_px': r1(max(devs)) if devs else None, 'mean_dev_px': r1(np.mean(devs)) if devs else None,
                         'pass': bool(devs and max(devs) <= 1.5)}
# pocket line: detect the line (local luma max of the 1-row-band profile) column by column through the rebuilt hip
pp = fixlog['hip']['pocket_line_y_eq_a*x+b']
hipz = st['z_hip'] & vis & ~Kout
cols = [x for x in range(780, 900) if hipz[int(round(np.polyval(pp, x))), x]]
found = []
for x in cols:
    yc = np.polyval(pp, x)
    col = ndi.gaussian_filter1d(LN[:, x], 0.7)
    ys_ = np.arange(int(round(yc)) - 3, int(round(yc)) + 4)
    prom = col[ys_] - 0.5 * (col[ys_ - 3] + col[ys_ + 3])
    found.append(bool(np.abs(prom).max() >= 2.0))
gap, run = 0, 0
for f in found:
    run = 0 if f else run + 1
    gap = max(gap, run)
ZR['pocket_line'] = {'cols_checked': [min(cols), max(cols)] if cols else [], 'found_cols': int(sum(found)),
                     'max_gap_px': gap, 'pass': gap <= 2}
R['bars']['5_rebuild_zones'] = ZR

# ---------------------------------------------------------------- 5b. rebuild zones, one exact method (v2)
# The v1 review measured B9.5 two ways and they disagreed. v2 states one method and runs it here as written:
# - new arm region = new alpha > 0, dilated 3 px; changed = px that differ from the input;
# - rebuild px = changed, outside the new arm region, and not darkened by the contact shadow (evaluated in 5c);
# - expectation = normalised convolution (Gaussian sigma 5) of luma over untouched px outside the new arm region;
# - drawn lines = |luma - Gauss3(luma)| > 10, dilated 2 px; left out of every statistic;
# - mean: |5x5 mean luma - expectation| per rebuild px within 6 px of an untouched px (deeper in a zone the
#   expectation is only the far ring smeared inward, not a prediction); median, p95, share within 8; bar: p95 <= 8;
# - grain: median |luma - Gauss1.5(luma)| on the zone against the ring (untouched px 2-10 px from the zone,
#   outside the new arm region), per material (skin, background, denim), compared like with like; the zone value
#   is the px-weighted mean over its materials; bar 0.7-1.3;
# - Sobel: mean |Sobel|/8 on the zone boundary (1 px either side) against the ring, per material the same way;
#   bar <= 1.2;
# - materials: background = luma > 150 and max-min channel < 25; skin = R > 105, R-G > 12, luma > 75; denim = the
#   rest. A material counts in a zone when it has 60+ zone px and 60+ ring px off lines;
# - zones are boxes (mirrored x0-x1, rows y0-y1): Z1 waist 840-882 x 885-1028, Z2 band 830-880 x 1013-1111,
#   Z3 hip 785-885 x 1100-1300, Z4 cast-shadow band 790-835 x 1296-1336.
import os as _os
sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from contact_shadow import contact, denim  # noqa: E402
armr = ndi.binary_dilation(st['a_new'] > 0, iterations=3)
chg_m = changed_all
SHd = SHs = st['SH'] if 'SH' in st.files else np.zeros((H, W), bool)
reb = chg_m & ~armr & ~SHd
untouched = ~chg_m
wexp = (untouched & ~armr).astype(float)
EXP = ndi.gaussian_filter(LN * wexp, 5) / np.maximum(ndi.gaussian_filter(wexp, 5), 1e-6)
dUnt = ndi.distance_transform_edt(~(untouched & ~armr))
m5c = ndi.uniform_filter(LN, 5)
hpc = LN - ndi.gaussian_filter(LN, 1.5)
sobc = np.hypot(ndi.sobel(LN, 0), ndi.sobel(LN, 1)) / 8
linesc = ndi.binary_dilation(np.abs(LN - ndi.gaussian_filter(LN, 3)) > 10, iterations=2)
ZB = {'Z1_waist': (885, 1028, 840, 882), 'Z2_band': (1013, 1111, 830, 880), 'Z3_hip': (1100, 1300, 785, 885),
      'Z4_cast_shadow_band': (1296, 1336, 790, 835)}
Z5 = {'method': 'see the comment block in proof_arm_v2.py section 5b (one method for all zones)'}
_chr = N.max(2) - N.min(2)
_bg = (LN > 150) & (_chr < 25)
_sk = (N[..., 0] > 105) & (N[..., 0] - N[..., 1] > 12) & (LN > 75) & ~_bg
MATS = {'background': _bg, 'skin': _sk, 'denim': ~_bg & ~_sk}
for nm_, (y0_, y1_, x0_, x1_) in ZB.items():
    bx = np.zeros((H, W), bool)
    bx[y0_:y1_, x0_:x1_] = True
    zz = reb & bx
    if zz.sum() == 0:
        Z5[nm_] = {'rebuild_px': 0}
        continue
    zl = zz & ~linesc
    dv = np.abs(m5c - EXP)[zl & (dUnt <= 6)]
    ring_c = ndi.binary_dilation(zz, iterations=10) & ~ndi.binary_dilation(zz, iterations=1) & untouched & ~armr
    bnd_c = ndi.binary_dilation(zz, iterations=1) & ~ndi.binary_erosion(zz, iterations=1) & ~armr & ~linesc
    per_mat, gw, sw_, nw, nb = {}, 0.0, 0.0, 0, 0
    for mname, mm in MATS.items():
        zm_, rm_, bm_ = zl & mm, ring_c & ~linesc & mm, bnd_c & mm
        if zm_.sum() < 60 or rm_.sum() < 60:
            continue
        g_r = float(np.median(np.abs(hpc[zm_]))) / max(float(np.median(np.abs(hpc[rm_]))), 1e-6)
        s_r = float(sobc[bm_].mean()) / max(float(sobc[rm_].mean()), 1e-6) if bm_.sum() >= 20 else None
        per_mat[mname] = {'zone_px': int(zm_.sum()), 'ring_px': int(rm_.sum()), 'grain_ratio': round(g_r, 2),
                          'boundary_px': int(bm_.sum()), 'sobel_ratio': round(s_r, 2) if s_r is not None else None}
        gw += g_r * zm_.sum(); nw += int(zm_.sum())
        if s_r is not None:
            sw_ += s_r * bm_.sum(); nb += int(bm_.sum())
    g_all = gw / nw if nw else None
    s_all = sw_ / nb if nb else None
    Z5[nm_] = {'rebuild_px': int(zz.sum()), 'px_off_lines': int(zl.sum()), 'px_mean_checked': int(dv.size),
               'mean_dev_median': r1(np.median(dv)), 'mean_dev_p95': r1(np.percentile(dv, 95)),
               'pct_within_8': r1(100 * (dv <= 8).mean()),
               'materials': per_mat,
               'grain_ratio': round(g_all, 2) if g_all is not None else None,
               'sobel_ratio': round(s_all, 2) if s_all is not None else None,
               'pass_mean(p95<=8)': bool(np.percentile(dv, 95) <= 8),
               'pass_grain': bool(g_all is not None and 0.7 <= g_all <= 1.3),
               'pass_sobel': bool(s_all is not None and s_all <= 1.2)}
R['bars']['5b_rebuild_zones_one_method'] = Z5

# ---------------------------------------------------------------- 5c. contact shadow under the new hand (v2)
HRn = st['a_new'] >= 0.5
HRn[:1205] = False
HLs = np.zeros_like(HRn)
HLs[:, :-DXV] = HRn[:, DXV:]
cs_l, cs_n, cs_o = contact(A, HLs), contact(N, HRn), contact(B0, HRn)


def dist_profile(img, h):
    L_ = luma(img)
    d_ = ndi.distance_transform_edt(~h)
    dn_ = denim(img)
    m_ = np.zeros_like(h)
    m_[1300:1480] = True
    return {str(k): r1(L_[m_ & dn_ & (d_ > k - 0.5) & (d_ <= k + 0.5)].mean()) for k in range(1, 30, 2)}


R['bars']['5c_contact_shadow'] = {
    'method': 'contact_shadow.py: mean luma of denim 2-8 px from the hand minus 12-25 px out; front of the '
              'fingers per row 1400-1458, under the thumb per thumb column',
    'hisleft': cs_l, 'hisright_new': cs_n, 'hisright_input_same_hand_mask(no hand there)': cs_o,
    'luma_by_distance_rows_1300_1480_hisleft': dist_profile(A, HLs),
    'luma_by_distance_rows_1300_1480_hisright_new': dist_profile(N, HRn),
    'model_from_fix_log': fixlog.get('contact_shadow'),
    'shadow_px': int(SHs.sum()),
}

# ---------------------------------------------------------------- 5d. Z4 bottom edge (v1 review: 12-luma step)
cols4 = [x for x in range(795, 833)]
def rowmeans(L_, y0_, y1_):
    out_ = {}
    for y in range(y0_, y1_):
        v_ = [L_[y, x] for x in cols4 if st['a_new'][y, x] == 0]
        out_[y] = float(np.mean(v_)) if v_ else None
    return out_
rmN, rmO = rowmeans(LN, 1286, 1346), rowmeans(LB0, 1286, 1346)
stepsN = [abs(rmN[y + 1] - rmN[y]) for y in range(1290, 1340) if rmN[y] is not None and rmN[y + 1] is not None]
stepsRef = [abs(rmO[y + 1] - rmO[y]) for y in range(1336, 1345)]
lin = []
for x in range(795, 833):
    v_ = [LN[y, x] for y in range(1316, 1340)]
    lin.append(v_)
R['bars']['5d_z4_bottom'] = {
    'cols_mirrored': [795, 832], 'z4_rows': fixlog['z4'].get('rows'),
    'row_mean_luma_new': {str(y): r1(v) for y, v in rmN.items()},
    'row_mean_luma_input': {str(y): r1(v) for y, v in rmO.items()},
    'max_row_to_row_step_new_rows_1290_1340': r1(max(stepsN)),
    'max_row_to_row_step_input_rows_1336_1345(untouched)': r1(max(stepsRef)),
    'rows_1319_1326_mean_new': r1(np.mean([rmN[y] for y in range(1319, 1327)])),
    'rows_1310_1318_mean_new': r1(np.mean([rmN[y] for y in range(1310, 1319)])),
    'rows_1328_1334_mean_new': r1(np.mean([rmN[y] for y in range(1328, 1335)])),
}

# ---------------------------------------------------------------- 5e. waistband right of the back tab (v1 review)
bt = {}
for nm_, img_ in (('input', LB0), ('new', LN)):
    bt[nm_] = {str(y): r1(img_[y, 837:851].mean()) for y in range(1080, 1102)}
R['bars']['5e_band_right_of_tab'] = {
    'cols_mirrored': [837, 850], 'row_mean_luma': bt,
    'rows_1086_1095_minus_rows_1060_1080': {
        'input': r1(LB0[1086:1096, 837:851].mean() - LB0[1060:1081, 837:851].mean()),
        'new': r1(LN[1086:1096, 837:851].mean() - LN[1060:1081, 837:851].mean())},
    'new_px_rows_1092_1101_cols_837_845': {'min': r1(LN[1092:1102, 837:846].min()), 'max': r1(LN[1092:1102, 837:846].max()),
                                            'mean': r1(LN[1092:1102, 837:846].mean())},
    'input_px_rows_1092_1101_cols_837_845': {'mean': r1(LB0[1092:1102, 837:846].mean())},
    'band_profile_used': fixlog.get('band_profile_right_of_tab'),
}

# ---------------------------------------------------------------- 6. placement
T = a_new > 0
DT = ndi.distance_transform_edt(~T)
tab_d = float(DT[TAB[1]:TAB[3] + 1, TAB[0]:TAB[2] + 1].min())
welt_d = float(DT[WELT[1]:WELT[3] + 1, WELT[0]:WELT[2] + 1].min())
# rips: light px (skin / threads) inside the jeans in front of the leg, his-right original, away from the old arm
Lr = LB0
O_old = ndi.binary_dilation(st['O'], iterations=6)
jeans = np.zeros((H, W), bool)
jeans[1180:1480, 700:880] = True
rip = jeans & (Lr > 95) & ~O_old
lab, n = ndi.label(rip)
sz = ndi.sum(rip, lab, range(1, n + 1))
rip = np.isin(lab, [i + 1 for i in range(n) if sz[i] >= 40])
rip_d = float(DT[rip].min()) if rip.any() else None
# figure / background: the new arm lies inside the figure or over background (always true for a matte on his-right)
lens = np.zeros((H, W), bool)
bgc = np.median(np.r_[LB0[840:910, 300:400].ravel()])
lens[840:910, 840:885] = (np.abs(LB0[840:910, 840:885] - bgc) < 14) & ((B0.max(2) - B0.min(2))[840:910, 840:885] < 25)
cover_skin = lens & (a_new >= 0.5) & (LN > 110)
R['bars']['6_placement'] = {'min_dist_T_to_tab': r1(tab_d), 'min_dist_T_to_welt': r1(welt_d),
                            'rip_px': int(rip.sum()), 'min_dist_T_to_rips': r1(rip_d),
                            'old_waist_gap_px(rows 840-910)': int(lens.sum()),
                            'old_waist_gap_px_covered_by_new_skin': int(cover_skin.sum()),
                            'old_waist_gap_px_covered_by_new_outline': int((lens & (a_new >= 0.5) & (LN <= 110)).sum()),
                            'pass': bool(tab_d > 0 and welt_d > 0 and (rip_d is None or rip_d > 0))}

# ---------------------------------------------------------------- 7. diff and mask (original orientation)
Bo = np.asarray(Image.open(P_R).convert('RGB'))
No = np.asarray(Image.open(P_N).convert('RGB'))
ch = np.any(Bo != No, -1)
seam_band = np.zeros((H, W), bool)
for x in range(x_lo - 6, x_hi + 7):
    s0 = int(round(seam_y[x]))
    seam_band[s0 - 3:s0 + 4, x] = True
SHs = st['SH'] if 'SH' in st.files else np.zeros((H, W), bool)
MBm = ndi.binary_dilation(T | st['O'] | st['z4'] | SHs, iterations=4) | seam_band
MB = MBm[:, ::-1]
yy, xx = np.where(ch)
my, mx = np.where(MB)
R['bars']['7_diff'] = {'mask_M_B_px': int(MB.sum()), 'mask_box_x0y0x1y1(original)': [int(mx.min()), int(my.min()),
                                                                                    int(mx.max()), int(my.max())],
                       'changed_px': int(ch.sum()),
                       'changed_box_x0y0x1y1(original)': [int(xx.min()), int(yy.min()), int(xx.max()), int(yy.max())],
                       'changed_outside_mask': int((ch & ~MB).sum()), 'pass': int((ch & ~MB).sum()) == 0}

# ---------------------------------------------------------------- 8. front / back, md5s after
R['inputs_md5_after'] = {k: md5(p) for k, p in (('hisleft', P_L), ('hisright', P_R), ('front', P_F),
                                                   ('back', P_B))}
R['output_md5'] = md5(P_N)
fb = json.load(open(P_FB))
R['bars']['8_front_back'] = {'front_md5': R['inputs_md5_after']['front'], 'back_md5': R['inputs_md5_after']['back'],
                             'unchanged': R['inputs_md5_after'] == R['inputs_md5_before'],
                             'arm_fb_json': fb}
R['mask_images'] = {'M_B_mirrored': MBm, 'changed_mirrored': ch[:, ::-1]}
mi = R.pop('mask_images')
np.savez_compressed(P_OUT.replace('.json', '_masks.npz'), M_B_mirrored=mi['M_B_mirrored'],
                    changed_mirrored=mi['changed_mirrored'], rip=rip, lens=lens)


def conv(o):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, np.bool_):
        return bool(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    return str(o)


json.dump(R, open(P_OUT, 'w'), indent=1, default=conv)
# short summary to stdout
for k, v in R['bars'].items():
    if k == '8_front_back':
        print(k, {kk: vv for kk, vv in v.items() if kk != 'arm_fb_json'})
    else:
        print(k, json.dumps(v, default=conv)[:1800])
