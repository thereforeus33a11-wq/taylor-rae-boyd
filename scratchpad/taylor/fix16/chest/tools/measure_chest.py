#!/usr/bin/env python3
"""measure_chest.py - align the views and measure the chest (fix16 chest, Measure step).

Writes measure/align.json and measure/measurements.json. Read-only on fix14.
Usage: python measure_chest.py
"""
import json
import os
import sys

import numpy as np
from scipy import ndimage as ndi
from skimage.morphology import skeletonize

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (LANDMARKS, MEASURE, FRONT_AXIS_X, BACK_AXIS_X, v14, load, lum,  # noqa: E402
                    is_bg, fit_scale_offset)


def rnd(v, n=1):
    if isinstance(v, (list, tuple)):
        return [rnd(x, n) for x in v]
    if isinstance(v, dict):
        return {k: rnd(x, n) for k, x in v.items()}
    if isinstance(v, (float, np.floating)):
        return round(float(v), n)
    if isinstance(v, np.integer):
        return int(v)
    return v


# ------------------------------------------------------------ auto landmarks
def auto_crown(a, x0, x1):
    L = lum(a)
    best = None
    for x in range(x0, x1):
        col = np.where(L[60:150, x] < 90)[0]
        if len(col):
            y = col[0] + 60
            if best is None or y < best[0]:
                best = (y, x)
    return best


def auto_sole(a):
    m = ~is_bg(a, 18)
    rows = np.where(m[:, 300:1400].sum(1) > 6)[0]
    return int(rows[-1])


# ------------------------------------------------------------------ fits
def fits():
    L = LANDMARKS
    out = {}
    for view in ('front', 'back', 'herright'):
        lv, ls = L[view], L['herleft']
        res = {}
        if view == 'herright':
            res['identity'] = dict(s=1.0, t=0.0, x_map='x_herleft = 1663 - x_herright',
                                   note='her-right is her-left mirrored; y identical')
            out[view] = res
            continue
        if view == 'front':
            up = [(lv[k]['y'], ls[k]['y']) for k in ('crown', 'chin', 'shoulder')]
            gl = [(lv[k]['y'], ls[k]['y']) for k in ('crown', 'shoulder', 'bandaid', 'sole')]
        else:
            up = [(lv[k]['y'], ls[k]['y']) for k in ('crown', 'shoulder')]
            gl = [(lv['crown']['y'], ls['crown']['y']), (lv['shoulder']['y'], ls['shoulder']['y']),
                  (lv['sole']['y'], ls['sole']['y'])]
        s, t, r = fit_scale_offset(up)
        res['upper'] = dict(s=s, t=t, residuals=r, used=['crown', 'chin', 'shoulder'] if view == 'front' else ['crown', 'shoulder'])
        s2, t2, r2 = fit_scale_offset(gl)
        res['global'] = dict(s=s2, t=t2, residuals=r2,
                             used=['crown', 'shoulder', 'bandaid', 'sole'] if view == 'front' else ['crown', 'shoulder', 'sole'])
        cs = (ls['sole']['y'] - ls['crown']['y']) / (lv['sole']['y'] - lv['crown']['y'])
        res['crown_sole'] = dict(s=cs, t=ls['crown']['y'] - cs * lv['crown']['y'], used=['crown', 'sole'])
        if view == 'front':
            # recommended for the chest: anchored at the jugular notch, upper-body scale
            sc = s
            res['chest'] = dict(s=sc, t=ls['notch']['y'] - sc * lv['notch']['y'], used=['notch (anchor)', 'upper-fit scale'],
                                note='RECOMMENDED for chest levels. Anchors the bust on the front\'s own clavicles; '
                                     'scale from crown/chin/shoulder. Head, neck and navel are known outliers on the front.')
        out[view] = res
    return out


def to_side(y, f):
    return f['s'] * y + f['t']


def from_side(ys, f):
    return (ys - f['t']) / f['s']


# ------------------------------------------------------------- side view
def side_contour(a, y0=488, y1=721):
    bg = is_bg(a, 14)
    xs = []
    for y in range(y0, y1):
        r = np.where(~bg[y, 600:900])[0]
        xs.append(int(r[0] + 600) if len(r) else -1)
    return np.arange(y0, y1), np.array(xs, float)


def measure_side():
    b = load(v14('herleft', 'bare'))
    c = load(v14('herleft', 'clothed'))
    ys, xb = side_contour(b)
    _, xc = side_contour(c)
    sm = ndi.gaussian_filter1d(xb, 2.0)
    sel = (ys >= 560) & (ys <= 600)
    apex_y = int(ys[sel][np.argmin(xb[sel])])
    apex_x = float(xb[sel].min())
    sel = (ys >= 625) & (ys <= 665)
    fold_y = int(ys[sel][np.argmax(sm[sel])])
    fold_x = float(xb[ys == fold_y][0])
    # top of the breast: concave -> convex inflection of the upper contour
    d1 = np.gradient(sm)
    d2 = np.gradient(d1)
    sel = (ys >= 500) & (ys <= apex_y - 12)
    yy = ys[sel]
    dd = d2[sel]
    # x(y) decreasing as y grows; upper chest concave (d2 < 0 -> slope steepening),
    # breast convex (d2 > 0). Take the last sign change to +.
    cand = [int(yy[i + 1]) for i in range(len(dd) - 1) if dd[i] <= 0 < dd[i + 1]]
    infl_y = cand[-1] if cand else int(yy[np.argmin(d1[sel])])
    # steepest point (largest |dx/dy|) is a second estimate of the same thing
    steep_y = int(yy[np.argmin(d1[sel])])
    top_y = int(round((infl_y + steep_y) / 2.0))     # consensus, +-4 px
    top_x = float(xb[ys == top_y][0])
    # projection: apex to the chord top -> fold
    P = np.array([apex_x, apex_y], float)
    A = np.array([top_x, top_y], float)
    B = np.array([fold_x, fold_y], float)
    u = (B - A) / np.linalg.norm(B - A)
    v = P - A
    proj_perp = abs(u[0] * v[1] - u[1] * v[0])
    chord_x_at_apex = A[0] + (B[0] - A[0]) * (apex_y - A[1]) / (B[1] - A[1])
    proj_h = chord_x_at_apex - apex_x
    # lower curve: x offset from the apex per 10 % of apex->fold
    lower = []
    for f in np.linspace(0, 1, 11):
        y = apex_y + f * (fold_y - apex_y)
        lower.append(dict(f=round(float(f), 1), y=round(float(y), 1),
                          dx_from_apex=round(float(np.interp(y, ys, xb) - apex_x), 1)))
    upper = []
    for f in np.linspace(0, 1, 11):
        y = top_y + f * (apex_y - top_y)
        upper.append(dict(f=round(float(f), 1), y=round(float(y), 1),
                          dx_from_apex=round(float(np.interp(y, ys, xb) - apex_x), 1)))
    # hem band (clothed): red rows per column, front of the breast backwards
    red = (c[..., 0] > 140) & (c[..., 1] < 95) & (c[..., 2] < 95)
    L = lum(c)
    hem = []
    for x in range(654, 840, 6):
        col = red[585:680, x]
        r = np.where(col)[0]
        if len(r) == 0:
            continue
        # take the first red run (the hem band, not the sleeve)
        runs = np.split(r, np.where(np.diff(r) > 2)[0] + 1)
        run = runs[0]
        # ink edges just outside the run
        top = run[0] + 585
        bot = run[-1] + 585
        while top > 585 and L[top - 1, x] < 90:
            top -= 1
        while bot < 679 and L[bot + 1, x] < 90:
            bot += 1
        hem.append(dict(x=x, top=int(top), bottom=int(bot)))
    # contour rows where the clothed silhouette departs from the bare one
    diff_rows = [int(y) for y, p, q in zip(ys, xb, xc) if abs(p - q) >= 2]
    shirt_low = max(diff_rows) if diff_rows else None
    # bare tan line under the breast per column (pale -> tan)
    tan_line = []
    Lb = lum(b)
    for x in range(672, 790, 6):
        col = b[600:670, x]
        Y = Lb[600:670, x]
        # pale skin lum > ~200, tan < ~185 (excluding ink)
        r = [i for i in range(1, len(Y)) if Y[i - 1] > 195 and Y[i] <= 192 and Y[i] > 100]
        if r:
            tan_line.append(dict(x=x, y=int(600 + r[0])))
    # underbust ink (bare) from the fold backwards
    ub = []
    for x in range(676, 800, 4):
        col = np.where(Lb[625:665, x] < 80)[0]
        if len(col):
            ub.append(dict(x=x, y=round(float(625 + col.mean()), 1)))
    return dict(
        contour_bare=[dict(y=int(y), x=int(x)) for y, x in zip(ys[::5], xb[::5])],
        contour_clothed=[dict(y=int(y), x=int(x)) for y, x in zip(ys[::5], xc[::5])],
        apex=dict(x=apex_x, y=apex_y, note='nipple knob x 660-672, y 568-583 (RULES_V15 5.1: centre (667,576))'),
        nipple=dict(x=667, y=576),
        fold=dict(x=fold_x, y=fold_y),
        top=dict(x=top_x, y=top_y, tol=4, method='mean of the steepest point and the last concave->convex '
                 'inflection of the smoothed upper contour', steepest_y=steep_y, inflection_y=infl_y),
        projection=dict(perpendicular_to_chord=proj_perp, horizontal_at_apex=proj_h,
                        chord='top -> fold'),
        heights=dict(top_to_fold=fold_y - top_y, top_to_nipple=576 - top_y, nipple_to_fold=fold_y - 576,
                     upper_pole_frac=(576 - top_y) / (fold_y - top_y)),
        lower_curve=lower, upper_curve=upper,
        hem_band=hem,
        hem_at_front=dict(top=hem[0]['top'], bottom=hem[0]['bottom'], x=hem[0]['x']) if hem else None,
        shirt_lowest_contour_row=shirt_low,
        tan_line=tan_line, underbust_ink=ub)


# ------------------------------------------------------------- front view
def measure_front():
    b = load(v14('front', 'bare'))
    c = load(v14('front', 'clothed'))
    Lb = lum(b)
    Lc = lum(c)
    out = {}
    # areolae: pinkish-brown disc, darker than the pale skin around it
    R, G, B = b[..., 0], b[..., 1], b[..., 2]
    ar = (R - G > 55) & (Lb < 185) & (Lb > 90)
    box = np.zeros_like(ar)
    box[560:600, 680:740] = True
    box[560:600, 860:920] = True
    lab, n = ndi.label(ar & box)
    nips = []
    for i in range(1, n + 1):
        yy, xx = np.nonzero(lab == i)
        if len(yy) < 30:
            continue
        nips.append(dict(x=float(xx.mean()), y=float(yy.mean()), w=int(xx.max() - xx.min() + 1),
                         h=int(yy.max() - yy.min() + 1), px=int(len(yy))))
    out['areolae'] = sorted(nips, key=lambda d: d['x'])
    out['nipples_rules_v15'] = [dict(x=708.9, y=579.0), dict(x=891.1, y=579.0)]
    # current breast outline ink (bare): skeleton of dark pixels in the chest box,
    # minus the torso / arm contours (x < 641 or x > 959) and the areolae
    ink = (Lb < 90)
    m = np.zeros_like(ink)
    m[540:665, 641:800] = True
    sk = skeletonize(ink & m)
    yy, xx = np.nonzero(sk)
    pts = sorted(zip(xx.tolist(), yy.tolist()))
    # keep the lower contour: for each x the lowest skeleton point; lateral part: per y the min x
    lower = {}
    for x, y in pts:
        if x >= 660:
            lower[x] = max(lower.get(x, 0), y)
    lateral = {}
    for x, y in pts:
        if y < 625 and x < 672:
            lateral[y] = min(lateral.get(y, 9999), x)
    out['outline_now_left'] = dict(
        lateral=[dict(y=int(y), x=int(x)) for y, x in sorted(lateral.items()) if y % 3 == 0],
        lower=[dict(x=int(x), y=int(y)) for x, y in sorted(lower.items()) if x % 4 == 0])
    lowest = max(lower.items(), key=lambda kv: kv[1])
    out['outline_now_left']['lowest'] = dict(x=int(lowest[0]), y=int(lowest[1]))
    lat_min = min(lateral.items(), key=lambda kv: kv[1]) if lateral else None
    out['outline_now_left']['medial_end_x'] = int(max(lower.keys()))
    out['outline_now_left']['lateral_min_x'] = dict(y=int(lat_min[0]), x=int(lat_min[1])) if lat_min else None
    out['width_now_left'] = int(max(lower.keys()) - min(lateral.values()))
    # torso contour per row (left): the ink run nearest x 636
    torso = []
    for y in range(540, 690, 10):
        r = np.where(Lb[y, 615:650] < 80)[0]
        if len(r):
            torso.append(dict(y=y, x_left=int(615 + r.mean()), x_right=int(1600 - (615 + r.mean()))))
    out['torso_contour'] = torso
    # hem band, underbust strip and tan line per column (clothed + bare)
    red = (c[..., 0] > 140) & (c[..., 1] < 95) & (c[..., 2] < 95)
    cols = []
    Rb, Gb = b[..., 0], b[..., 1]
    Rc, Gc = c[..., 0], c[..., 1]
    for x in range(644, 801, 4):
        r = np.where(red[580:670, x])[0]
        if len(r) == 0:
            continue
        runs = [q for q in np.split(r, np.where(np.diff(r) > 2)[0] + 1) if len(q) >= 5]
        if not runs:
            continue
        run = runs[-1]
        top, bot = run[0] + 580, run[-1] + 580
        while Lc[top - 1, x] < 90:
            top -= 1
        while Lc[bot + 1, x] < 90:
            bot += 1
        def tan_from(Lx, Rx, Gx, y):
            while y < 700:
                if Lx[y, x] >= 90 and Lx[y, x] < 194 and (Rx[y, x] - Gx[y, x]) > 50:
                    return y
                y += 1
            return None
        yc = tan_from(Lc, Rc, Gc, bot + 1)
        yb = tan_from(Lb, Rb, Gb, bot - 6)
        cols.append(dict(x=x, hem_top=int(top), hem_bottom=int(bot),
                         strip_rows=int(yc - bot - 1) if yc else None,
                         clothed_tan_from=yc, bare_tan_from=yb))
    out['hem_columns_left'] = cols
    # colours of the reveal and the area under the fold (front vs what a shaded underside needs)
    def hx(p):
        return '#%02X%02X%02X' % tuple(int(v) for v in p)
    samp = {}
    for k, (x, y) in {'pale_upper': (720, 545), 'pale_mid': (700, 600), 'pale_lateral_edge': (662, 600),
                      'pale_medial': (780, 590), 'areola': (704, 579), 'nipple': (709, 579),
                      'tan_reveal': (709, 632), 'tan_under_fold': (709, 652), 'tan_ribs': (709, 680)}.items():
        samp[k] = hx(b[y - 1:y + 2, x - 1:x + 2].reshape(-1, 3).mean(0))
    out['palette_bare'] = samp
    samp = {}
    for k, (x, y) in {'shirt_lit': (700, 570), 'shirt_fold_shadow': (650, 600), 'hem_red': (709, 605),
                      'strip': (709, 618), 'tan_reveal': (709, 632)}.items():
        samp[k] = hx(c[y - 1:y + 2, x - 1:x + 2].reshape(-1, 3).mean(0))
    out['palette_clothed'] = samp
    # logo bbox (clothed): red pixels right of the V, above the hem
    logo = red.copy()
    logo[:, :830] = False
    logo[:, 940:] = False
    logo[:530] = False
    logo[592:] = False
    yy, xx = np.nonzero(logo)
    out['logo_bbox'] = dict(x0=int(xx.min()), y0=int(yy.min()), x1=int(xx.max()), y1=int(yy.max()))
    # collar trim lower edge per column (clothed)
    collar = []
    for x in range(660, 801, 10):
        r = np.where(red[440:565, x])[0]
        if len(r):
            bot = r[-1] + 440
            while Lc[bot + 1, x] < 90:
                bot += 1
            collar.append(dict(x=x, lower_edge=int(bot)))
    out['collar_lower_edge'] = collar
    return out


# -------------------------------------------------------------- back view
def measure_back(levels_side, fb):
    b = load(v14('back', 'bare'))
    L = lum(b)
    rows = []
    for name, ys in levels_side.items():
        y = int(round(from_side(ys, fb)))
        r = np.where(L[y, 640:700] < 80)[0]
        q = np.where(L[y, 990:1040] < 80)[0]
        xl = int(640 + r.mean()) if len(r) else None
        xr = int(990 + q.mean()) if len(q) else None
        rows.append(dict(level=name, y_back=y, torso_left=xl, torso_right=xr,
                         width=(xr - xl) if xl and xr else None))
    return rows


def front_torso_width(levels_front):
    b = load(v14('front', 'bare'))
    L = lum(b)
    rows = []
    for name, y in levels_front.items():
        y = int(round(y))
        r = np.where(L[y, 615:650] < 80)[0]
        q = np.where(L[y, 950:985] < 80)[0]
        xl = int(615 + r.mean()) if len(r) else None
        xr = int(950 + q.mean()) if len(q) else None
        rows.append(dict(level=name, y_front=y, torso_left=xl, torso_right=xr,
                         width=(xr - xl) if xl and xr else None))
    return rows


def main():
    os.makedirs(MEASURE, exist_ok=True)
    checks = {}
    for view, (x0, x1) in (('front', (790, 880)), ('herleft', (800, 890))):
        a = load(v14(view, 'bare'))
        checks[view] = dict(crown_auto=auto_crown(a, x0, x1), sole_auto=auto_sole(a))
    checks['back'] = dict(sole_auto=auto_sole(load(v14('back', 'bare'))))
    F = fits()
    side = measure_side()
    front = measure_front()
    ff = F['front']['chest']
    fb = F['back']['upper']
    # side levels (side px)
    hem0 = side['hem_at_front']
    lv_side = {'breast_top': side['top']['y'], 'nipple': side['nipple']['y'], 'hem_top_at_apex': hem0['top'],
               'hem_bottom_at_apex': hem0['bottom'], 'fold': side['fold']['y']}
    tl = [d['y'] for d in side['tan_line'] if 700 <= d['x'] <= 730]
    if tl:
        lv_side['bare_tan_line_front'] = float(np.median(tl))
    # in front px under each transform
    table = {}
    for name, ys in lv_side.items():
        row = dict(side=ys)
        for k in ('chest', 'upper', 'global', 'crown_sole'):
            row['front_' + k] = from_side(ys, F['front'][k])
        row['back_upper'] = from_side(ys, fb)
        row['HH_from_crown_side'] = (ys - LANDMARKS['herleft']['crown']['y']) / (LANDMARKS['herleft']['chin']['y'] - LANDMARKS['herleft']['crown']['y'])
        table[name] = row
    # front now, mapped to side px with the chest transform
    nowL = front['hem_columns_left']
    apex_col = min(nowL, key=lambda d: abs(d['x'] - 708))
    lv_front_now = {'breast_top': 545.0, 'nipple': 579.0, 'hem_top_at_apex': apex_col['hem_top'],
                    'hem_bottom_at_apex': apex_col['hem_bottom'], 'fold': float(front['outline_now_left']['lowest']['y']),
                    'bare_tan_line_front': apex_col['bare_tan_from']}
    now = {}
    hhf = LANDMARKS['front']['chin']['y'] - LANDMARKS['front']['crown']['y']
    for k, y in lv_front_now.items():
        now[k] = dict(front=y, in_side_px_chest=to_side(y, ff), in_side_px_upper=to_side(y, F['front']['upper']),
                      HH_from_crown_front=(y - LANDMARKS['front']['crown']['y']) / hhf)
    back = measure_back({k: v for k, v in lv_side.items() if k in ('breast_top', 'nipple', 'fold')}, fb)
    fw = front_torso_width({k: from_side(v, ff) for k, v in lv_side.items() if k in ('breast_top', 'nipple', 'fold')})
    landmark_table = {}
    for name in ('crown', 'chin', 'shoulder', 'notch', 'navel', 'bandaid', 'sole'):
        if name in LANDMARKS['front'] and name in LANDMARKS['herleft']:
            yf = LANDMARKS['front'][name]['y']
            ys = LANDMARKS['herleft'][name]['y']
            landmark_table[name] = dict(front=yf, side=ys,
                                        front_in_side_px={k: to_side(yf, F['front'][k]) for k in ('upper', 'chest', 'global', 'crown_sole')},
                                        residual_upper=to_side(yf, F['front']['upper']) - ys,
                                        residual_chest=to_side(yf, ff) - ys)
    align = dict(
        about='Per-view vertical maps into the common frame = her-left (side) pixels: y_side = s * y_view + t. '
              'Uniform scale, so x distances scale by s too. x: front axis x=800 (bare chest mirror-symmetric), '
              'back axis x=836, her-right x = 1663 - x_herleft. HH = head height (chin - crown): front 331, side 334.',
        canvases=dict(front=[1696, 2528], herleft=[1664, 2496], herright=[1664, 2496], back=[1664, 2496]),
        landmarks=LANDMARKS, auto_checks=checks, transforms=F,
        recommended=dict(front='chest', back='upper', herright='identity',
                         why='The bust hangs from the ribcage: anchor on the front\'s own clavicles (jugular notch) '
                             'with the upper-body scale. The front head/neck (fix16/front is rebuilding it; neck 18 px '
                             'longer than the side) and the front navel (28 px high vs the side after head alignment; '
                             'RULES_V15 G1-C) are known outliers and are not used.'),
        landmark_residuals=landmark_table,
        axes=dict(front_x=FRONT_AXIS_X, back_x=BACK_AXIS_X, herright='x_hr = 1663 - x_hl'))
    meas = dict(side=side, front=front, levels_side_to_front=table, front_now_levels=now,
                back_torso_at_levels=back, front_torso_at_levels=fw)
    with open(os.path.join(MEASURE, 'align.json'), 'w') as f:
        json.dump(rnd(align, 3), f, indent=1)
    with open(os.path.join(MEASURE, 'measurements.json'), 'w') as f:
        json.dump(rnd(meas, 2), f, indent=1)
    # short console report
    print('auto checks', checks)
    for k, v in F['front'].items():
        print('front', k, {kk: rnd(vv, 3) for kk, vv in v.items() if kk in ('s', 't', 'residuals')})
    print('back upper', rnd(F['back']['upper'], 3))
    print('side apex', side['apex'], 'fold', side['fold'], 'top', side['top'])
    print('side projection', rnd(side['projection'], 1), 'heights', rnd(side['heights'], 3))
    print('side hem at front', side['hem_at_front'], 'shirt lowest contour row', side['shirt_lowest_contour_row'])
    print('side tan line', side['tan_line'][:6])
    print('levels side -> front:')
    for k, v in table.items():
        print('  %-22s' % k, rnd(v, 1))
    print('front now:')
    for k, v in now.items():
        print('  %-22s' % k, rnd(v, 2))
    print('front areolae', rnd(front['areolae'], 1))
    print('front outline now', front['outline_now_left']['lowest'], 'medial end', front['outline_now_left']['medial_end_x'],
          'lateral min', front['outline_now_left']['lateral_min_x'], 'width', front['width_now_left'])
    print('back torso', back)
    print('front torso', fw)
    print('landmarks', json.dumps(rnd(landmark_table, 1)))


if __name__ == '__main__':
    main()
