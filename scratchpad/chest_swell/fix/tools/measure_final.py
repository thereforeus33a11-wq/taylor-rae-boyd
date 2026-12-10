"""Measure the finished set (chest_swell/final/) against the flat canon, the chosen s2 level and the
old bust. Writes chest_swell/final/measure.json. Methods are the ones the flat-chest review and the
level builder used (review_r2 prof/width2/classify, chest_swell/tools/measure_levels.py)."""
import sys, os, json, hashlib, numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi
sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/chest_swell/tools')
import side_build as SB, front_fix as FF, measure_levels as ML, meas_front as MF
from solve_hisleft import TAB_Y, TAB_T, nan_smooth
S = SB.S; FIN = S + '/chest_swell/final/'; CAN = SB.CAN; OLD = SB.OLD; LV = S + '/chest_swell/levels/'
def load(p): return np.asarray(Image.open(p).convert('RGB'))
def sha(a): return hashlib.sha1(np.ascontiguousarray(a).tobytes()).hexdigest()[:12]
def md5f(p): return hashlib.md5(open(p, 'rb').read()).hexdigest()
def lum(a): return a.astype(float) @ [0.299, 0.587, 0.114]
REVIEW_BOX = {'front': (656, 598, 1014, 834), 'hisleft': (590, 594, 833, 842)}

def diffinfo(a, b, rbox=None):
    d = np.abs(a.astype(int) - b.astype(int)).max(-1)
    out = {}
    for name, m in (('any', d > 0), ('gt8', d > 8)):
        ys, xs = np.nonzero(m)
        out[name] = dict(n=int(m.sum()), box=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())] if len(xs) else None)
    if rbox:
        x0, y0, x1, y1 = rbox; m = d > 0; inside = np.zeros_like(m); inside[y0:y1 + 1, x0:x1 + 1] = True
        out['changed_outside_review_box'] = int((m & ~inside).sum())
    return out

def red_changed(a, b):
    """review_r2/classify.py red-hair class, in either image, among pixels changed at all."""
    def red(X):
        X = X.astype(int); r, g, bb = X[..., 0], X[..., 1], X[..., 2]; l = (r * 299 + g * 587 + bb * 114) / 1000
        return (r > 100) & (r - g > 60) & (r - bb > 50) & (l < 140)
    d = np.any(a != b, -1)
    return int((d & (red(a) | red(b))).sum())

CROPS = dict(ML.CROPS)
CROPS['hisright'] = {'head, face, piercings, choker (0,0,1664,569)': (0, 0, 1664, 569),
                     'sleeve, arm, butt (0,0,843,2496)': (0, 0, 843, 2496),
                     'below the hem (0,816,1664,2496)': (0, 816, 1664, 2496),
                     'background far in front (1071,0,1664,2496)': (1071, 0, 1664, 2496)}
def crops(view, a, b):
    return {k: bool(sha(a[y0:y1, x0:x1]) == sha(b[y0:y1, x0:x1])) for k, (x0, y0, x1, y1) in CROPS[view].items()}

def side_bg(view, a, can):
    """background in front of the new edge, distance-matched against the canon (same as measure_levels)."""
    def dist_bg(img):
        li = lum(img); bgi = (li > 140) & (np.abs(img[..., 0].astype(int) - img[..., 2]) < 14)
        dt = cv2.distanceTransform(bgi.astype(np.uint8), cv2.DIST_L2, 5)
        z = np.zeros_like(bgi)
        if view == 'hisleft': z[600:836, 560:780] = True
        else: z[575:813, 880:1110] = True
        hpi = li - cv2.GaussianBlur(li, (0, 0), 1.5)
        return li, dt, z & bgi, hpi
    la, dta, za, hpa = dist_bg(a); lc, dtc, zc, hpc = dist_bg(can)
    out = {}
    for lo, hi in ((1, 5), (5, 14), (14, 30)):
        ma = za & (dta >= lo) & (dta < hi); mc = zc & (dtc >= lo) & (dtc < hi)
        out['%d-%dpx' % (lo, hi)] = dict(new_mean=round(float(la[ma].mean()), 1), canon_mean=round(float(lc[mc].mean()), 1),
                                         new_grain=round(float(hpa[ma].std()), 2), canon_grain=round(float(hpc[mc].std()), 2))
    # pixels that are background in the result and changed vs the canon, more than 4 px from any figure pixel
    li = lum(a); bg = (li > 140) & (np.abs(a[..., 0].astype(int) - a[..., 2]) < 14)
    bg4 = cv2.erode(bg.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)
    d = np.abs(a.astype(int) - can.astype(int)).max(-1)
    out['changed_bg_px_more_than_4px_from_edge'] = int(((d > 0) & bg4).sum())
    out['max_change_there'] = int(d[(d > 0) & bg4].max()) if ((d > 0) & bg4).any() else 0
    return out

def side_view(view):
    a = load(FIN + 'clothed_%s.png' % view); can = load(CAN + 'clothed_%s.png' % view); old = load(OLD + 'clothed_%s.png' % view)
    r = dict(size=list(Image.open(FIN + 'clothed_%s.png' % view).size), mode=Image.open(FIN + 'clothed_%s.png' % view).mode)
    for tag, im in (('final', a), ('flat', can), ('old', old)):
        r['profile_' + tag] = SB.stats(im.astype(float), view)
    ys, cx, horiz, perp, ang = SB.profile(a.astype(float), view)
    r['deviation_every_row'] = {int(y): (None if np.isnan(p) else round(float(p), 2)) for y, p in zip(ys, perp)}
    r['diff_vs_flat'] = diffinfo(a, can, REVIEW_BOX.get(view))
    r['red_hair_px_changed'] = red_changed(a, can)
    r['crops_identical_to_flat'] = crops(view, a, can)
    r['background'] = side_bg(view, a, can)
    if view == 'hisleft':
        s2 = load(LV + 's2/hisleft.png'); r['profile_s2'] = SB.stats(s2.astype(float), view)
        r['diff_vs_s2'] = diffinfo(a, s2)
        d = np.any(a != s2, -1); r['rows_identical_to_s2_up_to_y'] = int(np.nonzero(d.any(1))[0].min() - 1)
        r['target_table'] = {y: dict(target=t, final=round(float(perp[ys == y][0]), 2), s2=round(float(SB.profile(s2.astype(float), view)[3][ys == y][0]), 2))
                             for y, t in zip(TAB_Y, TAB_T)}
    return r, (ys, perp)

def match_sides(pl, pr):
    ysl, PL_ = pl; ysr, PR_ = pr
    n = min(len(PL_), len(PR_))
    diff = PR_[:n] - PL_[:n]
    sm = nan_smooth(PR_[:n], 1.5) - nan_smooth(PL_[:n], 1.5)
    return dict(max_abs_diff_raw=round(float(np.nanmax(np.abs(diff))), 2), max_abs_diff_smoothed=round(float(np.nanmax(np.abs(sm))), 2),
                mean_abs_diff=round(float(np.nanmean(np.abs(diff))), 2),
                every15={int(t): [round(float(PL_[t]), 1), round(float(PR_[t]), 1)] for t in range(0, n, 15)})

def front_view():
    a = load(FIN + 'clothed_front.png'); can = load(CAN + 'clothed_front.png'); s2 = load(LV + 's2/front.png')
    r = dict(size=list(Image.open(FIN + 'clothed_front.png').size), mode=Image.open(FIN + 'clothed_front.png').mode)
    r['diff_vs_flat'] = diffinfo(a, can, REVIEW_BOX['front'])
    r['diff_vs_s2'] = diffinfo(a, s2)
    r['red_hair_px_changed'] = red_changed(a, can)
    r['crops_identical_to_flat'] = crops('front', a, can)
    poly = FF.SF.load()['poly']
    r['changed_px_outside_tee_panel_polygon'] = int((np.any(a != can, -1) & ~poly).sum())
    for tag, im in (('final', a), ('flat', can), ('s2', s2)):
        m = ML.front_measure(im, can)
        r['front_' + tag] = dict(widths=m['widths'], width790=m['width790'], s_tick_components=m['s_tick_components'],
                                 letters=m['letters'], print_sharpness=[round(v, 1) for v in m['print_sharpness'][:2]] + [m['print_sharpness'][2]],
                                 lowf_sigma10=m['lowf'], left_edge_max_d2=m['left_edge_max_d2'], right_edge_max_d2=m['right_edge_max_d2'],
                                 left_edge_out_px_max=m['left_edge_out_px_max'], right_edge_out_px_max=m['right_edge_out_px_max'])
    # under-pec shade shape (sigma 6 low-frequency change vs flat): darkest row and value per column
    xs = [700, 710, 720, 735, 750, 765, 780, 795, 810, 825, 842, 855, 870, 885, 900, 915, 930, 945, 960, 970, 980]
    for tag, im in (('final', a), ('s2', s2)):
        rep, dl = FF.shade_report(im, 6.0, xs)
        lob = float(np.mean([rep[765][1], rep[780][1], rep[900][1], rep[915][1]]))
        r['shade_' + tag] = dict(per_column={x: list(v) for x, v in rep.items()}, lobes_mean=round(lob, 2),
                                 centre=rep[842][1], centre_over_lobes=round(rep[842][1] / lob, 2),
                                 lift_points={'(770,725)': round(float(dl[725, 770]), 2), '(842,725)': round(float(dl[725, 842]), 2), '(915,725)': round(float(dl[725, 915]), 2)})
    r['shade_final']['strength_vs_s2'] = round(r['shade_final']['lobes_mean'] / r['shade_s2']['lobes_mean'], 2)
    # print geometry vs s2: the warp is the same, so letter pixels should match s2 except where the shade touches fabric
    return r

def back_view():
    a = load(FIN + 'clothed_back.png'); can = load(CAN + 'clothed_back.png'); old = load(OLD + 'clothed_back.png')
    def widths(im):
        m = MF.nontee(im); out = {}
        for y in (760, 790, 830):
            row = np.nonzero(~m[y, 500:1200])[0]
            out[y] = int(row.max() - row.min()) if len(row) else None
        return out
    return dict(md5_final=md5f(FIN + 'clothed_back.png'), md5_canon=md5f(CAN + 'clothed_back.png'), md5_old_bust=md5f(OLD + 'clothed_back.png'),
                identical_to_canon=bool(np.array_equal(a, can)), old_bust_back_identical_to_canon=bool(np.array_equal(old, can)))

if __name__ == '__main__':
    res = {}
    res['front'] = front_view()
    res['hisleft'], pl = side_view('hisleft')
    res['hisright'], pr = side_view('hisright')
    res['sides_match'] = match_sides(pl, pr)
    res['back'] = back_view()
    res['canon_md5'] = {v: md5f(CAN + 'clothed_%s.png' % v) for v in ('front', 'hisleft', 'hisright', 'back')}
    res['final_md5'] = {v: md5f(FIN + 'clothed_%s.png' % v) for v in ('front', 'hisleft', 'hisright', 'back')}
    json.dump(res, open(FIN + 'measure.json', 'w'), indent=1, default=str)
    def short(x): return json.dumps(x, default=str)
    for k in ('front', 'hisleft', 'hisright'):
        r = res[k]
        print('==', k, r['size'], r['mode'])
        print(' diff vs flat', short(r['diff_vs_flat']), 'red', r['red_hair_px_changed'])
        print(' crops', short(r['crops_identical_to_flat']))
        if k != 'front':
            print(' final', short(r['profile_final'])); print(' flat ', short(r['profile_flat']))
            print(' bg', short(r['background']))
    print(' hisleft target', short(res['hisleft']['target_table']), 'rows identical to s2 up to y', res['hisleft']['rows_identical_to_s2_up_to_y'])
    print(' hisleft diff vs s2', short(res['hisleft']['diff_vs_s2']))
    print('sides match', short(res['sides_match']))
    f = res['front']
    print('front panel-outside changes', f['changed_px_outside_tee_panel_polygon'], 'diff vs s2', short(f['diff_vs_s2']))
    for t in ('final', 'flat', 's2'):
        print(' front', t, short({k: f['front_' + t][k] for k in ('width790', 's_tick_components', 'letters', 'print_sharpness', 'lowf_sigma10')}))
    print(' shade final', short({k: v for k, v in f['shade_final'].items() if k != 'per_column'}))
    print(' shade s2   ', short({k: v for k, v in f['shade_s2'].items() if k != 'per_column'}))
    print(' per column final', short(f['shade_final']['per_column']))
    print('back', short(res['back']))
