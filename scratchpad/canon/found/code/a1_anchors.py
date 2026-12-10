#!/usr/bin/env python3
"""A1: anchor table v2, measured on final_E2_MB (front frame 1936x2903), checked against T5 and T5's measure.json.

Writes found/anchors_v2.json and found/checks/a1_checks.json (+ a half-size overlay for the lead, clothed art only).
Confidence tags: M = measured here from the art by code; M0 = carried from tall5/measure.json (T0 measured) through the
exact tall5 transform; S = from a spec (ARTICULATION_SPEC §2.2/§2.14, OUTFIT_SPEC) and marked with its section;
E = estimated (anatomy fractions or design placement) and to be re-measured on B1 or the proxy.
Run: nice python3 a1_anchors.py
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from detect import Frame, detect_item, freckles
from scipy import ndimage as ndi
from items_def import ITEMS, SPEC_ITEMS

P = json.load(open(T5_PARAMS))
M0 = json.load(open(T5_MEASURE))
K, CX0, YB, DX = P['k'], P['CX'], P['YB'], P['DX']


def t0_to_t5(x, y):
    """tall5 transform: head (y<490) shifted +DX; below the neck base, scaled by k about (CX0+DX, YB)."""
    if y < 490:
        return x + DX, y
    return CX0 + DX + (x - CX0) * K, YB + (y - YB) * K


def lin_fit(ys, xs):
    A = np.vstack([ys, np.ones_like(ys)]).T
    (m, c), *_ = np.linalg.lstsq(A, xs, rcond=None)
    return float(m), float(c)          # x = m*y + c


def angle_from_vertical(m):
    return float(np.degrees(np.arctan(m)))


def measure(fr):
    out = {}
    fig = fr.fig
    ys = np.where(fig.any(1))[0]; xs = np.where(fig.any(0))[0]
    out['outline_extent'] = dict(top=int(ys.min()), bottom=int(ys.max()), left=int(xs.min()), right=int(xs.max()))
    inn = fr.inner
    # --- skull top: circle fit to the inner edge of the outline on the shaved side, centre held on x = 950 ---
    pts = []
    for y in range(177, 379):
        row = inn[y, 1005:1100]
        idx = np.flatnonzero(row)
        if idx.size:
            x = 1005 + idx.max()
            if 1010 <= x <= 1095:
                pts.append((x, y))
    pts = np.array(pts, float)
    cx = 950.0
    A = np.vstack([2 * pts[:, 1], -np.ones(len(pts))]).T
    b = (pts[:, 0] - cx) ** 2 + pts[:, 1] ** 2
    (cy, kk), *_ = np.linalg.lstsq(A, b, rcond=None)
    r = np.sqrt(cy ** 2 - kk)
    out['skull_top'] = dict(y=float(cy - r), x=cx, n_pts=len(pts), rms=float(np.sqrt(np.mean(
        (np.hypot(pts[:, 0] - cx, pts[:, 1] - cy) - r) ** 2))))
    # --- chin: lowest face-skin pixel on the centre line above the choker strap ---
    col = fr.C[440:505, 948:953].mean(1) > 14
    lit = fr.L[440:505, 948:953].mean(1) > 45
    sk = np.flatnonzero(col & lit)
    out['chin_skin_bottom'] = dict(y=int(440 + sk.max()), x=950)
    # --- choker strap rows at x 930 and 975 (beside the centre stud) ---
    rows = []
    for x in (930, 975):
        dk = fr.L[480:545, x] < 22
        lab_, n_ = ndi.label(dk)
        run = np.flatnonzero(lab_ == lab_[510 - 480]) + 480
        colv = fr.L[:, x].astype(float)
        def cross(y_in, y_out):
            # sub-pixel 50% crossing between the strap (y_in) and the skin (y_out) along the column
            a, b = colv[y_in], colv[y_out]; mid = (a + b) / 2
            step = 1 if y_out > y_in else -1
            for y in range(y_in, y_out, step):
                if (colv[y] - mid) * (colv[y + step] - mid) <= 0:
                    return y + step * (mid - colv[y]) / (colv[y + step] - colv[y] + 1e-9)
            return float(y_in)
        rows.append((round(cross(int(run.min()) + 1, int(run.min()) - 4), 2), round(cross(int(run.max()) - 1, int(run.max()) + 4), 2)))
    out['choker_rows'] = dict(top=float(np.mean([a for a, _ in rows])), bottom=float(np.mean([b for _, b in rows])), per_x=rows)
    # --- shoulder tops: interior top contour at the tall5-mapped shoulder-top x ---
    st = {}
    for side, key in (('R', 'left_image'), ('L', 'right_image')):
        x0, y0 = M0['shoulder_line']['shoulder_tops'][key]
        x5, y5 = t0_to_t5(x0, y0)
        xi = int(round(x5))
        colm = inn[540:700, xi]
        st[side] = dict(x=xi, y=int(540 + np.flatnonzero(colm).min()), mapped_from_t0=[round(x5, 2), round(y5, 2)])
    out['shoulder_tops'] = st
    # --- widest shoulder row (T0 y 620, width 481) mapped ---
    yw = YB + (M0['shoulder_line']['widest_shoulder_row_y'] - YB) * K
    rr = fr.runs(yw, inn)
    out['shoulder_width_row'] = dict(y=float(yw), width=int(rr[-1][1] - rr[0][0] + 1),
                                     mapped_width=float(M0['shoulder_line']['width_at_620'] * K))
    # --- armpit gap: first row where the arm separates from the torso (3 figure runs) ---
    ap = {}
    for y in range(700, 1000):
        r3 = fr.runs(y, fig, minw=6)
        if len(r3) >= 3:
            ap['first_row_3runs'] = y
            ap['R_gap'] = [r3[0][1] + 1, r3[1][0] - 1]
            ap['L_gap'] = [r3[-2][1] + 1, r3[-1][0] - 1]
            break
    out['armpit_gap'] = ap
    # --- soles: lowest interior row of each boot ---
    so = {}
    for side, (xa, xb) in (('R', (700, 950)), ('L', (960, 1200))):
        cols = inn[2700:2903, xa:xb]
        yy = np.where(cols.any(1))[0]
        so[side] = int(2700 + yy.max())
    out['soles_interior'] = so
    # --- leg gap top: first row below the crotch where background shows between the legs ---
    lg = None
    for y in range(1450, 2000):
        r2 = [r for r in fr.runs(y, fig, minw=6) if 560 < r[0] < 1400 or 560 < r[1] < 1400]
        if len(r2) >= 2:
            lg = y; break
    out['leg_gap_top'] = lg
    # --- arm axes (horizontal slice midpoints are on the axis of a tilted limb) ---
    arms = {}
    for side in ('R', 'L'):
        mids = []
        for y in range(ap['first_row_3runs'] + 12, 1140):
            rr = fr.runs(y, fig, minw=6)
            if len(rr) < 3:
                continue
            a = rr[0] if side == 'R' else rr[-1]
            mids.append((y, (a[0] + a[1]) / 2, a[1] - a[0] + 1))
        mids = np.array(mids, float)
        arms[side] = mids
    out['_arm_mids'] = arms
    # --- leg axes from the leg runs below the leg gap ---
    legs = {}
    for side in ('R', 'L'):
        mids = []
        for y in range(lg + 10, 2400):
            rr = [r for r in fr.runs(y, fig, minw=6) if 560 < (r[0] + r[1]) / 2 < 1400]
            if len(rr) < 2:
                continue
            a = rr[0] if side == 'R' else rr[-1]
            mids.append((y, (a[0] + a[1]) / 2, a[1] - a[0] + 1))
        legs[side] = np.array(mids, float)
    out['_leg_mids'] = legs
    # --- tee hem, belt and boot collar rows on the centre line (temp outfit features) ---
    colL = fr.L[:, 950]
    out['tee_hem_centre'] = int(1000 + np.flatnonzero(colL[1000:1100] > 50).min())
    xs_ = np.arange(860, 1040)
    belt_top = [int(1140 + np.flatnonzero(fr.L[1140:1200, x] < 25).min()) for x in (860, 1040)]
    out['belt_top_at_x860_1040'] = belt_top
    # --- 45-degree shoulder points (fix round 2): where a 45-degree line from the upper outside touches the shoulder ---
    sp = {}
    for side in 'RL':
        xs_s = np.arange(int(CX0 + DX - 330), int(CX0 + DX - 170)) if side == 'R' else np.arange(int(CX0 + DX + 170), int(CX0 + DX + 330))
        tops = np.array([540 + np.flatnonzero(inn[540:800, x]).min() for x in xs_s], float)
        k = int(np.argmin(tops - np.abs(xs_s - (CX0 + DX))))
        sp[side] = dict(x=int(xs_s[k]), y=float(tops[k]))
    out['shoulder_points_45'] = sp
    out['widths'] = width_table(fr)
    return out


def _skin(fr):
    a, b = fr.lab[..., 1], fr.lab[..., 2]
    return (fr.L > 50) & (a > 6) & (b > 6) & (fr.C > 10)


def width_table(fr, mask=None):
    """Per-row width profile of the front (fix round 2): every run of the figure interior (fr.inner, the measure the
    tall5 widths used) on every row, with what each edge is: skin (bare) or not (clothes, boots, hair). A run with skin
    at both edges is a bare run; the whole row is the clothed composite. Row strings: 'x0-x1k' per run, k = b (both
    edges skin), c (neither), m (one of each)."""
    sk = _skin(fr)
    mk = fr.inner if mask is None else mask
    ys = np.where(mk.any(1))[0]
    rows, summ = [], []
    for y in range(int(ys.min()), int(ys.max()) + 1):
        rr = fr.runs(y, mk, minw=2)
        toks, runs = [], []
        for a, b in rr:
            def edge(x_in):
                # 3-9 px inside the edge: past the outline's inner anti-aliasing
                xa, xb = sorted((x_in + (3 if x_in == a else -3), x_in + (9 if x_in == a else -9)))
                xa, xb = max(xa, a), min(xb, b)
                win = sk[max(y - 1, 0):y + 2, xa:xb + 1]
                return bool(win.size and win.mean() >= 0.5)
            el, er = edge(a), edge(b)
            k = 'b' if (el and er) else ('c' if not (el or er) else 'm')
            toks.append(f'{a}-{b}{k}'); runs.append((a, b, k))
        rows.append(' '.join(toks))
        if y % 10 == 0 and runs:
            summ.append(dict(y=y, span=[runs[0][0], runs[-1][1]], span_w=runs[-1][1] - runs[0][0] + 1,
                             runs=[[a, b, b - a + 1, k] for a, b, k in runs]))
    return dict(y0=int(ys.min()), rows=rows, every_10=summ)


ELBOW_DISCS = {'R': ((566, 928), (600, 950)), 'L': ((1366, 930), (1324, 958))}   # T8 flush: elbow point, crook


def fit_limbs(m, fr):
    """Arms: the upper arm touches the torso under the tee sleeve down to the armpit-gap row, so its axis is taken
    parallel to the outer arm contour, through the elbow centre (arm slice midpoint at the elbow-disc rows)."""
    res = {}
    for side, mids in m['_arm_mids'].items():
        ys, xs, ws = mids[:, 0], mids[:, 1], mids[:, 2]
        ye = float(np.mean([ELBOW_DISCS[side][0][1], ELBOW_DISCS[side][1][1]]))
        rr = fr.runs(ye, fr.fig, minw=6)
        a = rr[0] if side == 'R' else rr[-1]
        xe = (a[0] + a[1]) / 2
        # outer contour of the upper arm, rows 640-880
        oy, ox = [], []
        for y in range(640, 881, 2):
            r_ = fr.runs(y, fr.fig, minw=6)
            ox.append(r_[0][0] if side == 'R' else r_[-1][1]); oy.append(y)
        mo, co = lin_fit(np.array(oy, float), np.array(ox, float))
        dh = abs((mo * ye + co) - xe)
        half = dh * np.cos(np.arctan(mo))
        fsel = (ys > ye + 25) & (ys < 1120)
        ml, cl = lin_fit(ys[fsel], xs[fsel])
        res[side] = dict(upper=dict(m=mo, c=xe - mo * ye, angle_from_vertical=angle_from_vertical(mo)),
                         fore=dict(m=ml, c=cl, angle_from_vertical=angle_from_vertical(ml)),
                         elbow=dict(x=float(xe), y=ye), upper_half_width=float(half), outer_contour=dict(m=mo, c=co))
    legs = {}
    for side, mids in m['_leg_mids'].items():
        ys, xs, ws = mids[:, 0], mids[:, 1], mids[:, 2]
        th = (ys < 1880)
        mt, ct = lin_fit(ys[th], xs[th])
        # knee: the narrowest leg row between 1850 and 2050 (above the calf), smoothed
        sel = (ys >= 1850) & (ys <= 2050)
        wsm = np.convolve(ws[sel], np.ones(9) / 9, mode='same')
        kn = int(ys[sel][4:-4][np.argmin(wsm[4:-4])])
        sh = (ys > kn + 40) & (ys < 2380)
        ms, cs = lin_fit(ys[sh], xs[sh])
        legs[side] = dict(thigh=dict(m=mt, c=ct, angle_from_vertical=angle_from_vertical(mt)),
                          shin=dict(m=ms, c=cs, angle_from_vertical=angle_from_vertical(ms)),
                          knee_row=kn, knee_x=float(mt * kn + ct))
    return res, legs


def item_shift(ref, fr, it, pad=3, search=4):
    """Template match of the reference item patch (L channel, item mask dilated) in another frame: (dx, dy, ncc)."""
    x0, y0, x1, y1 = it['bbox']
    x0 -= pad; y0 -= pad; x1 += pad + 1; y1 += pad + 1
    tpl = ref.L[y0:y1, x0:x1].astype(np.float32)
    S_ = fr.L[y0 - search:y1 + search, x0 - search:x1 + search].astype(np.float32)
    r = cv2.matchTemplate(S_, tpl, cv2.TM_CCOEFF_NORMED)
    _, mx, _, loc = cv2.minMaxLoc(r)
    dx, dy = loc[0] - search, loc[1] - search
    # sub-pixel by parabola
    def sub(a, b, c):
        den = a - 2 * b + c
        return 0.0 if abs(den) < 1e-9 else 0.5 * (a - c) / den
    lx, ly = loc
    sx = sub(r[ly, lx - 1], r[ly, lx], r[ly, lx + 1]) if 0 < lx < r.shape[1] - 1 else 0.0
    sy = sub(r[ly - 1, lx], r[ly, lx], r[ly + 1, lx]) if 0 < ly < r.shape[0] - 1 else 0.0
    return float(dx + sx), float(dy + sy), float(mx)


def _swoosh_full():
    """Full drawn extent of the swooshes from A2's tattoos.json (the completion included)."""
    tj = os.path.join(FOUND, 'tattoos', 'tattoos.json')
    if os.path.exists(tj):
        t = json.load(open(tj))['tattoos']
        R_, L_ = t['swoosh_R']['bbox_1x'], t['swoosh_L']['bbox_1x']
        return dict(y_full=[min(R_[1], L_[1]), max(R_[3], L_[3])], y_full_R=[R_[1], R_[3]], y_full_L=[L_[1], L_[3]], y_full_src='A2 tattoos.json')
    return dict(y_full=[1140.0, 1189.0], y_full_src='A2 drawn extent (tattoos.json absent: last known values)')


EYE_BOXES = {'R': (870, 325, 935, 372), 'L': (972, 318, 1040, 362)}


def measure_eye(fr, side):
    """Eye centre on the E2 eyes (fix round 2). The pupil is a vertical slit and both lids cover the top and bottom of
    the iris, so the iris circle cannot be fitted; the centre is taken as the slit pupil's x (dark columns below the
    lash line) and the row of the catchlight (the bright blob ringed by iris, not the sclera). ARTICULATION_SPEC §2.2
    gives the same two numbers within 1 px."""
    x0, y0, x1, y1 = EYE_BOXES[side]
    Ls = fr.L[y0:y1, x0:x1]; As = fr.lab[y0:y1, x0:x1, 1]
    red = (As > 22) & (Ls < 62)
    near = ndi.binary_dilation(red, iterations=3)
    cl = (Ls > 70) & near
    lb, n = ndi.label(cl); best = None
    for i in range(1, n + 1):
        ci = lb == i
        if not (3 <= ci.sum() <= 40): continue
        ring = ndi.binary_dilation(ci, iterations=2) & ~ci
        mr = float(Ls[ring].mean())
        if mr < 40 and (best is None or mr < best[0]): best = (mr, ci)
    ys, xs = np.nonzero(best[1]); cx, cy = float(xs.mean() + x0), float(ys.mean() + y0)
    band = fr.L[int(cy) - 1:int(cy) + 11, int(cx) - 10:int(cx) + 11]
    dk = (band < 8).sum(0).astype(float); xs_ = np.arange(int(cx) - 10, int(cx) + 11)
    w = np.where(dk >= 6, dk, 0); px = float((w * xs_).sum() / w.sum())
    return dict(x=round(px, 2), y=round(cy, 2), catchlight=[round(cx, 2), round(cy, 2)], slit_cols=int((w > 0).sum()))


SOFT_CONF = ('S', 'E', 'S/E', 'S-derived', 'E-design', 'M-jeans')


def must_remeasure(table):
    """Every row, pivot and design anchor whose value is a spec number or an estimate (or measured through clothes in a
    way that cannot key across views): these are re-measured on B1 before any view registers against them."""
    out = []
    for grp in ('rows', 'pivots', 'design_anchors'):
        for k, v in table[grp].items():
            if isinstance(v, dict) and (v.get('conf') in SOFT_CONF or str(v.get('conf', '')).startswith('E')):
                out.append(dict(group=grp, id=k, conf=v.get('conf'), value=v.get('y', v.get('bloom_centre', v.get('centre'))),
                                why=v.get('note') or v.get('src') or v.get('rule') or ''))
    return out


def main():
    F = Frame(load_rgb(FINAL)); T = Frame(load_rgb(T5))
    mF, mT = measure(F), measure(T)
    armsF, legsF = fit_limbs(mF, F)
    armsT, legsT = fit_limbs(mT, T)
    checks = []

    def chk(name, a, b, tol=1.0, note=''):
        d = float(np.max(np.abs(np.atleast_1d(np.array(a, float)) - np.atleast_1d(np.array(b, float)))))
        checks.append(dict(check=name, final=a, other=b, diff=round(d, 3), tol=tol, ok=bool(d <= tol), note=note))

    # ---- final vs T5 (same detectors) ----
    for k in ('top', 'bottom', 'left', 'right'):
        chk('outline_extent.' + k + ' final vs T5', mF['outline_extent'][k], mT['outline_extent'][k])
    chk('skull_top final vs T5', mF['skull_top']['y'], mT['skull_top']['y'])
    chk('skull_top re-fit vs tall5 measure.json (T0 circle fit, ±3 stated)', mF['skull_top']['y'], M0['skull_top']['y'], 3.0,
        'same method re-implemented; measure.json gives 157.0-162.7 over its centre range')
    chk('chin skin bottom final vs T5', mF['chin_skin_bottom']['y'], mT['chin_skin_bottom']['y'])
    chk('chin skin bottom vs measure.json (face skin runs to 492-493)', mF['chin_skin_bottom']['y'], 492.5, 1.0)
    chk('choker top vs measure.json 494.5', mF['choker_rows']['top'], M0['choker']['top'], 1.0)
    chk('choker bottom vs measure.json 527.5', mF['choker_rows']['bottom'], M0['choker']['bottom'], 1.0)
    for s in ('R', 'L'):
        chk(f'shoulder top {s} final vs T5', mF['shoulder_tops'][s]['y'], mT['shoulder_tops'][s]['y'])
        checks.append(dict(check=f'shoulder top {s} vs measure.json mapped (info)', final=mF['shoulder_tops'][s]['y'],
                           other=mF['shoulder_tops'][s]['mapped_from_t0'][1], diff=round(abs(mF['shoulder_tops'][s]['y'] - mF['shoulder_tops'][s]['mapped_from_t0'][1]), 2),
                           tol=None, ok=None, note='info: same outline-redraw offset, on a steep shoulder slope'))
        chk(f'sole {s} final vs T5', mF['soles_interior'][s], mT['soles_interior'][s])
    so0 = M0['soles']
    chk('sole R vs tall5 BUILD.md T5 value 2842', mF['soles_interior']['R'], 2842, 1.0)
    chk('sole L vs tall5 BUILD.md T5 value 2846', mF['soles_interior']['L'], 2846, 1.0)
    chk('sole R vs measure.json 2435 mapped', mF['soles_interior']['R'], t0_to_t5(0, so0['left_boot'])[1], 1.5, 'mapped 2843.1; outline redraw')
    chk('sole L vs measure.json 2438 mapped', mF['soles_interior']['L'], t0_to_t5(0, so0['right_boot'])[1], 1.5, 'mapped 2846.7; outline redraw')
    checks.append(dict(check='widest shoulder row width vs measure.json 481 mapped (info)', final=mF['shoulder_width_row']['width'],
                       other=mF['shoulder_width_row']['mapped_width'], diff=round(abs(mF['shoulder_width_row']['width'] - mF['shoulder_width_row']['mapped_width']), 2),
                       tol=None, ok=None, note='info: tall5 redrew the 5 px outline over the scaled silhouette edge, so interior widths sit a few px inside the mapped T0 widths'))
    chk('armpit gap row final vs T5', mF['armpit_gap']['first_row_3runs'], mT['armpit_gap']['first_row_3runs'])
    chk('leg gap top final vs T5', mF['leg_gap_top'], mT['leg_gap_top'])
    for s in ('R', 'L'):
        chk(f'elbow {s} final vs T5', [armsF[s]['elbow']['x'], armsF[s]['elbow']['y']], [armsT[s]['elbow']['x'], armsT[s]['elbow']['y']])
        chk(f'knee row {s} final vs T5', legsF[s]['knee_row'], legsT[s]['knee_row'])
    for k in ('left', 'right', 'bottom'):
        chk('outline_extent.' + k + ' vs tall5 build_params', mF['outline_extent'][k], P['fig_' + k], 1.0)

    # ---- items ----
    items = {}
    for it in ITEMS:
        a = detect_item(F, it); b = detect_item(T, it)
        dx, dy, ncc = item_shift(F, T, a)
        rec = {k: v for k, v in a.items() if k != 'mask'}
        rec.update(dict(group=it['group'], side=it['side'], kind=it['kind'], desc=it['desc'], conf='M',
                        detector={k: it[k] for k in ('win', 'seed', 'lmin', 'lmax', 'cmax') if k in it} |
                        {k: it[k] for k in ('bg', 'mode', 'fill') if k in it}))
        items[it['id']] = rec
        chk(f'item {it["id"]} template shift in T5', [dx, dy], [0.0, 0.0], 1.0, f'ncc {ncc:.3f}')
        if b is not None:
            dd = [a['cx'] - b['cx'], a['cy'] - b['cy']]
            checks.append(dict(check=f'item {it["id"]} threshold-detector centre final vs T5 (info)', final=[a['cx'], a['cy']],
                               other=[b['cx'], b['cy']], diff=round(float(np.max(np.abs(dd))), 3), tol=None, ok=None,
                               note='info only: the T8 skin pass repainted the skin around the navel and swooshes, so a threshold boundary moves; the template shift above is the gate'))
    # face freckles
    fk = freckles(F, (860, 350, 1070, 415))
    items['face_freckles'] = dict(group='skin', side='C', kind='freckle_field', count_detected=len(fk),
                                  count_built=47, box=[860, 350, 1070, 415], dots=[[round(x, 1), round(y, 1), a] for x, y, a in fk],
                                  conf='M', desc='T8 face freckles (47 built; the detector sees the clearly visible ones)')

    # ---- eyes (fix round 2: measured, not spec) ----
    eyes = {sd: measure_eye(F, sd) for sd in 'RL'}
    spec_eye = dict(L=(1002, 339), R=(898.5, 348))
    for sd in 'RL':
        chk(f'eye centre {sd} measured (slit pupil x, catchlight row) vs ARTICULATION_SPEC §2.2', [eyes[sd]['x'], eyes[sd]['y']],
            list(spec_eye[sd]), 1.0, 'the spec values are the same two features; the iris circle itself is under both lids')
    F_ma = Frame(load_rgb(os.path.join(S, 'new_body/detail/mouth/final_E2_MA.png')))
    for sd in 'RL':
        e2 = measure_eye(F_ma, sd)
        chk(f'eye centre {sd}: same value on final_E2_MA (same E2 eyes, other mouth)', [eyes[sd]['x'], eyes[sd]['y']], [e2['x'], e2['y']], 0.5)

    # ---- width profile (fix round 2) ----
    wF, wT = mF['widths'], mT['widths']
    def _parse(r):
        return [tuple(int(v) for v in t[:-1].split('-')) + (t[-1],) for t in r.split()] if r else []
    def _cmp(A_, B_):
        dmax, nrun, ndiff_runs, nrows_moved = 0, 0, 0, 0
        for rf_, rt_ in zip(A_['rows'], B_['rows']):
            a_, b_ = _parse(rf_), _parse(rt_)
            if len(a_) != len(b_):
                ndiff_runs += 1; continue
            dm = 0
            for (p0, p1, _), (q0, q1, _) in zip(a_, b_):
                dm = max(dm, abs(p0 - q0), abs(p1 - q1)); nrun += 1
            dmax = max(dmax, dm); nrows_moved += int(dm > 0)
        return dmax, nrun, ndiff_runs, nrows_moved
    oF, oT = width_table(F, F.fig), width_table(T, T.fig)
    d1 = _cmp(oF, oT)
    checks.append(dict(check='width profile, outer silhouette (outline included): every run edge, final vs T5', final=d1[0], other=0, diff=d1[0], tol=1,
                       ok=d1[0] <= 1 and d1[2] == 0, note=f'{d1[1]} runs compared; {d1[2]} rows with a different run count'))
    d2 = _cmp(wF, wT)
    checks.append(dict(check='width profile, figure interior (the table): run edges final vs T5 (info)', final=d2[0], other=0, diff=d2[0], tol=None, ok=None,
                       note=(f'{d2[3]} rows differ, {d2[2]} rows with a different run count: the T8 skin paint (forearm and elbow '
                             'flush, belly) reached the outline\'s inner anti-aliasing, which moves the interior edge by up to 2 px '
                             'while the outline itself is unchanged; the table is the final\'s')))
    nb = sum(1 for r in wF['rows'] for t in r.split() if t.endswith('b'))
    nc = sum(1 for r in wF['rows'] for t in r.split() if t.endswith('c'))
    nm = sum(1 for r in wF['rows'] for t in r.split() if t.endswith('m'))
    checks.append(dict(check='width profile: runs by edge kind (b bare skin both edges, c clothed, m mixed)', final=dict(b=nb, c=nc, m=nm), other=None, diff=None, tol=None, ok=None,
                       note='info'))

    # ---- rows table ----
    h = (mF['soles_interior']['R'] + mF['soles_interior']['L']) / 2 - M0['skull_top']['y']
    head = M0['head_height']
    sole = (mF['soles_interior']['R'] + mF['soles_interior']['L']) / 2
    skull = M0['skull_top']['y']
    def hrow(y): return round((y - skull) / head, 3)
    rows = {
        'crown_skull_top': dict(y=skull, conf='M0', y_refit=round(mF['skull_top']['y'], 2), known_exception=True,
                                note=('key row = %.1f, measure.json\'s circle fit: the 8-head scale (head_px, heads 7.997 = tall5 BUILD) '
                                      'and every h value are built on it, so it stays the key. The same circle fit re-run here on the '
                                      'redrawn outline gives %.2f (final and T5 alike), %.2f px higher. That gap is a known exception to '
                                      'A1\'s 1 px line; it is inside measure.json\'s own stated +-3 and the +-3 px cross-view row bar. A view '
                                      'that measures its own crown by this refit compares against y_refit.') % (skull, mF['skull_top']['y'], skull - mF['skull_top']['y'])),
        'hair_top_outline': dict(y=mF['outline_extent']['top'], conf='M'),
        'eye_line': dict(y=round((eyes['L']['y'] + eyes['R']['y']) / 2, 2), y_L=eyes['L']['y'], y_R=eyes['R']['y'], conf='M',
                         note='catchlight rows of the E2 eyes (measure_eye); ARTICULATION_SPEC §2.2 gives 339 / 348; W3 re-measures on the clean master'),
        'chin': dict(y=M0['chin']['y'], conf='M0', skin_bottom=mF['chin_skin_bottom']['y'],
                     note='jaw lines meet the choker top on the centre line; spec chin tip (950,493)'),
        'choker_top': dict(y=mF['choker_rows']['top'], conf='M'),
        'choker_bottom': dict(y=mF['choker_rows']['bottom'], conf='M'),
        'neck_base': dict(y=YB, x=CX0 + DX, conf='M0'),
        'shoulder_tops': dict(y=float(np.mean([mF['shoulder_tops'][s]['y'] for s in 'RL'])),
                              R=mF['shoulder_tops']['R'], L=mF['shoulder_tops']['L'], conf='M',
                              note='silhouette top at the tall5-mapped shoulder-top x; OUTFIT_SPEC rounds this to ~560'),
        'armpit': dict(y=740, conf='S', src='OUTFIT_SPEC §0', note='skin armpit crease, under the tee sleeve; measure on B1'),
        'arm_torso_gap_top': dict(y=mF['armpit_gap']['first_row_3runs'], conf='M',
                                  note='first row where background shows between arm and torso (the arms touch the tee above it)'),
        'pec_line': dict(y=810, conf='S', src='OUTFIT_SPEC §0', note='under the tee; measure on B1'),
        'tee_hem_centre': dict(y=mF['tee_hem_centre'], conf='M', note='temp outfit'),
        'navel_ball_top': dict(y=items['navel_ball_top']['cy'], conf='M'),
        'navel_ring_centre': dict(y=items['navel_ring']['cy'], conf='M'),
        'navel_spec_row': dict(y=1072, conf='S', src='OUTFIT_SPEC §0'),
        'hip_swooshes': dict(y_top=min(items['swoosh_R']['bbox'][1], items['swoosh_L']['bbox'][1]),
                             y_visible_bottom=max(items['swoosh_R']['bbox'][3], items['swoosh_L']['bbox'][3]),
                             **_swoosh_full(), conf='M (visible) / A2 (full, drawn)',
                             note='the belt hides their lower part in the art; y_full is the extent A2 draws (tattoos.json bbox_1x), '
                                  'which replaces the earlier [1110, 1185] guess (verify round 1); the full crescents await O1'),
        'belt_top_temp': dict(y=float(np.mean(mF['belt_top_at_x860_1040'])), conf='M'),
        'crotch': dict(y=round(skull + 4.0 * head, 1), conf='E', note='4.0h; OUTFIT_SPEC ~1500; measure on B1'),
        'leg_gap_top': dict(y=mF['leg_gap_top'], conf='M', note='thighs touch above this row (inside the temp jeans)'),
        'knee': dict(y=float(np.mean([legsF[s]['knee_row'] for s in 'RL'])), R=legsF['R']['knee_row'], L=legsF['L']['knee_row'],
                     conf='M-jeans', key_row=False,
                     note='narrowest leg row above the calf, measured on the skinny jeans; R and L are 31 px apart, so the mean '
                          'is NOT a +-3 px cross-view key row; re-measure the knee on B1 (bare legs) before any view registers to it; '
                          'OUTFIT_SPEC ~1926'),
        'ankle': dict(y=round(sole - 0.039 * (sole - skull), 1), conf='E',
                      note='0.039 of skull-to-sole above the interior sole; the boot hides it; L7 barefoot rule applies on B1'),
        'sole_interior': dict(y=sole, R=mF['soles_interior']['R'], L=mF['soles_interior']['L'], conf='M'),
        'sole_outline_bottom': dict(y=mF['outline_extent']['bottom'], conf='M'),
    }
    for k, v in rows.items():
        if 'y' in v and isinstance(v['y'], (int, float)):
            v['h'] = hrow(v['y'])
    heads = (sole - skull) / head
    chk('head count (skull to interior sole) / head', round(heads, 3), 8.0, 0.05)
    chk('head count vs tall5 BUILD.md 7.997', round(heads, 3), 7.997, 0.005)

    # ---- pivots ----
    cuffc = {}
    for s, grp in (('R', 'cuff_R'), ('L', 'cuff_L')):
        x0, y0, x1, y1 = (300, 1130, 480, 1280) if s == 'R' else (1440, 1140, 1590, 1275)
        band = (F.L[y0:y1, x0:x1] < 18) & F.interior[y0:y1, x0:x1]
        band = cv2.morphologyEx(band.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        n, lb, st, ce = cv2.connectedComponentsWithStats(band)
        i = 1 + np.argmax(st[1:, 4])
        cuffc[s] = dict(x=float(ce[i][0] + x0), y=float(ce[i][1] + y0), area=int(st[i, 4]))
    shoulder_ball = {}
    # fix round 2: one arm radius for both sides (the mean). The per-side radius (outer contour to elbow centre) differs
    # by 7 px (R 52.2, L 59.5), which is method noise, not anatomy; with it the pivots were 17 px apart in y. The art's
    # own shoulders differ by 10 px (the 45-degree shoulder points: R y 566, L y 576), and the pivots now follow that.
    r_mean = float(np.mean([armsF[s]['upper_half_width'] for s in 'RL']))
    for s in 'RL':
        a = armsF[s]
        r_ = r_mean
        # shoulder ball: on the upper-arm axis, one arm radius below the silhouette top at that x
        y_guess = mF['shoulder_tops'][s]['y'] + r_
        for _ in range(5):
            x_ax = a['upper']['m'] * y_guess + a['upper']['c']
            top = int(540 + np.flatnonzero(F.interior[540:760, int(round(x_ax))]).min())
            y_guess = top + r_
        shoulder_ball[s] = dict(x=float(a['upper']['m'] * y_guess + a['upper']['c']), y=float(y_guess), conf='M-geom',
                                radius_used=round(r_mean, 2), radius_own_side=round(a['upper_half_width'], 2),
                                note=('upper-arm axis, one mean arm radius below the shoulder silhouette at the axis; the R/L gap in y '
                                      'follows the art\'s own shoulder drop (45-degree shoulder points R %.0f, L %.0f); the tee covers the '
                                      'joint, so treat it as ±12 px and re-measure on B1 (bare shoulders)') % (mF['shoulder_points_45']['R']['y'], mF['shoulder_points_45']['L']['y']))
    dpiv = shoulder_ball['L']['y'] - shoulder_ball['R']['y']
    dsp = mF['shoulder_points_45']['L']['y'] - mF['shoulder_points_45']['R']['y']
    chk('upperArm pivots: L-R gap in y matches the art\'s shoulder drop (45-degree shoulder points)', round(dpiv, 2), dsp, 3.0,
        'v1 used each side\'s own arm radius and put the pivots 17.3 px apart against a 10 px shoulder drop')
    chk('45-degree shoulder points final vs T5', [mF['shoulder_points_45'][q]['y'] for q in 'RL'], [mT['shoulder_points_45'][q]['y'] for q in 'RL'])
    # hips: on each thigh axis at 0.530 of skull-to-sole above the sole (greater-trochanter level)
    y_hip = sole - 0.530 * (sole - skull)
    pivots = {
        'head': dict(x=955, y=400, conf='S', src='ARTICULATION_SPEC §2.14 (rough ±20-30)'),
        'neckLow': dict(x=CX0 + DX, y=YB, conf='M0', note='neck base / C7-T1 on the centre line'),
        'eye_centre_L': dict(x=eyes['L']['x'], y=eyes['L']['y'], conf='M', catchlight=eyes['L']['catchlight'],
                             note='slit pupil x and catchlight row (measure_eye); §2.2 gives (1002, 339); W3 confirms on the clean master'),
        'eye_centre_R': dict(x=eyes['R']['x'], y=eyes['R']['y'], conf='M', catchlight=eyes['R']['catchlight'],
                             note='as L; §2.2 gives (898.5, 348)'),
        'tmj_L': dict(x=1040, y=377, conf='S/E', src='§2.2'), 'tmj_R': dict(x=873, y=392, conf='S/E', src='§2.2'),
        'chest': dict(x=CX0 + DX, y=1000, conf='S', src='§2.14'),
        'lumbar': dict(x=CX0 + DX, y=1250, conf='S', src='§2.14'),
        'pelvis': dict(x=CX0 + DX, y=round(y_hip, 1), conf='E', note='between the hip joints'),
    }
    for s in 'RL':
        a = armsF[s]
        pivots[f'clav_{s}'] = dict(x=918 if s == 'R' else 1000, y=575, conf='S', src='§2.14')
        pivots[f'upperArm_{s}'] = shoulder_ball[s]
        pivots[f'forearm_{s}'] = dict(x=a['elbow']['x'], y=a['elbow']['y'], conf='M-geom',
                                      note='arm slice midpoint at the rows of the T8 elbow-point and crook flush discs')
        pivots[f'hand_{s}'] = dict(x=cuffc[s]['x'], y=cuffc[s]['y'], conf='M', note='centre of the cuff band (wrist)')
        lg = legsF[s]
        pivots[f'thigh_{s}'] = dict(x=round(CX0 + DX + (-133 if s == 'R' else 133), 1), y=round(float(y_hip), 1), conf='E',
                                    note='hip joint: 0.530 of skull-to-sole above the sole, ±133 px from the centre line (spec spacing); '
                                         'the jeans-silhouette thigh axis would put it at x %.0f, too wide for a femur head; re-measure on B1' % (lg['thigh']['m'] * y_hip + lg['thigh']['c']))
        pivots[f'shin_{s}'] = dict(x=lg['knee_x'], y=lg['knee_row'], conf='M-geom', note='knee row on the thigh axis')
        ya = rows['ankle']['y']
        pivots[f'foot_{s}'] = dict(x=float(lg['shin']['m'] * ya + lg['shin']['c']), y=ya, conf='E')
    # knuckles and fingertips (the T8 skin pass placed its flush discs on them; v3/v4 build code)
    kn = [(210, 1306), (252, 1304), (292, 1322), (323, 1339), (1612, 1306), (1652, 1310), (1692, 1320), (1722, 1333)]
    tp = [(163, 1396), (218, 1425), (272, 1420), (318, 1394), (1772, 1354), (1740, 1386), (1682, 1399), (1612, 1390)]
    fingers = dict(R=dict(knuckles=kn[:4], tips=tp[:4]), L=dict(knuckles=kn[4:], tips=tp[4:]),
                   conf='M-code', note='positions the T8 build painted its knuckle and fingertip flush on (v3 s_arms, v4 build4); order little->index on R, index->little on L is as listed in that code; thumbs not listed')

    # ---- rest angles ----
    roll = float(np.degrees(np.arctan2(eyes['L']['y'] - eyes['R']['y'], eyes['L']['x'] - eyes['R']['x'])))
    rest = {
        'head_roll_deg': dict(v=round(roll, 2), conf='M', note='measured eye-centre line (fix round 2); spec says about 5° (eye-axis slope -0.087)'),
        'head_turn_deg': dict(v='8-12 toward his right', conf='E', note='spec §2.14; measure against the side view'),
    }
    for s in 'RL':
        a = armsF[s]; sb = shoulder_ball[s]; w = cuffc[s]
        abd = np.degrees(np.arctan2(abs(w['x'] - sb['x']), w['y'] - sb['y']))
        rest[f'shoulder_abduction_{s}_deg'] = dict(v=round(float(abd), 1), conf='M-geom', note='shoulder ball to wrist line from vertical; spec about 34')
        rest[f'upper_arm_from_vertical_{s}_deg'] = dict(v=round(abs(a['upper']['angle_from_vertical']), 1), conf='M')
        rest[f'forearm_from_vertical_{s}_deg'] = dict(v=round(abs(a['fore']['angle_from_vertical']), 1), conf='M')
        rest[f'elbow_in_plane_{s}_deg'] = dict(v=round(abs(a['fore']['angle_from_vertical']) - abs(a['upper']['angle_from_vertical']), 1),
                                               conf='M', note='forearm out beyond the upper arm; spec about 24 (8 carrying + flexion seen rotated)')
        lg = legsF[s]
        rest[f'thigh_from_vertical_{s}_deg'] = dict(v=round(lg['thigh']['angle_from_vertical'], 2), conf='M (jeans)')
        rest[f'shin_from_vertical_{s}_deg'] = dict(v=round(lg['shin']['angle_from_vertical'], 2), conf='M (jeans)')
    rest['forearm_pronation_deg'] = dict(v='70-90 (back of hand shown)', conf='S')
    rest['knees_deg'] = dict(v='0-5', conf='S')

    # ---- design anchors for the tattoos (A2 places them; written specs only) ----
    nipple_y = 812
    mid_clav = lambda s: (CX0 + DX) + (0.5 if s == 'L' else -0.5) * (1227 - 710) / 2 * 1.0
    design = {
        'nipple_R': dict(x=round(mid_clav('R'), 1), y=nipple_y, conf='E', note='flat chest; mid-clavicular line at the pec line (OUTFIT 810); measure on B1'),
        'nipple_L': dict(x=round(mid_clav('L'), 1), y=nipple_y, conf='E', note='as R'),
        'rose': dict(bloom_centre=[1118, 750], bloom_r=44, vine_end=[1182, 592], bbox=[1050, 572, 1232, 808], conf='E-design',
                     rule='his left pec, vine up to the shoulder outside the strap line (strap x 1085 at the band, 1105 at the shoulder); the bandeau top (y 765 sides, 775 centre) cuts the lower third of the bloom'),
        'heart': dict(centre=[CX0 + DX, 1206], w=64, h=56, bottom_point_y=1232, conf='E-design',
                      rule='centred above the pubic hair; its bottom point at the canon waistband centre (y 1230)'),
        'tally': dict(axis_top=[1216, 1420], axis_bottom=[1170, 1752], char_h=98, gap=14, conf='E-design',
                      rule='upper outer-front of his left thigh, running diagonally down; the almond slit (y 1480-1560) shows 2-3 lower strokes of the first 正'),
        'swooshes': dict(R=items['swoosh_R']['bbox'], L=items['swoosh_L']['bbox'], full_rows=_swoosh_full()['y_full'],
                         full_rows_R=_swoosh_full().get('y_full_R'), full_rows_L=_swoosh_full().get('y_full_L'), conf='M+A2',
                         full_rows_src='A2 tattoos.json bbox_1x, the same source as rows.hip_swooshes.y_full',
                         rule='visible parts measured; completed under the belt to a crescent tip above the canon waistband (y 1190)'),
    }

    # ---- per-view frames ----
    views = {
        'front': dict(canvas=[W, H], scale=1.0, centre_x=CX0 + DX, rows='owner', x_map='identity'),
        'back': dict(canvas=[W, H], scale=1.0, rows='front rows', x_map='x_back = 2*centre_x - x_front (mirror about the centre line); his right is image-right',
                     width_tol_px=[1, 4]),
        'side_r': dict(canvas=[W, H], scale=1.0, rows='front rows', facing='his right side toward the viewer, so he faces image-right',
                       x_map='x_side = centre_x + depth_px (+ toward his front, image-right); depths from the proxy (provisional table below)'),
        'side_l': dict(canvas=[W, H], scale=1.0, rows='front rows', facing='his left side toward the viewer, so he faces image-left', x_map='x_side = centre_x - depth_px'),
        'tq_l': dict(scale=1.0, rows='front rows', yaw_deg=37, note='head pieces at 2x; turn about the head pivot'),
        'tq_r': dict(scale=1.0, rows='front rows', yaw_deg=-37),
        'seated': dict(scale=1.0, note='same px/mm; pose from the skeleton rest values; rows are not the front rows below the pelvis'),
        'lying': dict(scale=1.0, note='same px/mm; rotated frame about the pelvis pivot'),
    }
    depths = dict(status='provisional: 0 lean for every bone until the proxy body (W2/W7) or the side view I1 exists',
                  rest_lean_deg={b: 0.0 for b in ['head', 'neckLow', 'chest', 'lumbar', 'pelvis', 'upperArm', 'forearm', 'hand', 'thigh', 'shin', 'foot']},
                  item_depth_sign={'nose_hoop': 'front', 'brow_stud': 'front', 'ear_hoop_R': 'side', 'ear_hoop_L': 'side',
                                   'navel': 'front', 'swooshes': 'front-side (hip turn)', 'rose': 'front', 'heart': 'front', 'tally': 'front-outer'})
    px_per_mm = (sole - skull) / 1854.0
    table = dict(
        meta=dict(version=2, made='2026-12-10', base=os.path.relpath(FINAL, S), base_md5=md5(FINAL),
                  t5=os.path.relpath(T5, S), t5_md5=md5(T5), frame=[W, H], units='px, y down, front frame 1x',
                  sides="R = his right = image-left; L = his left = image-right",
                  conf_key=dict(M='measured here by code', M0='tall5/measure.json through the exact tall5 transform',
                                **{'M-geom': 'measured geometry (axes, kinks)', 'M-code': 'positions the T8 build code painted on'},
                                S='spec value (section named)', E='estimate; re-measure on B1 or the proxy')),
        scale=dict(head_px=head, heads=round(heads, 3), skull_to_sole_px=round(sole - skull, 1), body_px_per_mm=round(px_per_mm, 4),
                   face_px_per_mm=1.6, height_mm=1854, note='face px/mm from STUDY §3'),
        rows=rows, widths=dict(src='final_E2_MB, figure interior (Frame.inner, as tall5 measured widths), every row', **mF['widths'],
                               use=('WARP per-row width fit; CANON_PLAN §3.1 width checks: bare runs (b) and the clothed composite '
                                    '(the whole row); the back view\'s 1-4 px per-row gate'),
                               note='measure.json has no per-row widths; this table is the front\'s. Nude rows under clothes are '
                                    'checked inside the clothed outline minus fabric (§3.1), not against these clothed widths'),
        pivots=pivots, fingers=fingers, rest_angles=rest, items=items,
        spec_items=SPEC_ITEMS, design_anchors=design, views=views, depths=depths,
        face_landmarks_spec=dict(src='ARTICULATION_SPEC §2.2 (MB/E2 values); re-measured on the clean master by W3',
                                 lip_corners_MB=dict(R=[910.0, 438.0], L=[995.5, 423.3]), mouth_centre=[950, 433.9],
                                 fangs=dict(R=dict(bbox=[913, 437, 934, 458], tip=[924, 458]), L=dict(bbox=[969, 430, 990, 451], tip=[980, 451])),
                                 nose_tip=[930, 400], chin_tip=[950, 493], brow_L=dict(inner=[966, 308], arch=[997, 290], outer=[1042, 300])),
        outfit_spec_targets=dict(src='new_body/outfit/OUTFIT_SPEC.md §2 and §4 (canon outfit, front)',
                                 bandeau=dict(top_sides=765, top_centre=775, hem_centre=945, hem_sides=935),
                                 straps=dict(width=17, x_shoulder=[815, 1105], x_band=[835, 1085]),
                                 waistband=dict(hips=1190, centre=1230), belt=dict(hips=[1210, 1268], buckle_box_y=[1270, 1370], buckle_wh=[150, 100], stud_wh=[32, 17], stud_pitch=130),
                                 rips=dict(R_thigh_two_window=[1500, 1700], R_slash=[1760, 1800], L_almond_slit=[1480, 1560]),
                                 socks=[2340, 2851], boots=[2360, 2851], choker=[495, 525]),
    )
    table['meta']['must_remeasure_on_B1'] = must_remeasure(table)
    table['meta']['one_px_line'] = dict(
        rule='A1: rows reproduce the T5 / final within 1 px (CANON_PLAN §3.2 A)',
        how='final vs T5 runs the same detectors on the same silhouette, so those checks are near-trivial; the independent '
            'cross-checks are against tall5/measure.json and BUILD.md',
        known_exceptions=[
            dict(id='crown_skull_top', value=round(mF['skull_top']['y'], 2), vs=M0['skull_top']['y'], gap=round(M0['skull_top']['y'] - mF['skull_top']['y'], 2),
                 why='refit on the redrawn outline vs measure.json; key row stays the measure.json value (scale anchor), see rows.crown_skull_top'),
            dict(id='sole_R vs measure.json mapped', gap=round(abs(mF['soles_interior']['R'] - t0_to_t5(0, M0['soles']['left_boot'])[1]), 3), bar=1.5,
                 why='tall5 redrew the outline; the sole matches BUILD.md (2842) within 1 px'),
            dict(id='shoulder tops vs measure.json mapped', gap=[round(abs(mF['shoulder_tops'][q]['y'] - mF['shoulder_tops'][q]['mapped_from_t0'][1]), 2) for q in 'RL'],
                 why='info only: outline redraw on a steep slope; the key shoulder row is the one measured here')])
    table['meta']['register_rule'] = ('no view registers against a row or pivot in must_remeasure_on_B1 until B1 replaces it with '
                                      'a measured value; only M / M0 / M-geom / M-code values are key rows now')
    p = save_json(table, FOUND, 'anchors_v2.json')
    nfail = sum(1 for c in checks if c['ok'] is False)
    save_json(dict(n_checks=sum(1 for c in checks if c['ok'] is not None), n_fail=nfail, checks=checks), FOUND, 'checks', 'a1_checks.json')
    # overlay (half size, clothed art)
    ov = F.rgb.copy()
    for k, v in items.items():
        if 'bbox' in v:
            x0, y0, x1, y1 = v['bbox']
            cv2.rectangle(ov, (x0 - 2, y0 - 2), (x1 + 2, y1 + 2), (0, 255, 255), 1)
            cv2.circle(ov, (int(round(v['cx'])), int(round(v['cy']))), 2, (255, 0, 0), -1)
    for k, v in pivots.items():
        cv2.circle(ov, (int(round(v['x'])), int(round(v['y']))), 6, (0, 255, 0), 2)
    for k, v in rows.items():
        if 'y' in v and isinstance(v['y'], (int, float)):
            cv2.line(ov, (0, int(round(v['y']))), (120, int(round(v['y']))), (255, 128, 0), 2)
            cv2.putText(ov, k, (4, int(round(v['y'])) - 3), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 128, 0), 1)
    for s in 'RL':
        for (x, y) in fingers[s]['knuckles'] + fingers[s]['tips']:
            cv2.circle(ov, (x, y), 3, (255, 0, 255), -1)
    small = cv2.resize(ov, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    Image.fromarray(small).save(out_path(FOUND, 'checks', 'a1_overlay_half.jpg'), quality=85)
    print('anchors ->', p)
    print('checks: %d gated, %d fail' % (sum(1 for c in checks if c['ok'] is not None), nfail))
    for c in checks:
        if c['ok'] is False:
            print('FAIL', c)
    print('heads', round(heads, 3))


if __name__ == '__main__':
    main()
