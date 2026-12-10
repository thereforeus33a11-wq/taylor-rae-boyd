"""Assemble ARM.json from _arm.json, _arm_fb.json, _arm_rebuild.json (+ MEASURE.json anchors)."""
import json
import sys

import numpy as np

sys.path.insert(0, '.')
from common import DISP, OUT, W, md5, load, front_edge, back_edge

MIR = W - 1
J = json.load(open(OUT + 'tools/_arm.json'))
FB = json.load(open(OUT + 'tools/_arm_fb.json'))
RB = json.load(open(OUT + 'tools/_arm_rebuild.json'))
M = json.load(open(OUT + 'MEASURE.json'))
L, R = J['views']['hisleft'], J['views']['hisright']

B = load(DISP + 'clothed_hisright.png', mirror=True)
A = load(DISP + 'clothed_hisleft.png')
fB, bB = front_edge(B, 880, 1560), back_edge(B, 880, 1560)
fA, bA = front_edge(A, 880, 1560), back_edge(A, 880, 1560)


def r1(v):
    return None if v is None else round(float(v), 1)


# landmarks [x, y] in the mirrored frame
def lm(v):
    e = v['elbow']['primary(blush centroid row, arm centre x)']
    w = v['wrist_cuff']
    g = v['glove']['box_x0y0x1y1']
    out = {
        'shoulder_joint(rim circle centre)': [v['shoulder']['rim_circle_fit(joint estimate)']['cx'],
                                              v['shoulder']['rim_circle_fit(joint estimate)']['cy']],
        'shoulder_highlight': v['shoulder']['highlight_centroid'],
        'shoulder_rim_top_row': v['shoulder']['rim_top_row_above_highlight(rays -100..-80 deg)'],
        'sleeve_hem_row_median': v['sleeve_hem_on_arm']['rows_min_median_max'][1],
        'elbow': [e['x_centre'], e['row']],
        'elbow_back_edge_most_posterior': EB[v is R],
        'wrist(cuff top mid)': w['cuff_top_mid'],
        'cuff_top_front': w['cuff_top_front'], 'cuff_top_back': w['cuff_top_back'],
        'glove_box': g,
        'knuckle_row': v['glove']['knuckle_row(finger skin tops, median)'],
        'thumb_tip_lowest': v['thumb']['tip_lowest'] if v['thumb'] else None,
        'thumb_tip_front_most': v['thumb']['tip_front_most'] if v['thumb'] else None,
        'fingertips_front_to_back': [f['tip_lowest'] for f in v['fingers_front_to_back']],
        'fingertip_lowest': v['fingertip_lowest'],
        'hand_box': v['hand_box_x0y0x1y1(glove+thumb+fingers+nails)'],
    }
    return out


import pickle
_PK = pickle.load(open(OUT + 'tools/_arm_masks.pkl', 'rb'))
EB = {}
for _nm, _flag in (('hisleft', False), ('hisright', True)):
    _arm = _PK['MK'][_nm]['arm']
    _ys = [y for y in _arm if 840 <= y <= 1010]
    _mx = max(_arm[y][1] for y in _ys)
    _rows = [y for y in _ys if _arm[y][1] >= _mx]
    EB[_flag] = [_mx, int(np.median(_rows))]
LL, RR = lm(L), lm(R)
diff = {}
for k in LL:
    a, b = LL[k], RR[k]
    if a is None or b is None:
        diff[k] = None
    elif isinstance(a, (int, float)):
        diff[k] = r1(b - a)
    elif k in ('glove_box', 'hand_box'):
        diff[k] = [r1(b[i] - a[i]) for i in range(4)]
    elif k == 'fingertips_front_to_back':
        diff[k] = 'L has %d finger tips, R %d' % (len(a), len(b))
    else:
        diff[k] = [r1(b[0] - a[0]), r1(b[1] - a[1])]

# registration anchors (R - L), mirrored frame
an = M['anchors']
reg = {
    'head_top_row': [an['head_top_row'][0], an['head_top_row'][1], an['head_top_row'][1] - an['head_top_row'][0]],
    'shoulder_rim_top_row': [LL['shoulder_rim_top_row'], RR['shoulder_rim_top_row'], diff['shoulder_rim_top_row']],
    'shoulder_highlight_xy': [LL['shoulder_highlight'], RR['shoulder_highlight'], diff['shoulder_highlight']],
    'shoulder_joint_xy': [LL['shoulder_joint(rim circle centre)'], RR['shoulder_joint(rim circle centre)'],
                          diff['shoulder_joint(rim circle centre)']],
    'navel_barbell_rows': [an['navel_barbell']['hisleft']['y'], an['navel_barbell']['hisright']['y'], 'about -27'],
    'waistband_top_at_front_row': [an['waistband_top_at_front_row'][0], an['waistband_top_at_front_row'][1],
                                   an['waistband_top_at_front_row'][1] - an['waistband_top_at_front_row'][0]],
    'butt_back_most_row_x': [[an['butt_back_most']['hisleft']['row'], an['butt_back_most']['hisleft']['x']],
                             [an['butt_back_most']['hisright']['row'], an['butt_back_most']['hisright']['x']],
                             [an['butt_back_most']['hisright']['row'] - an['butt_back_most']['hisleft']['row'],
                              r1(an['butt_back_most']['hisright']['x'] - an['butt_back_most']['hisleft']['x'])]],
    'butt_crease_row': [L['body_context']['butt_crease(back-edge max concave bend 1240-1420)']['row'],
                        R['body_context']['butt_crease(back-edge max concave bend 1240-1420)']['row'],
                        R['body_context']['butt_crease(back-edge max concave bend 1240-1420)']['row'] -
                        L['body_context']['butt_crease(back-edge max concave bend 1240-1420)']['row']],
    'back_of_knee_row': [an['back_of_knee_row(min back edge 1520-1720)'][0], an['back_of_knee_row(min back edge 1520-1720)'][1],
                         an['back_of_knee_row(min back edge 1520-1720)'][1] - an['back_of_knee_row(min back edge 1520-1720)'][0]],
    'sole_bottom_row': [an['sole_bottom_row'][0], an['sole_bottom_row'][1], 0],
    'abdomen_front_edge_1100_1200_fit(MEASURE: L row y <-> R row y+dy; dx = L-R)': M['registration']['abdomen_front_edge_1100_1200'],
    'upper_arm_edges_rows_790_880_R_minus_L': {'front_mean': 1.6, 'back_mean': -8.2, 'centre_mean': -3.3,
                                               'note': 'R arm 86 px wide at row 800 vs L 98; front edges agree'},
}
la = L['arm_rows_every10_[x_front,x_back,centre,width]']
ra = R['arm_rows_every10_[x_front,x_back,centre,width]']
fr = [ra[str(y)][0] - la[str(y)][0] for y in range(790, 881, 10)]
bk = [ra[str(y)][1] - la[str(y)][1] for y in range(790, 881, 10)]
ce = [ra[str(y)][2] - la[str(y)][2] for y in range(790, 881, 10)]
reg['upper_arm_edges_rows_790_880_R_minus_L'] = {'front_mean': r1(np.mean(fr)), 'back_mean': r1(np.mean(bk)),
                                                 'centre_mean': r1(np.mean(ce)),
                                                 'width_row800': [la['800'][3], ra['800'][3]]}
reg['proposal'] = {'dy': 0, 'dx_options': {'+2': 'arm front edges at the junction rows 790-880 (mean +1.6)',
                                           '+5': 'torso: abdomen front +5.5, butt back-most +5.9, legs back +4.7'},
                   'note': 'head, knee and sole rows agree within 3 px; shoulder, navel, waistband, butt and crease '
                           'of his-right sit 10-33 rows higher than his-left, so a dy=0 transplant keeps his-left rows '
                           'but moves the hand lower relative to his-right hip/butt than it sits on his-left.'}


# target landmarks on his-right for dx +2 / +5, dy 0, in mirrored and original x
def tgt(dx, dy=0):
    o = {}
    for k, v in LL.items():
        if k.startswith('shoulder') or k == 'sleeve_hem_row_median':
            continue
        if v is None:
            continue
        if k in ('glove_box', 'hand_box'):
            m = [v[0] + dx, v[1] + dy, v[2] + dx, v[3] + dy]
            o[k] = {'mirrored': m, 'hisright_original': [MIR - m[2], m[1], MIR - m[0], m[3]]}
        elif k == 'knuckle_row':
            o[k] = v + dy
        elif k == 'fingertips_front_to_back':
            o[k] = [{'mirrored': [r1(p[0] + dx), p[1] + dy], 'hisright_original': [r1(MIR - p[0] - dx), p[1] + dy]} for p in v]
        else:
            o[k] = {'mirrored': [r1(v[0] + dx), r1(v[1] + dy)], 'hisright_original': [r1(MIR - v[0] - dx), r1(v[1] + dy)]}
    return o


targets = {'dx+2_dy0': tgt(2), 'dx+5_dy0': tgt(5), 'dx+2_dy-26(butt-crease registered)': tgt(2, -26)}


# x relative to body references at the landmark's row
def at(d, y):
    v = d.get(int(round(y)))
    return None if v is None else float(v)


seamL = {int(k): v[0] for k, v in J['side_seam_track_up_from_1540(ridge x, strength)']['hisleft'].items()}
seamRx = RB['hisright_structures']['side_seam']['x_at']


def seam_R(y):
    return float(np.interp(y, [1100, 1500], [seamRx['1100'], seamRx['1500']]))


rel = {}
for k in ('wrist(cuff top mid)', 'thumb_tip_lowest', 'fingertip_lowest'):
    xL, yL = LL[k]
    xT = xL + 2
    row = {'row': yL,
           'hisleft': {'x': xL, 'x-front_edge': r1(xL - at(fA, yL)), 'back_edge-x': r1(at(bA, yL) - xL)},
           'target_on_hisright_dx2': {'x': xT, 'x-front_edge': r1(xT - at(fB, yL)), 'back_edge-x': r1(at(bB, yL) - xT),
                                      'x-side_seam(875 line)': r1(xT - seam_R(yL))}}
    sl = [v for yy, v in seamL.items() if v is not None and abs(yy - yL) <= 20]
    if sl and yL >= 1400:
        row['hisleft']['x-side_seam'] = r1(xL - np.median(sl))
    rel[k] = row
eL = LL['elbow']
rel['elbow'] = {'row': eL[1], 'hisleft': {'x': eL[0], 'x-front_edge(abdomen)': r1(eL[0] - at(fA, eL[1]))},
                'target_on_hisright_dx2': {'x': eL[0] + 2, 'x-front_edge(abdomen)': r1(eL[0] + 2 - at(fB, eL[1]))}}

summary = {
    'hisleft_reference': {'elbow_row': LL['elbow'][1], 'cuff_top_mid_row': LL['wrist(cuff top mid)'][1],
                          'knuckle_row': LL['knuckle_row'], 'fingertip_lowest_row': LL['fingertip_lowest'][1],
                          'forearm_angle_deg': L['forearm']['angle_deg_from_vertical(+ = lower end back)'],
                          'forearm_len': L['forearm']['length_elbow_to_cuff_top_mid'],
                          'hand_len': L['hand_axis']['wrist_mid_to_mean_fingertip_len']},
    'hisright_today': {'elbow_row': RR['elbow'][1], 'cuff_top_mid_row': RR['wrist(cuff top mid)'][1],
                       'knuckle_row': RR['knuckle_row'], 'fingertip_lowest_row': RR['fingertip_lowest'][1],
                       'forearm_angle_deg': R['forearm']['angle_deg_from_vertical(+ = lower end back)'],
                       'forearm_len': R['forearm']['length_elbow_to_cuff_top_mid'],
                       'hand_len': R['hand_axis']['wrist_mid_to_mean_fingertip_len']},
    'front_view_rows(his right / his left)': {'elbow': [FB['front']['his_right']['elbow_blush_centroid'][1], FB['front']['his_left']['elbow_blush_centroid'][1]],
                                              'cuff_top': [FB['front']['his_right']['cuff_top_row_median'], FB['front']['his_left']['cuff_top_row_median']],
                                              'glove_rows': [[FB['front']['his_right']['glove_box'][1], FB['front']['his_right']['glove_box'][3]],
                                                             [FB['front']['his_left']['glove_box'][1], FB['front']['his_left']['glove_box'][3]]],
                                              'fingertip_lowest': [FB['front']['his_right']['fingertip_lowest_row'], FB['front']['his_left']['fingertip_lowest_row']]},
    'back_view_rows(his right / his left)': {'elbow': [FB['back']['his_right']['elbow_blush_centroid'][1], FB['back']['his_left']['elbow_blush_centroid'][1]],
                                             'cuff_top': [FB['back']['his_right']['cuff_top_row_median'], FB['back']['his_left']['cuff_top_row_median']],
                                             'glove_rows': [[FB['back']['his_right']['glove_box'][1], FB['back']['his_right']['glove_box'][3]],
                                                            [FB['back']['his_left']['glove_box'][1], FB['back']['his_left']['glove_box'][3]]],
                                             'fingertip_lowest': [FB['back']['his_right']['fingertip_lowest_row'], FB['back']['his_left']['fingertip_lowest_row']]},
}

ARM = {
    'inputs_md5': {'clothed_hisleft.png': md5(DISP + 'clothed_hisleft.png'), 'clothed_hisright.png': md5(DISP + 'clothed_hisright.png'),
                   'clothed_front.png': md5(DISP + 'clothed_front.png'), 'clothed_back.png': md5(DISP + 'clothed_back.png')},
    'frame': J['frame'] + ' hisright_original x = 1663 - mirrored x.',
    'summary': summary,
    'landmarks': {'hisleft': LL, 'hisright_today': RR, 'hisright_minus_hisleft': diff},
    'registration': reg,
    'targets_on_hisright': targets,
    'x_relative_to_body': rel,
    'views_detail': J['views'],
    'side_seam_tracks': J['side_seam_track_up_from_1540(ridge x, strength)'],
    'front_back_views': FB,
    'rebuild_on_hisright': {k: v for k, v in RB.items()},
}
from scipy import ndimage as _ndi
from common import luma as _luma
_th = _ndi.gaussian_filter(_luma(A), 0.8) - _ndi.gaussian_filter(_luma(A), 4)
_pk = {}
for _y in range(1060, 1521, 20):
    _seg = _th[_y, 790:870]
    _pk[str(_y)] = [[790 + i, round(float(_seg[i]), 1)] for i in range(1, len(_seg) - 1)
                    if _seg[i] > _seg[i - 1] and _seg[i] >= _seg[i + 1] and _seg[i] > 4]
ARM['hisleft_seam_ridge_peaks_x790_870(every20 rows; seam = 824@1080, 830@1180, 835@1240, 836@1300, 842@1400, 850@1500)'] = _pk
ARM['waist_gap_bg_between_torso_back_and_arm_front(every5 rows)'] = json.load(open(OUT + 'tools/_arm_waistgap.json'))
ARM['rebuild_on_hisright']['uncovered_and_newly_covered_x_runs_every20_dx2_dy0'] = json.load(open(OUT + 'tools/_arm_bands.json'))
json.dump(ARM, open(OUT + 'ARM.json', 'w'), indent=1)
print(json.dumps(summary, indent=1))
print(json.dumps(diff))
print(json.dumps(reg['upper_arm_edges_rows_790_880_R_minus_L']))
print(json.dumps(rel, indent=0))
print(json.dumps(targets['dx+2_dy0']))
