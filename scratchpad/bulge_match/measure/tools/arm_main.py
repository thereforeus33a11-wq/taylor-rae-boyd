"""Arm/hand measurements, display set only (fly_closed/final). Read-only on every input.
Run from tools/:  python3 arm_main.py   -> _arm.json (+ _arm_masks.pkl for arm_overlays.py)
Frame for the side views: his-right mirrored (x_m = 1663 - x_orig), y unchanged, so both face image-left."""
import json
import pickle
import sys

import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, '.')
from common import DISP, OUT, W, H, md5, load, luma, figure_mask, front_edge, back_edge, smooth1d
from armlib import (r1, masks, track_arm, hem_per_column, blush_centroid, elbow_from_edges, cuff_top,
                    glove_and_hand)

MIR = W - 1
MEAS = json.load(open(OUT + 'MEASURE.json'))


def shoulder_rays(a, L, skin, box):
    """Deltoid cap: specular highlight + the cap's rim line found by rays cast from the highlight."""
    x0, x1, y0, y1 = box
    ch = a.max(2) - a.min(2)
    hl = (L[y0:y1, x0:x1] > 225) & (ch[y0:y1, x0:x1] < 40)
    lab, n = ndi.label(hl)
    sizes = ndi.sum(hl, lab, range(1, n + 1))
    k = int(np.argmax(sizes)) + 1
    hy, hx = np.where(lab == k)
    hcx, hcy = float(hx.mean() + x0), float(hy.mean() + y0)
    Ls = ndi.gaussian_filter(L, 1.0)
    pts = []
    for deg in range(-175, 31, 5):
        th = np.radians(deg)
        prof = []
        for r in range(0, 140):
            xx, yy = hcx + r * np.cos(th), hcy + r * np.sin(th)
            prof.append(ndi.map_coordinates(Ls, [[yy], [xx]], order=1)[0])
        prof = np.array(prof)
        base = np.median(prof[12:24])
        hit = None
        for r in range(14, 132):
            v = prof[r]
            if v > prof[r - 3] - 10 or v > prof[r + 3] - 10:
                if v >= 70:
                    continue
            after = prof[r + 3:r + 8].mean()
            if v < 70 or (v <= prof[max(0, r - 3):r + 4].min() + 0.01 and (after > base + 12)):
                hit = r
                break
        if hit is not None:
            pts.append((deg, hcx + hit * np.cos(th), hcy + hit * np.sin(th), hit))
    P = np.array([[p[1], p[2]] for p in pts])
    rr = np.array([p[3] for p in pts])
    # robust circle fit (drop rays > 2.5 MAD off)
    keep = np.ones(len(P), bool)
    for _ in range(3):
        A_ = np.c_[2 * P[keep, 0], 2 * P[keep, 1], np.ones(keep.sum())]
        b_ = (P[keep] ** 2).sum(1)
        cx, cy, c = np.linalg.lstsq(A_, b_, rcond=None)[0]
        rad = np.sqrt(c + cx ** 2 + cy ** 2)
        res = np.hypot(P[:, 0] - cx, P[:, 1] - cy) - rad
        mad = np.median(np.abs(res[keep])) + 0.5
        keep = np.abs(res) < 2.5 * mad * 1.4826
    up = [p for p in pts if -100 <= p[0] <= -80]
    top_row = float(np.median([p[2] for p in up])) if up else None
    back = [p for p in pts if -5 <= p[0] <= 5]
    back_x = float(np.median([p[1] for p in back])) if back else None
    return {'highlight_centroid': [r1(hcx), r1(hcy)], 'highlight_px': int(sizes[k - 1]),
            'rim_top_row_above_highlight(rays -100..-80 deg)': r1(top_row),
            'rim_back_x_at_highlight_row(rays -5..5 deg)': r1(back_x),
            'rim_circle_fit(joint estimate)': {'cx': r1(cx), 'cy': r1(cy), 'r': r1(rad),
                                               'resid_std_px': r1(np.std(res[keep])), 'rays_used': int(keep.sum()),
                                               'rays_total': len(P)},
            '_rim_points': [[r1(p[1]), r1(p[2])] for p in pts]}


def tips_grow(a, L, fm, thumb=False, allowed=None):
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
    out = {'skin_bottom': [xb, ybot], 'tip_lowest': [r1(tip_x + xs0), tip_y + ys0],
           'nail_len_below_skin_px': tip_y + ys0 - ybot}
    if thumb:
        fx = int(rx.min())
        out['tip_front_most'] = [fx + xs0, r1(ry[rx == fx].mean() + ys0)]
    full = np.zeros_like(fm)
    full[ys0:ys1, xs0:xs1] = nail
    return out, full


def line_fit(ys, xs):
    p = np.polyfit(ys, xs, 1)
    ang = float(np.degrees(np.arctan(p[0])))  # + = lower end further back (larger x); - = lower end forward
    return p, ang


def edge_dicts(a):
    f = front_edge(a, 880, 1560)
    b = back_edge(a, 880, 1560)
    return f, b


def at(d, y):
    v = d.get(int(round(y)))
    return None if v is None else float(v)


def butt_crease(b, y0=1240, y1=1420):
    ys = np.arange(y0, y1 + 1)
    v = smooth1d([b[y] for y in ys], 4)
    d1 = np.gradient(v)
    d2 = np.gradient(d1)
    k = d2 / (1 + d1 ** 2) ** 1.5
    i = int(np.argmax(k))
    return int(ys[i]), float(v[i]), float(k[i])


def waist_top_at(L, skin, x, y0=980, y1=1140):
    """First row going down a column where skin ends and dark denim/band starts."""
    col = L[y0:y1, x]
    sk = skin[y0:y1, x]
    seen = False
    for i in range(len(col)):
        if sk[i]:
            seen = True
        elif seen and col[i] < 70:
            return y0 + i
    return None


def seam_track(L, y_start, y_end, x0, step=-1, half=6, thr=2.0):
    th = ndi.gaussian_filter(L, 0.8) - ndi.gaussian_filter(L, 4)
    x = x0
    out = {}
    for y in range(y_start, y_end, step):
        seg = th[y, x - half:x + half + 1]
        i = int(np.argmax(seg))
        if seg[i] > thr:
            x = x - half + i
            out[y] = (x, float(seg[i]))
        else:
            out[y] = (None, float(seg[i]))
    return out


VIEWS = {
    'hisleft': dict(path=DISP + 'clothed_hisleft.png', mirror=False, seed=(880, 905), sh_box=(840, 1000, 520, 660)),
    'hisright': dict(path=DISP + 'clothed_hisright.png', mirror=True, seed=(820, 905), sh_box=(840, 1000, 520, 640)),
}

J = {'inputs': {}, 'frame': 'side views: his-right mirrored, x_m = 1663 - x_orig, y unchanged; both face image-left, '
                            'smaller x = further forward. Pairs are [hisleft, hisright].'}
MK = {}
V = {}
for name, v in VIEWS.items():
    J['inputs'][name] = md5(v['path'])
    a = load(v['path'], mirror=v['mirror'])
    L, skin, neutral, neutral_s = masks(a)
    arm = track_arm(skin, L, v['seed'][0], v['seed'][1])
    ys = sorted(arm)
    y_top, y_last = ys[0], ys[-1]
    hem = hem_per_column(neutral_s, arm, y_top)
    sh = shoulder_rays(a, L, skin, v['sh_box'])
    cuff = cuff_top(skin, neutral_s, arm, y_last)
    hand, glove, hmask, parts, has_thumb = glove_and_hand(a, L, skin, neutral, neutral_s, cuff, arm)
    # tips by growing into the black nails
    tips = []
    nails = np.zeros_like(glove)
    dts = np.stack([ndi.distance_transform_edt(~fm) for fm in parts])
    owner = np.argmin(dts, 0)
    for i, fm in enumerate(parts):
        t, nm = tips_grow(a, L, fm, thumb=(has_thumb and i == 0), allowed=(owner == i) & ~glove)
        nails |= nm
        tips.append(t)
    hmask = hmask | nails
    th = tips[0] if has_thumb else None
    ft = tips[1:] if has_thumb else tips
    hy_, hx_ = np.where(hmask)
    hand_box = [int(hx_.min()), int(hy_.min()), int(hx_.max()), int(hy_.max())]
    # elbow candidates
    hem_rows = list(hem.values())
    hem_med = int(np.median(hem_rows))
    cuff_med = int(np.median(list(cuff.values())))
    e_edges = elbow_from_edges(arm, hem_med + 15, cuff_med - 10)
    e_blush = blush_centroid(a, arm, hem_med + 40, cuff_med - 40)
    f_e, b_e = edge_dicts(a)
    V[name] = dict(a=a, L=L, skin=skin, arm=arm, hem=hem, sh=sh, cuff=cuff, hand=hand, tips=tips, th=th, ft=ft,
                   hand_box=hand_box, e_edges=e_edges, e_blush=e_blush, f=f_e, b=b_e, hem_med=hem_med,
                   cuff_med=cuff_med)
    MK[name] = dict(arm=arm, glove=glove, hand=hmask, nails=nails, rim=sh['_rim_points'])

# ---------------------------------------------------------------- per view numbers
OUTV = {}
for name, d in V.items():
    arm, L, skin, a = d['arm'], d['L'], d['skin'], d['a']
    ys = sorted(arm)
    cl = {y: (arm[y][0] + arm[y][1]) / 2 for y in ys}
    wd = {y: arm[y][1] - arm[y][0] for y in ys}
    # primary elbow = blush centroid row; x = arm centre there; also report the back-edge point
    eb = d['e_blush']
    ey = int(round(eb['centroid'][1]))
    elbow = {'row': ey, 'x_centre': r1(cl[ey]), 'x_back_edge': arm[ey][1], 'x_front_edge': arm[ey][0],
             'width': wd[ey]}
    # wrist = mid of the cuff top edge
    cx_ = sorted(d['cuff'])
    cf = (cx_[0], d['cuff'][cx_[0]])
    cb = (cx_[-1], d['cuff'][cx_[-1]])
    cm_x = 0.5 * (cf[0] + cb[0])
    cm_y = float(np.median(list(d['cuff'].values())))
    pc = np.polyfit(cx_, [d['cuff'][x] for x in cx_], 1)
    wrist = {'cuff_top_mid': [r1(cm_x), r1(cm_y)], 'cuff_top_front': [int(cf[0]), int(cf[1])],
             'cuff_top_back': [int(cb[0]), int(cb[1])],
             'cuff_top_slope_deg(+ = back end lower)': r1(np.degrees(np.arctan(pc[0]))),
             'forearm_width_10px_above_cuff': wd.get(int(cm_y) - 10),
             'forearm_min_width_row_last60': None}
    last = [y for y in ys if cm_y - 70 <= y <= cm_y - 8]
    wmin_y = min(last, key=lambda y: wd[y])
    wrist['forearm_min_width_row_last60'] = {'row': wmin_y, 'width': wd[wmin_y], 'x_centre': r1(cl[wmin_y])}
    # forearm line: elbow+15 .. cuff-8 (centreline)
    fy = np.array([y for y in ys if ey + 15 <= y <= cm_y - 8])
    pf, af = line_fit(fy, np.array([cl[y] for y in fy]))
    elbow_pt = (float(np.polyval(pf, ey)), ey)
    wrist_pt = (cm_x, cm_y)
    fl = float(np.hypot(wrist_pt[0] - elbow_pt[0], wrist_pt[1] - elbow_pt[1]))
    # upper arm line: hem+10 .. elbow-15
    uy = np.array([y for y in ys if d['hem_med'] + 10 <= y <= ey - 15])
    pu, au = line_fit(uy, np.array([cl[y] for y in uy]))
    # hand axis: wrist mid -> mean of finger tips (not thumb)
    tipsxy = np.array([t['tip_lowest'] for t in d['ft']], float)
    mtip = tipsxy.mean(0)
    low = max(d['ft'], key=lambda t: t['tip_lowest'][1])
    hand_ang = float(np.degrees(np.arctan2(mtip[0] - wrist_pt[0], mtip[1] - wrist_pt[1])))
    hand_len = float(np.hypot(*(mtip - np.array(wrist_pt))))
    sh = d['sh']
    jc = sh['rim_circle_fit(joint estimate)']
    upper_len = float(np.hypot(elbow_pt[0] - jc['cx'], elbow_pt[1] - jc['cy']))
    gb = d['hand']['glove_box']
    knuckle = d['hand']['glove_bottom_knuckle_row_median(finger skin tops)']
    # body context
    f, b = d['f'], d['b']
    crease = butt_crease(b)
    bb = [(y, b[y]) for y in range(1100, 1331) if b.get(y) is not None]
    butt = max(bb, key=lambda t: t[1])
    wt_front_of_arm = {}
    wt_back_of_arm = {}
    for yy in range(1000, 1130, 1):
        pass
    xa0, xa1 = arm[min(ys, key=lambda y: abs(y - 1060))]
    wf = waist_top_at(L, skin, xa0 - 8)
    wb = waist_top_at(L, skin, xa1 + 8)

    def rel(x, y):
        fy_, by_ = at(f, y), at(b, y)
        o = {'row': r1(y), 'x': r1(x)}
        if fy_ is not None:
            o['x_minus_front_edge'] = r1(x - fy_)
        if by_ is not None:
            o['back_edge_minus_x'] = r1(by_ - x)
            if fy_ is not None:
                o['depth_fraction(0=front,1=back)'] = round((x - fy_) / (by_ - fy_), 3)
        o['row_minus_butt_crease'] = r1(y - crease[0])
        o['row_minus_butt_backmost_row'] = r1(y - butt[0])
        return o

    OUTV[name] = {
        'shoulder': {k: v for k, v in sh.items() if not k.startswith('_')},
        'sleeve_hem_on_arm': {'columns': [min(d['hem']), max(d['hem'])],
                              'rows_min_median_max': [min(d['hem'].values()), int(np.median(list(d['hem'].values()))),
                                                      max(d['hem'].values())],
                              'row_at_front_col': d['hem'][min(d['hem'])], 'row_at_back_col': d['hem'][max(d['hem'])],
                              'arm_first_full_row': ys[0]},
        'upper_arm': {'centreline_fit_rows': [int(uy[0]), int(uy[-1])],
                      'angle_deg_from_vertical(+ = lower end back)': r1(au),
                      'x_centre_at_rows': {str(y): r1(np.polyval(pu, y)) for y in (800, 850, 900)},
                      'width_at_rows': {str(y): wd.get(y) for y in (800, 850, 900)},
                      'length_joint_circle_centre_to_elbow': r1(upper_len)},
        'elbow': {'primary(blush centroid row, arm centre x)': elbow,
                  'blush': eb, 'edge_candidates': d['e_edges']},
        'forearm': {'centreline_fit_rows': [int(fy[0]), int(fy[-1])],
                    'angle_deg_from_vertical(+ = lower end back)': r1(af),
                    'length_elbow_to_cuff_top_mid': r1(fl),
                    'x_centre_at_rows': {str(y): r1(np.polyval(pf, y)) for y in range(ey, int(cm_y) + 1, 40)},
                    'width_at_rows': {str(y): wd.get(y) for y in range(ey, int(cm_y), 40)}},
        'wrist_cuff': wrist,
        'glove': {'box_x0y0x1y1': gb, 'height': gb[3] - gb[1], 'width': gb[2] - gb[0],
                  'front_back_x_every10': d['hand']['glove_front_back_x_every10'],
                  'knuckle_row(finger skin tops, median)': knuckle,
                  'cuff_top_to_knuckle_px': r1(knuckle - cm_y) if knuckle else None},
        'thumb': ({'skin_box': [d['hand']['thumb']['x'][0], d['hand']['thumb']['y'][0], d['hand']['thumb']['x'][1],
                                d['hand']['thumb']['y'][1]], **d['th']} if d['th'] else None),
        'fingers_front_to_back': [{'skin_box': [p['x'][0], p['y'][0], p['x'][1], p['y'][1]], **t}
                                  for p, t in zip(d['hand']['fingers'], d['ft'])],
        'hand_box_x0y0x1y1(glove+thumb+fingers+nails)': d['hand_box'],
        'fingertip_lowest': low['tip_lowest'],
        'fingertips_mean': [r1(mtip[0]), r1(mtip[1])],
        'hand_axis': {'wrist_mid_to_mean_fingertip_len': r1(hand_len),
                      'angle_deg_from_vertical(+ = tips forward)': r1(-hand_ang)},
        'body_context': {
            'butt_crease(back-edge max concave bend 1240-1420)': {'row': crease[0], 'x': r1(crease[1])},
            'butt_back_most': {'row': int(butt[0]), 'x': r1(butt[1])},
            'waistband_top_at_front(MEASURE)': MEAS['anchors']['waistband_top_at_front_row'][0 if name == 'hisleft' else 1],
            'waistband_top_8px_in_front_of_arm': {'x': int(xa0 - 8), 'row': wf},
            'waistband_top_8px_behind_arm': {'x': int(xa1 + 8), 'row': wb},
            'front_edge_x_at': {str(y): r1(at(f, y)) for y in (1000, 1100, 1200, 1250, 1300, 1350, 1400, 1450)},
            'back_edge_x_at': {str(y): r1(at(b, y)) for y in (1000, 1100, 1200, 1250, 1300, 1350, 1400, 1450)},
        },
        'landmarks_vs_body': {
            'elbow': rel(cl[ey], ey),
            'wrist_cuff_mid': rel(cm_x, cm_y),
            'glove_knuckle_mid': rel(0.5 * (gb[0] + gb[2]), knuckle) if knuckle else None,
            'thumb_tip': rel(d['th']['tip_lowest'][0], d['th']['tip_lowest'][1]) if d['th'] else None,
            'fingertip_lowest': rel(low['tip_lowest'][0], low['tip_lowest'][1]),
            'hand_box_centre': rel(0.5 * (d['hand_box'][0] + d['hand_box'][2]),
                                   0.5 * (d['hand_box'][1] + d['hand_box'][3])),
        },
        'arm_rows_every10_[x_front,x_back,centre,width]': {str(y): [arm[y][0], arm[y][1], r1(cl[y]), wd[y]]
                                                           for y in ys if y % 10 == 0},
        'lengths': {'joint_to_elbow': r1(upper_len), 'elbow_to_wrist': r1(fl), 'wrist_to_mean_fingertip': r1(hand_len),
                    'hem_median_to_elbow_rows': ey - d['hem_med'], 'elbow_to_cuff_rows': r1(cm_y - ey),
                    'cuff_to_lowest_tip_rows': r1(low['tip_lowest'][1] - cm_y),
                    'shoulder_highlight_to_lowest_tip_rows': r1(low['tip_lowest'][1] - sh['highlight_centroid'][1])},
    }
J['views'] = OUTV

# ---------------------------------------------------------------- seams / structures near the hand (his-right)
SE = {}
for name, x_start in (('hisleft', 860), ('hisright', 880)):
    t = seam_track(V[name]['L'], 1540, 1040, x_start)
    SE[name] = {str(y): [t[y][0], round(t[y][1], 1)] for y in range(1540, 1040, -10)}
J['side_seam_track_up_from_1540(ridge x, strength)'] = SE
with open(OUT + 'tools/_arm.json', 'w') as fh:
    json.dump(J, fh, indent=1, default=lambda o: int(o) if isinstance(o, np.integer) else float(o))
pickle.dump({'MK': MK, 'V': {k: {kk: vv for kk, vv in v.items() if kk not in ('a', 'L', 'skin')} for k, v in V.items()}},
            open(OUT + 'tools/_arm_masks.pkl', 'wb'))
for name in OUTV:
    o = OUTV[name]
    print('==', name)
    for k in ('shoulder', 'sleeve_hem_on_arm', 'upper_arm', 'elbow', 'forearm', 'wrist_cuff', 'glove', 'thumb',
              'fingers_front_to_back', 'hand_box_x0y0x1y1(glove+thumb+fingers+nails)', 'fingertip_lowest',
              'hand_axis', 'body_context', 'landmarks_vs_body', 'lengths'):
        print(' ', k, json.dumps(o[k], default=float)[:900])
