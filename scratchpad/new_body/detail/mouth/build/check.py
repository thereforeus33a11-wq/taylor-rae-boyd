# checks for MA/MB against MOUTH_SPEC targets. usage: check.py OUTDIR
import sys, os, json, numpy as np
from PIL import Image
from scipy import ndimage as ndi
from skimage.color import rgb2lab, deltaE_ciede2000, deltaE_cie76
HERE = os.path.dirname(os.path.abspath(__file__)); MD = os.path.dirname(HERE); DET = os.path.dirname(MD)
sys.path.insert(0, os.path.join(MD, 'tools')); import geom
D = sys.argv[1]
base = np.array(Image.open(os.path.join(DET, 'v3', 'T7_E2.png')).convert('RGB')).astype(float)
BOX = np.array(Image.open(os.path.join(MD, 'measure', 'box.png'))) > 0
F1 = np.array(Image.open(os.path.join(MD, 'measure', 'fangs_T5.png'))) > 0
NOSE = np.zeros(BOX.shape, bool); NOSE[412:429, 930:943] = True
lab0 = rgb2lab(base[400:480, 890:1010] / 255.0)
def labc(img): return rgb2lab(img[400:480, 890:1010] / 255.0)
def P(y, x): return (y - 400, x - 890)
R = {}
def line_path(img, x0=905, x1=999, ylo=418, yhi=450):
    L = img.mean(2); path = {}
    for x in range(x0, x1):
        col = L[ylo:yhi, x]; sk = np.median(L[ylo - 6:ylo + 2, x]); dk = sk - col
        if dk.max() < 12: continue
        thr = max(12, 0.35 * dk.max()); idx = np.where(dk > thr)[0]; y0 = idx[0]; run = [y0]
        for k in range(y0 + 1, min(y0 + 4, len(col))):
            if dk[k] > thr: run.append(k)
            else: break
        w = np.array([max(dk[k], 0) for k in run]); ys = np.array(run) + ylo
        path[x] = (round(float((w * ys).sum() / w.sum()), 2), int(col[run].min()))
    return path
def fang(img, box):
    L = img.mean(2); x0, y0, x1, y1 = box; sub = L[y0:y1, x0:x1]; sk = np.percentile(sub, 90)
    dark = sub < sk - 45; cl = ndi.binary_closing(dark, iterations=1); filled = ndi.binary_fill_holes(cl)
    lab, n = ndi.label(filled); sizes = ndi.sum(filled, lab, range(1, n + 1)); keep = ndi.binary_fill_holes(lab == (np.argmax(sizes) + 1))
    ys, xs = np.where(keep); i = ys.argmax()
    m = np.zeros(L.shape, bool); m[y0:y1, x0:x1] = keep
    return m, (int(xs[i] + x0), int(ys[i] + y0))
def fang_stats(img, m, line_y):
    L = img.mean(2); rows = sorted(set(np.where(m)[0]))
    below = [r for r in rows if r > line_y + 3]
    fill = m & (L > 150); outl = m & (L < 120)
    for r in rows:
        if r <= line_y + 3: fill[r] = False; outl[r] = False
    widths = []
    for r in below[1:7]:
        cols = np.where(m[r])[0]; prof = L[r, cols.min() - 2:cols.max() + 3]
        mn = prof.min(); half = (mn + np.percentile(prof, 90)) / 2
        widths.append((prof < half).sum() / 2.0)
    return dict(px=int(m.sum()), outline_minL=round(float(L[outl].min()), 1) if outl.any() else None,
                outline_medL=round(float(np.median(L[outl])), 1) if outl.any() else None,
                fill_med=[round(float(v), 1) for v in np.median(img[fill], 0)] if fill.any() else None,
                wall_w=round(float(np.mean(widths)), 2))
for name in ('MA', 'MB'):
    img = np.array(Image.open(os.path.join(D, 'mouth_%s.png' % name)).convert('RGB')).astype(float)
    diff = np.abs(img - base).sum(2) > 0
    r = dict(changed=int(diff.sum()), outside_box=int((diff & ~BOX).sum()), nose_lock=int((diff & NOSE).sum()))
    ys, xs = np.where(diff); r['bbox'] = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]
    if name == 'MA': r['fang_T5_px_changed'] = int((diff & F1).sum())
    lab = labc(img); C = np.hypot(lab[..., 1], lab[..., 2])
    dsub = diff[400:480, 890:1010]
    r['maxC_changed'] = round(float(C[dsub].max()), 1)
    r['max_channel_changed'] = int(img[diff].max())
    r['maxL_changed'] = round(float(lab[..., 0][dsub].max()), 2)
    Lrgb = img.mean(2); r['new_dark_px_L<55'] = int(((Lrgb < 55) & (base.mean(2) >= 55) & diff).sum())
    dE = deltaE_ciede2000(lab0, lab); r['max_dE2000'] = round(float(dE.max()), 1)
    path = line_path(img); r['line_path'] = {x: path[x] for x in path if x % 3 == 0}
    if name == 'MA':
        p0 = line_path(base)
        dev = [abs(path[x][0] - p0[x][0]) for x in path if x in p0 and not (954 <= x <= 969)]
        r['line_path_maxdev_outside_touch'] = round(max(dev), 2)
        dv = []
        Lb = base.mean(2); Li = img.mean(2)
        for x in range(913, 991):
            yc = geom.yA(x); rr = np.arange(int(round(yc)) - 2, int(round(yc)) + 3)
            if Lb[rr, x].min() >= 140 or 954 <= x <= 969: continue
            def cen(L):
                sk = np.median(L[rr[0] - 6:rr[0] - 2, x]); w = np.clip(sk - L[rr, x], 0, None); w = np.where(w > 0.35 * w.max(), w, 0)
                return (w * rr).sum() / w.sum()
            dv.append(abs(cen(Li) - cen(Lb)))
        r['line_centroid_maxdev_real_line_cols'] = round(float(max(dv)), 3); r['line_cols_checked'] = len(dv)
        r['touch_minL_954_969'] = [path[x][1] for x in range(954, 970) if x in path]
        r['T5_minL_954_969'] = [p0[x][1] for x in range(954, 970) if x in p0]
        # lip core dE76 vs T5 at band middles (lit + shadow), mean
        up, dn = [], []
        for x in range(940, 963):
            yc = geom.yA(x); yu = int(round(yc - 0.6 - (geom.hu(x) - 0.6) / 2)); yd = int(round(yc + 0.8 + (0.78 * geom.hd(x) - 0.8) / 2))
            up.append(float(dE[P(yu, x)])); dn.append(float(dE[P(yd, x)]))
        up76 = []; dn76 = []
        for x in range(940, 963):
            yc = geom.yA(x); yu = int(round(yc - 0.6 - (geom.hu(x) - 0.6) / 2)); yd = int(round(yc + 0.8 + (0.78 * geom.hd(x) - 0.8) / 2))
            up76.append(float(deltaE_cie76(lab0[P(yu, x)], lab[P(yu, x)]))); dn76.append(float(deltaE_cie76(lab0[P(yd, x)], lab[P(yd, x)])))
        r['upper_lip_core_dE76_mean'] = round(np.mean(up76), 2); r['lower_lip_core_dE76_mean'] = round(np.mean(dn76), 2)
        r['upper_lip_core_dE2000_mean'] = round(np.mean(up), 2); r['lower_lip_core_dE2000_mean'] = round(np.mean(dn), 2)
        # highlight vs surrounding lower lip
        hl = lab[P(435, 954)[0]:P(437, 954)[0], P(0, 953)[1]:P(0, 962)[1], 0].mean()
        sur = np.concatenate([lab[P(438, 0)[0]:P(441, 0)[0], P(0, 948)[1]:P(0, 966)[1], 0].ravel()])
        r['highlight_L'] = round(float(hl), 2); r['lower_lip_around_L'] = round(float(sur.mean()), 2)
        r['lit_skin_L_ref'] = round(float(lab0[P(420, 975)[0]:P(425, 975)[0], P(0, 975)[1]:P(0, 985)[1], 0].mean()), 2)
    else:
        mL, tL = fang(img, (904, 428, 940, 462)); mR, tR = fang(img, (966, 420, 994, 455))
        bL, tbL = fang(base, (910, 436, 936, 462)); bR, tbR = fang(base, (968, 428, 994, 455))
        r['fang_left'] = dict(T5=fang_stats(base, bL, 441), MB=fang_stats(img, mL, 437), tip_T5=tbL, tip_MB=tL)
        r['fang_right'] = dict(T5=fang_stats(base, bR, 431.6), MB=fang_stats(img, mR, 429.5), tip_T5=tbR, tip_MB=tR)
        for k in ('fang_left', 'fang_right'):
            a = r[k]['T5']['fill_med']; b = r[k]['MB']['fill_med']
            r[k]['fill_dE76'] = round(float(deltaE_cie76(rgb2lab(np.array([[a]]) / 255.)[0, 0], rgb2lab(np.array([[b]]) / 255.)[0, 0])), 2)
            r[k]['px_change_pct'] = round(100.0 * (r[k]['MB']['px'] - r[k]['T5']['px']) / r[k]['T5']['px'], 1)
        # corners: leftmost / rightmost column where line darkness is present
        L = img.mean(2)
        def tipcol(xr, y0, y1):
            out = []
            for x in xr:
                col = L[y0:y1, x]; sk = np.percentile(L[y0 - 4:y1 + 4, x], 80)
                if sk - col.min() > 40: out.append((x, round(float(y0 + np.argmin(col)), 1), int(col.min())))
            return out
        r['right_corner_cols'] = tipcol(range(905, 916), 433, 444)
        r['left_corner_cols'] = tipcol(range(986, 999), 418, 434)
        r['level_at_910'] = round(geom.ylev(910.0), 2); r['level_at_995.5'] = round(geom.ylev(995.5), 2)
    R[name] = r
json.dump(R, open(os.path.join(D, 'checks.json'), 'w'), indent=1)
for k, v in R.items():
    print('==', k)
    for kk, vv in v.items():
        if kk != 'line_path': print(' ', kk, vv)
