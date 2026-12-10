"""Measure trial C (code only), adapted from trial_B_measure.py; same metrics so trials compare.
(was: Measure C upscale trial (trial_B) against the original crops.
All distances are reported in 1x (final-image) pixels unless named otherwise."""
import numpy as np, cv2, json, sys
from scipy import ndimage as ndi
from skimage.color import rgb2lab, deltaE_ciede2000
from skimage.feature import blob_log

C = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean'
D = C + '/trial_C'
_B = json.load(open(C + '/crops/crops.json'))['boxes_x0y0x1y1']
PLAN = {k: dict(box=v) for k, v in _B.items()}
for v in ['E1_MA', 'E1_MB', 'E2_MA']: PLAN['c1_face_' + v] = dict(box=_B['c1_face'])
KEYS = ['c1_face', 'c2_ears_choker', 'c3_hand_cuff', 'c4_belt_navel_hem', 'c5_boot_jeanshem', 'c1_face_E1_MA', 'c1_face_E1_MB', 'c1_face_E2_MA']
ITEMS = json.load(open(D + '/items.json'))

def rgb(p): return cv2.imread(p)[:, :, ::-1].astype(np.float64)
def lum(im): return im @ np.array([0.299, 0.587, 0.114])

# ---- edge sharpness (same method as clean/code/measure.py) ----
T = np.arange(-6, 6.01, 0.25)
def profiles(g, gthr=6, n=6000):
    gy, gx = np.gradient(g); G = np.hypot(gx, gy)
    pk = (G == ndi.maximum_filter(G, 3)) & (G > gthr)
    ys, xs = np.where(pk)
    if len(ys) == 0: return np.zeros((0, len(T)))
    if len(ys) > n:
        sel = np.random.default_rng(0).choice(len(ys), n, replace=False); ys, xs = ys[sel], xs[sel]
    nx = gx[ys, xs] / G[ys, xs]; ny = gy[ys, xs] / G[ys, xs]
    return np.stack([ndi.map_coordinates(g, [ys + ny * d, xs + nx * d], order=1, mode='nearest') for d in T], 1)
def step_sel(P, cthr=35):
    lo = P[:, :5].mean(1); hi = P[:, -5:].mean(1); Cc = hi - lo; rng = P.max(1) - P.min(1)
    ok = (Cc > cthr) & (Cc > 0.85 * rng)
    return P[ok], lo[ok], Cc[ok]
def step_widths(P, cthr=35):
    W = []
    for p, l, c in zip(*step_sel(P, cthr)):
        q = (p - l) / c; i10 = np.argmax(q >= 0.1); i90 = np.argmax(q >= 0.9)
        if q[i10] < 0.1 or q[i90] < 0.9 or i90 <= i10 or i10 == 0: continue
        t10 = T[i10 - 1] + (0.1 - q[i10 - 1]) / (q[i10] - q[i10 - 1] + 1e-9) * 0.25
        t90 = T[i90 - 1] + (0.9 - q[i90 - 1]) / (q[i90] - q[i90 - 1] + 1e-9) * 0.25
        W.append(t90 - t10)
    return np.array(W)
cal = []
for sg in np.arange(0.15, 4.01, 0.05):
    vals = []
    for off in [0, 0.25, 0.5, 0.75]:
        xx = np.arange(64)[None, :] - 32 - off + 0.5; st = np.clip(xx + 0.5, 0, 1) * 100 * np.ones((64, 1))
        b = ndi.gaussian_filter(st, [0, sg]); vals.append(np.median(step_widths(profiles(b, gthr=2))))
    cal.append((sg, np.mean(vals)))
cal = np.array(cal)
def to_sigma(w): return float(np.interp(w, cal[:, 1], cal[:, 0], left=0.0))
def edge_sigma(g, scale):
    w = step_widths(profiles(g))
    return (round(to_sigma(np.median(w)) / scale, 2) if len(w) >= 15 else None), int(len(w))
def overshoot(g):
    """ringing / halo: how far step profiles overshoot their plateaus, as a share of the step contrast"""
    P, lo, Cc = step_sel(profiles(g, gthr=4), cthr=25)
    if len(P) < 15: return None
    hi = lo + Cc
    o = np.maximum(P.max(1) - hi, 0) / Cc; u = np.maximum(lo - P.min(1), 0) / Cc
    r = np.maximum(o, u)
    return dict(median=round(float(np.median(r)), 3), p90=round(float(np.percentile(r, 90)), 3),
                share_over_10pct=round(float((r > 0.10).mean()), 3), n=int(len(r)))

# ---- frequency bands, fractions of the 2x grid's Nyquist ----
def bands(g):
    g = g - g.mean(); h, w = g.shape
    F = np.abs(np.fft.fft2(g * np.outer(np.hanning(h), np.hanning(w)))) ** 2
    R = np.sqrt(np.fft.fftfreq(h)[:, None] ** 2 + np.fft.fftfreq(w)[None, :] ** 2) / 0.5
    edges = [(0.01, 0.125), (0.125, 0.25), (0.25, 0.5), (0.5, 1.5)]
    E = [float(F[(R > a) & (R <= b)].sum()) for a, b in edges]
    return E
# ---- edge position agreement ----
def canny(g, lo=25, hi=60):
    return cv2.Canny(np.clip(g, 0, 255).astype(np.uint8), lo, hi) > 0
def chamfer(a, b, scale):
    """mean distance from edges of a to nearest edge of b (in 1x px), share within 1x px"""
    if a.sum() == 0 or b.sum() == 0: return None, None
    dt = ndi.distance_transform_edt(~b) / scale
    d = dt[a]; return round(float(d.mean()), 3), round(float((d <= 1.0).mean()), 3)

def main():
    out = {}
    for k in KEYS:
        o = rgb(f'{C}/crops/{k}.png'); v2 = rgb(f'{D}/{k}_2x.png'); v1 = rgb(f'{D}/{k}_1x.png')
        h, w = o.shape[:2]
        b2 = cv2.resize(o.astype(np.uint8), (w * 2, h * 2), interpolation=cv2.INTER_CUBIC).astype(np.float64)
        go, gv1, gv2, gb2 = lum(o), lum(v1), lum(v2), lum(b2)
        r = {}
        # sharpness
        r['edge_sigma_1x_units'] = dict(original=edge_sigma(go, 1)[0], bicubic2x=edge_sigma(gb2, 2)[0], C2x=edge_sigma(gv2, 2)[0], C1x=edge_sigma(gv1, 1)[0])
        r['overshoot'] = dict(bicubic2x=overshoot(gb2), C2x=overshoot(gv2))
        # detail bands
        Eb, Ev = bands(gb2), bands(gv2)
        names = ['0-1/8', '1/8-1/4', '1/4-1/2', '1/2-1 (beyond 1x)']
        r['bands_2x_grid'] = {n: dict(bicubic_share=round(eb / sum(Eb), 4), C_share=round(ev / sum(Ev), 4),
                                      energy_ratio_C_over_bicubic=round(ev / max(eb, 1e-9), 2))
                              for n, eb, ev in zip(names, Eb, Ev)}
        Eo = bands(go)  # original at its own 1x grid, same fractions of its own Nyquist
        r['bands_original_1x'] = {n: round(e / sum(Eo), 4) for n, e in zip(['0-1/8', '1/8-1/4', '1/4-1/2', '1/2-1'], Eo)}
        # global alignment
        sh, resp = cv2.phaseCorrelate(go.astype(np.float32), gv1.astype(np.float32))
        r['global_shift_1x_px'] = [round(sh[0], 3), round(sh[1], 3)]
        # same, with the sticker outline and background masked out (figure content only)
        Lo_ = rgb2lab(o / 255)
        bgm = (go < 45) | ((np.abs(o - 170).max(-1) < 14))
        near = ndi.binary_dilation(bgm, iterations=3)
        fo, fv = np.where(near, go[~near].mean(), go), np.where(near, go[~near].mean(), gv1)
        sh2, _ = cv2.phaseCorrelate(fo.astype(np.float32), fv.astype(np.float32))
        r['figure_shift_1x_px'] = [round(sh2[0], 3), round(sh2[1], 3)]
        mf = ~near
        r['figure_roundtrip_psnr_db'] = round(float(10 * np.log10(255 ** 2 / ((o[mf] - v1[mf]) ** 2).mean())), 2)
        # round trip
        mse = ((o - v1) ** 2).mean(); r['roundtrip_psnr_db'] = round(float(10 * np.log10(255 ** 2 / mse)), 2)
        # edge positions at 1x and at 2x
        eo, ev = canny(go), canny(gv1)
        r['edges_1x'] = dict(orig_to_C=chamfer(eo, ev, 1), C_to_orig=chamfer(ev, eo, 1),
                             n_orig=int(eo.sum()), n_C=int(ev.sum()))
        eb2, ev2 = canny(gb2), canny(gv2)
        r['edges_2x'] = dict(bicubic_to_C=chamfer(eb2, ev2, 2), C_to_bicubic=chamfer(ev2, eb2, 2),
                             n_bicubic=int(eb2.sum()), n_C=int(ev2.sum()))
        # silhouette = grey sticker outline band (low chroma, mid-light)
        Lo, Lv = rgb2lab(o / 255), rgb2lab(v1 / 255)
        def band(L):
            ch = np.hypot(L[..., 1], L[..., 2])
            m = (L[..., 0] > 48) & (L[..., 0] < 82) & (ch < 6)
            return ndi.binary_opening(m, iterations=1)
        so, sv = band(Lo), band(Lv)
        if so.sum() > 200:
            inter = (so & sv).sum(); uni = (so | sv).sum()
            r['sticker_outline'] = dict(iou=round(float(inter / uni), 3), px_orig=int(so.sum()), px_C=int(sv.sum()),
                                        centre_shift=chamfer(so ^ ndi.binary_erosion(so), sv ^ ndi.binary_erosion(sv), 1))
        # regions: k-means on original Lab
        X = Lo.reshape(-1, 3).astype(np.float32)
        crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 50, 0.2)
        _, lab, cen = cv2.kmeans(X, 6, None, crit, 4, cv2.KMEANS_PP_CENTERS)
        lab = lab.reshape(h, w)
        reg = []
        for i in np.argsort(-np.bincount(lab.ravel(), minlength=6)):
            m = ndi.binary_erosion(lab == i, iterations=1)
            if m.sum() < 80: continue
            mo, mv = Lo[m].mean(0), Lv[m].mean(0)
            de_mean = float(deltaE_ciede2000(mo[None], mv[None])[0])
            dpx = deltaE_ciede2000(Lo[m], Lv[m])
            reg.append(dict(region_Lab=[round(float(x), 1) for x in mo], share=round(float(m.mean()), 3),
                            dE00_of_means=round(de_mean, 2), dE00_px_median=round(float(np.median(dpx)), 2),
                            dE00_px_p95=round(float(np.percentile(dpx, 95)), 2), dL=round(float(mv[0] - mo[0]), 2)))
        r['regions'] = reg
        dall = deltaE_ciede2000(Lo, Lv)
        r['dE00_all_px'] = dict(median=round(float(np.median(dall)), 2), p95=round(float(np.percentile(dall, 95)), 2),
                                share_over_5=round(float((dall > 5).mean()), 4))
        # new structure at 2x: local high-pass energy where the bicubic upscale of the original has little
        def hp(g): return g - ndi.gaussian_filter(g, 2.0)
        ev_ = np.sqrt(ndi.gaussian_filter(hp(gv2) ** 2, 3)); eb_ = np.sqrt(ndi.gaussian_filter(hp(gb2) ** 2, 3))
        new = (ev_ > 6) & (ev_ > 3.5 * eb_ + 1.5)
        new = ndi.binary_opening(new, iterations=1)
        lb, n = ndi.label(new); objs = []
        for i, sl in enumerate(ndi.find_objects(lb)):
            area = int((lb[sl] == i + 1).sum())
            if area < 40: continue
            y0, x0 = sl[0].start / 2, sl[1].start / 2; y1, x1 = sl[0].stop / 2, sl[1].stop / 2
            bx = PLAN[k]['box']
            objs.append(dict(box_final_1x=[round(bx[0] + x0), round(bx[1] + y0), round(bx[0] + x1), round(bx[1] + y1)],
                             area_2x=area, peak_rms=round(float(ev_[sl][lb[sl] == i + 1].max()), 1)))
        objs.sort(key=lambda d: -d['area_2x'])
        r['new_structure'] = dict(share_of_2x_px=round(float(new.mean()), 4), n_blobs=len(objs), blobs=objs[:15])
        mask = np.dstack([new] * 3)
        ov = (0.55 * v2 + 0.45 * np.where(mask, [255, 0, 255], v2)).astype(np.uint8)
        cv2.imwrite(f'{D}/look/{k}_newstructure_2x.png', ov[:, :, ::-1])
        # freckles (red dots) on face crops
        if k in ('c1_face', 'c2_ears_choker'):
            def dots(L, scale):
                a = L[..., 1]; skin = (L[..., 0] > 55)
                hpa = np.clip(a - ndi.median_filter(a, size=int(9 * scale)), 0, None) * skin
                bl = blob_log(hpa / 20, min_sigma=0.6 * scale, max_sigma=2.5 * scale, num_sigma=8, threshold=0.06)
                return bl[:, :2] / scale
            fo = dots(Lo, 1); fv = dots(rgb2lab(v2 / 255), 2)
            if len(fo) and len(fv):
                d = np.sqrt(((fo[:, None] - fv[None]) ** 2).sum(-1))
                matched = int((d.min(1) <= 1.5).sum()); extra = int((d.min(0) > 1.5).sum())
            else: matched, extra = 0, len(fv)
            r['freckle_dots'] = dict(orig=len(fo), C=len(fv), orig_matched_within_1p5px=matched, C_unmatched=extra)
        # metal items: local shift of each rebuilt item against the original (phase correlation, 1x px)
        its = []
        bx = PLAN[k]['box']
        for it in ITEMS.get(k, {}).get('items', []):
            if it['kind'] == 'frame': cx, cy = (it['outer'][0] + it['outer'][2]) / 2, (it['outer'][1] + it['outer'][3]) / 2
            elif it['kind'] == 'bar': cx, cy = (it['rect'][0] + it['rect'][2]) / 2, (it['rect'][1] + it['rect'][3]) / 2
            elif 'c' in it: cx, cy = it['c']
            else: cx, cy = np.mean(it.get('pts', [it.get('tip')]), 0)
            hw = 16 if it['kind'] not in ('ring', 'frame') else 34
            xa, ya = int(round(cx - bx[0] - hw)), int(round(cy - bx[1] - hw))
            xa, ya = max(xa, 0), max(ya, 0); xb, yb = min(xa + 2 * hw, w), min(ya + 2 * hw, h)
            a_, b_ = go[ya:yb, xa:xb], gv1[ya:yb, xa:xb]
            if a_.shape[0] < 8 or a_.shape[1] < 8: continue
            win = np.outer(np.hanning(a_.shape[0]), np.hanning(a_.shape[1])).astype(np.float32)
            sh_, _ = cv2.phaseCorrelate(a_.astype(np.float32), b_.astype(np.float32), win)
            dpx = deltaE_ciede2000(Lo[ya:yb, xa:xb], Lv[ya:yb, xa:xb])
            its.append(dict(name=it['name'], shift_1x=[round(sh_[0], 2), round(sh_[1], 2)],
                            patch_psnr_db=round(float(10 * np.log10(255 ** 2 / max(((o[ya:yb, xa:xb] - v1[ya:yb, xa:xb]) ** 2).mean(), 1e-6))), 1),
                            mean_L_orig=round(float(Lo[ya:yb, xa:xb][..., 0].mean()), 1), mean_L_C=round(float(Lv[ya:yb, xa:xb][..., 0].mean()), 1),
                            dE00_patch_median=round(float(np.median(dpx)), 2)))
        r['metal_items'] = its
        out[k] = r
        print(k, json.dumps({kk: r[kk] for kk in ('edge_sigma_1x_units', 'roundtrip_psnr_db', 'global_shift_1x_px', 'edges_1x', 'dE00_all_px')}))
    json.dump(out, open(D + '/metrics.json', 'w'), indent=1)

if __name__ == '__main__': main()
