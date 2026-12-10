"""Pass-bar proof for Fix A (SPEC.md A7): his-left bulge.

Usage:
  python3 proof_bulge.py --before L.png --after OUT.png --hisright R.png --front F.png --back BK.png \
      --mask MASK.png --weight W.png --json PROOF.json --diff-out DIFF.png [--expect-before-md5 MD5]
Reads only; writes the JSON and the diff image. Frame: his-left as stored; his-right mirrored (x' = 1663 - x)
and shifted by -5 (S = his-right mirrored, x + 5) for the comparisons, as in the spec.
"""
import argparse
import hashlib
import json
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from scipy.signal import find_peaks

sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/'
                   'bulge_match/measure/tools')
from common import front_edge, luma, smooth1d  # noqa: E402

DX = 5
PY0, PY1 = 1060, 1460


def md5(p):
    return hashlib.md5(open(p, 'rb').read()).hexdigest()


def r(v, n=1):
    return None if v is None else round(float(v), n)


def back_limit(y):
    if y <= 1214:
        return 712.0
    if y <= 1244:
        return 712.0 + (701.0 - 712.0) * (y - 1214) / 30.0
    return 701.0


def skin_mask(a):
    L = luma(a)
    return ((a[..., 0] - a[..., 2]) > 22) & (L > 95) & (a[..., 0] > 140)


def rip_exclusion(a):
    """measure2.py rip exclusion: rip skin and frayed grey rims, +5 px."""
    sk = skin_mask(a)
    L = luma(a)
    ch = a.max(2) - a.min(2)
    grey = (L > 55) & (ch < 30)
    near = ndi.binary_dilation(sk, iterations=16)
    return ndi.binary_dilation(sk | (grey & near), iterations=5)


def arr(d, y0, y1):
    return np.array([d[y] if d.get(y) is not None else np.nan for y in range(y0, y1 + 1)])


def profile_stats(f, label):
    """measure.py bulge_stats subset: fly line, protrusion, peak, rows ahead, circle fit, top and junction."""
    ys = np.arange(PY0, PY1 + 1)
    x = arr(f, PY0, PY1)
    xs = smooth1d(x, 2.0)
    fly = float(np.median(xs[(ys >= 1150) & (ys <= 1190)]))
    seg = (ys >= 1150) & (ys <= 1340)
    jm = int(np.argmin(np.where(seg, xs, 1e9)))
    pk = int(ys[jm])
    ahead = contiguous_run(ys, seg & (xs < fly), pk)
    above = (ys >= 1150) & (ys < pk)
    top = int(ys[above][int(np.argmax(xs[above]))]) if above.any() else None
    d1 = np.gradient(xs)
    d2 = np.gradient(d1)
    k = d2 / (1 + d1 ** 2) ** 1.5
    below = (ys > pk) & (ys <= 1340)
    bot = int(ys[below][int(np.argmin(k[below]))])
    cr = (ys >= pk - 20) & (ys <= pk + 20)
    X, Yv = x[cr], ys[cr].astype(float)
    Am = np.c_[2 * X, 2 * Yv, np.ones_like(X)]
    c, *_ = np.linalg.lstsq(Am, X ** 2 + Yv ** 2, rcond=None)
    rad = float(np.sqrt(c[2] + c[0] ** 2 + c[1] ** 2))
    return {'label': label, 'fly_line_x': r(fly), 'most_forward_x': r(xs[jm]), 'peak_row': pk,
            'protrusion_px': r(fly - xs[jm]), 'rows_ahead_first_last': [int(ahead.min()), int(ahead.max())] if len(ahead) else None,
            'rows_ahead_span': int(ahead.max() - ahead.min()) if len(ahead) else 0, 'rows_ahead_count': int(len(ahead)),
            'circle_fit_radius_px': r(rad), 'swell_top_row': top, 'thigh_junction_row': bot}


def contiguous_run(ys, sel, pk):
    """Rows of the contiguous run of sel that contains row pk."""
    i = int(np.where(ys == pk)[0][0])
    if not sel[i]:
        return ys[:0]
    a = i
    while a - 1 >= 0 and sel[a - 1]:
        a -= 1
    b = i
    while b + 1 < len(sel) and sel[b + 1]:
        b += 1
    return ys[a:b + 1]


def patch(a, L, f, ex, y0, y1, d0, d1fun):
    vals = []
    for y in range(y0, y1 + 1):
        xf = int(np.ceil(f[y]))
        d1 = d1fun(y) if callable(d1fun) else d1fun
        x0, x1 = xf + d0, xf + int(d1)
        if x1 <= x0:
            continue
        sel = ~ex[y, x0:x1]
        vals.append(L[y, x0:x1][sel])
    v = np.concatenate(vals)
    return {'rows': [y0, y1], 'n_px': int(v.size), 'luma_mean': r(v.mean()), 'luma_p10': r(np.percentile(v, 10)),
            'luma_p90': r(np.percentile(v, 90))}


def tracks(L, fprof, ex, y0, y1, d0, d1, dark=True, prom=7.0):
    """measure2.py crease tracks (row valleys/peaks linked row to row; >= 12 rows kept)."""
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
        out.append({'rows': [int(P[0, 0]), int(P[-1, 0])], 'x': [int(P[:, 1].min()), int(P[:, 1].max())],
                    'depth_from_front': [r(P[:, 2].min()), r(P[:, 2].max())], 'mean_prominence': r(P[:, 3].mean()),
                    'n_rows': int(len(P))})
    return sorted(out, key=lambda d: (d['rows'][0], d['x'][0]))


def outline_rows(L, f, y0, y1):
    out = {}
    for y in range(y0, y1 + 1):
        fi = int(np.floor(f[y]))
        mn = float(np.min(L[y, fi - 1:fi + 4]))
        row = L[y, fi - 3:fi + 40]
        idx = np.where(row < 40)[0]
        if len(idx) == 0:
            out[y] = (mn, 0, False)
            continue
        s = idx[0]
        e = s
        while e + 1 < len(row) and row[e + 1] < 40:
            e += 1
        w = e - s + 1
        bounded = w <= 6   # a pixel of 40 or more lies within 6 px behind the first dark pixel: a drawn line
        out[y] = (mn, int(w), not bounded)  # not bounded: the denim right behind the line is itself under 40
    return out


def light_lines(L, y, x0, x1):
    seg = L[y, x0:x1]
    pk_, _ = find_peaks(seg, prominence=6)
    return [x0 + int(p) for p in pk_]


def main():
    ap = argparse.ArgumentParser()
    for k in ('before', 'after', 'hisright', 'front', 'back', 'mask', 'weight', 'json', 'diff_out'):
        ap.add_argument('--' + k.replace('_', '-'), required=True)
    ap.add_argument('--expect-before-md5', default='1cf8ff4978b14c4bdbd15a4df6871ca1')
    ap.add_argument('--expect-hisright-md5', default='a7de8129d7517121ae98c504ebe5606c')
    ap.add_argument('--expect-front-md5', default='f1824978ec4b3082edc38d9d9d88a561')
    ap.add_argument('--expect-back-md5', default='98c11659462eda3d3cf262c72bd8c7be')
    a = ap.parse_args()

    P = {}
    bars = {}
    A8 = np.asarray(Image.open(a.before).convert('RGB'))
    O8 = np.asarray(Image.open(a.after).convert('RGB'))
    B8 = np.asarray(Image.open(a.hisright).convert('RGB'))
    M = np.asarray(Image.open(a.mask)) > 127
    Wt = np.asarray(Image.open(a.weight)).astype(float) / 255.0
    A, O = A8.astype(float), O8.astype(float)
    Bm = B8[:, ::-1].astype(float)
    S = Bm.copy()
    S[:, :-DX] = Bm[:, DX:]
    LA, LO, LB, LS = luma(A), luma(O), luma(Bm), luma(S)
    H, W = LA.shape

    # ------------------------------------------------ md5s, diff
    P['md5'] = {'before': md5(a.before), 'after': md5(a.after), 'hisright': md5(a.hisright),
                'front': md5(a.front), 'back': md5(a.back)}
    P['md5']['before_unchanged'] = P['md5']['before'] == a.expect_before_md5
    P['md5']['hisright_unchanged'] = P['md5']['hisright'] == a.expect_hisright_md5
    P['md5']['front_unchanged'] = P['md5']['front'] == a.expect_front_md5
    P['md5']['back_unchanged'] = P['md5']['back'] == a.expect_back_md5
    ch = np.any(A8 != O8, 2)
    ys_, xs_ = np.where(ch)
    my, mx = np.where(M)
    outside = int((ch & ~M).sum())
    P['diff'] = {'changed_px': int(ch.sum()),
                 'changed_box_x0y0x1y1': [int(xs_.min()), int(ys_.min()), int(xs_.max()), int(ys_.max())] if ch.any() else None,
                 'mask_px': int(M.sum()), 'mask_box_x0y0x1y1': [int(mx.min()), int(my.min()), int(mx.max()), int(my.max())],
                 'changed_outside_mask': outside,
                 'max_abs_channel_change': int(np.abs(A8.astype(int) - O8.astype(int)).max())}
    bars['6_diff_only_inside_mask'] = {'value': outside, 'bar': '0 outside the mask, input md5 unchanged',
                                      'pass': outside == 0 and P['md5']['before_unchanged']}
    d = np.abs(O - A).max(2)
    dimg = np.zeros((H, W, 3), np.uint8)
    dimg[..., 0] = np.clip(d * 4, 0, 255).astype(np.uint8)
    dimg[..., 1] = (M & ~ch) * 60
    dimg[..., 2] = (ch & ~M) * 255
    Image.fromarray(dimg).save(a.diff_out)

    # ------------------------------------------------ profiles
    fa = front_edge(A, 1000, 1500)
    fo = front_edge(O, 1000, 1500)
    fb = front_edge(Bm, 1000, 1500)
    fs = {y: fb[y] - DX for y in fb}
    rows5 = []
    for y in range(1170, 1311, 5):
        rows5.append({'y': y, 'new': r(fo[y]), 'S_target(hisright_m-5)': r(fs[y]), 'hisright_m': r(fb[y]),
                      'before': r(fa[y])})
    P['profile_rows_every5'] = rows5
    gap = [abs(fo[y] - fs[y]) for y in range(1193, 1291)]
    bars['1a_profile_vs_S_rows_1193_1290'] = {'value_max_abs_px': r(max(gap), 2), 'mean_abs_px': r(np.mean(gap), 2),
                                             'bar': '<= 3 px every row', 'pass': max(gap) <= 3.0}
    between_ok, steps = True, []
    for y in range(1291, 1303):
        lo, hi = min(fa[y], fs[y]) - 0.5, max(fa[y], fs[y]) + 0.5
        if not (lo <= fo[y] <= hi):
            between_ok = False
    for y in range(1290, 1304):
        steps.append(abs(fo[y] - fo[y - 1]))
    bars['1b_rows_1291_1302_between_and_steps'] = {'between_hisleft_thigh_and_S': between_ok,
                                                  'max_row_step_px_1290_1303': r(max(steps), 2),
                                                  'bar': 'between (0.5 px tolerance), steps <= 1.5 px',
                                                  'pass': between_ok and max(steps) <= 1.5}
    pn = profile_stats(fo, 'his-left after')
    pb = profile_stats(fa, 'his-left before')
    pr = profile_stats(fb, 'his-right mirrored')
    P['profile_stats'] = {'after': pn, 'before': pb, 'hisright_mirrored': pr}
    fly_L = 678.5
    prot = fly_L - pn['most_forward_x']
    bars['2a_protrusion_over_fly_line'] = {'value_px': r(prot), 'fly_line_used': fly_L,
                                          'fly_line_measured_after': pn['fly_line_x'], 'hisright': pr['protrusion_px'],
                                          'bar': '10.4-12.8', 'pass': 10.4 <= prot <= 12.8}
    bars['2b_peak_row'] = {'value': pn['peak_row'], 'hisright': pr['peak_row'], 'bar': '1243-1253',
                           'pass': 1243 <= pn['peak_row'] <= 1253}
    ys = np.arange(PY0, PY1 + 1)
    xs_new = smooth1d(arr(fo, PY0, PY1), 2.0)
    ahead = contiguous_run(ys, (ys >= 1150) & (ys <= 1340) & (xs_new < fly_L), pn['peak_row'])
    span = int(ahead.max() - ahead.min()) if len(ahead) else 0
    bars['2c_rows_ahead_of_fly_line'] = {'value_span': span, 'first_last': [int(ahead.min()), int(ahead.max())],
                                        'count': int(len(ahead)), 'hisright_span': pr['rows_ahead_span'],
                                        'hisright_first_last': pr['rows_ahead_first_last'], 'bar': '65-79',
                                        'pass': 65 <= span <= 79}
    bars['2d_circle_fit_radius'] = {'value_px': pn['circle_fit_radius_px'], 'hisright': pr['circle_fit_radius_px'],
                                    'bar': '41-50', 'pass': 41 <= pn['circle_fit_radius_px'] <= 50}

    # ------------------------------------------------ shading
    exO, exB = rip_exclusion(O), rip_exclusion(Bm)
    up_n = patch(O, LO, fo, exO, 1193, 1251, 2, 8)
    up_r = patch(Bm, LB, fb, exB, 1193, 1251, 2, 8)
    lo_n = patch(O, LO, fo, exO, 1252, 1293, 2, 8)
    lo_r = patch(Bm, LB, fb, exB, 1252, 1310, 2, 8)
    lo_r2 = patch(Bm, LB, fb, exB, 1252, 1293, 2, 8)
    deep = lambda y: back_limit(y) - 2 - np.ceil(fo[y])  # noqa: E731
    dp_n = patch(O, LO, fo, exO, 1252, 1293, 8, deep)
    dp_r = patch(Bm, LB, fb, exB, 1252, 1293, 8, deep)
    dpu_n = patch(O, LO, fo, exO, 1193, 1251, 8, deep)
    dpu_r = patch(Bm, LB, fb, exB, 1193, 1251, 8, deep)
    P['shading'] = {'upper_2_8': {'after': up_n, 'hisright': up_r},
                    'lower_2_8': {'after': lo_n, 'hisright_1252_1310': lo_r, 'hisright_1252_1293': lo_r2},
                    'lower_8_to_B-2': {'after': dp_n, 'hisright_same_depths': dp_r},
                    'upper_8_to_B-2(reported)': {'after': dpu_n, 'hisright_same_depths': dpu_r}}
    bars['3a_upper_half_depth_2_8'] = {'value': up_n['luma_mean'], 'hisright': up_r['luma_mean'], 'bar': '+-3',
                                       'pass': abs(up_n['luma_mean'] - up_r['luma_mean']) <= 3}
    bars['3b_lower_half_depth_2_8'] = {'value': lo_n['luma_mean'], 'hisright': lo_r['luma_mean'], 'bar': '+-3',
                                       'pass': abs(lo_n['luma_mean'] - lo_r['luma_mean']) <= 3}
    bars['3c_lower_half_depth_8_to_B-2'] = {'value': dp_n['luma_mean'], 'hisright': dp_r['luma_mean'], 'bar': '+-3',
                                            'pass': abs(dp_n['luma_mean'] - dp_r['luma_mean']) <= 3}
    # crease tracks on the mound, depth 3-25, rows 1213-1285
    tr = {}
    for nm, img, L_, f_, ex_ in (('after', O, LO, fo, exO), ('hisright', Bm, LB, fb, exB), ('before', A, LA, fa, rip_exclusion(A))):
        tr[nm] = {'dark': tracks(L_, f_, ex_, 1213, 1285, 3, 25, True), 'light': tracks(L_, f_, ex_, 1213, 1285, 3, 25, False)}
    P['mound_tracks_depth3_25_rows1213_1285'] = tr

    def creases(t):
        # a track entering at the first row (1213) is the fly stitching / top highlight coming down from above
        return [x for x in t['dark'] + t['light'] if x['rows'][0] > 1215]
    cn, cr_ = creases(tr['after']), creases(tr['hisright'])
    bars['3d_no_crease_track_on_mound'] = {'value_tracks_starting_on_mound': len(cn), 'hisright': len(cr_),
                                           'all_tracks_after': len(tr['after']['dark']) + len(tr['after']['light']),
                                           'all_tracks_hisright': len(tr['hisright']['dark']) + len(tr['hisright']['light']),
                                           'bar': 'no crease track >= 12 rows starting on the mound', 'pass': len(cn) == 0}
    # last fly-stitch row: MEASURE's light tracks (rows 1153-1340, depth 3-90); the fly-stitch track is the one
    # that starts above row 1200 within 16 px of the front edge and runs below row 1200
    lt_n = tracks(LO, fo, exO, 1153, 1340, 3, 90, False)
    lt_r = tracks(LB, fb, exB, 1153, 1340, 3, 90, False)
    lt_b = tracks(LA, fa, rip_exclusion(A), 1153, 1340, 3, 90, False)

    def stitch_end(t):
        c = [x['rows'][1] for x in t if x['rows'][0] < 1200 and x['rows'][1] > 1200 and x['depth_from_front'][1] <= 16]
        return max(c) if c else None
    P['fly_stitch_tracks'] = {'after': [x for x in lt_n if x['depth_from_front'][1] <= 16],
                              'hisright': [x for x in lt_r if x['depth_from_front'][1] <= 16],
                              'before': [x for x in lt_b if x['depth_from_front'][1] <= 16]}
    se_n, se_r, se_b = stitch_end(lt_n), stitch_end(lt_r), stitch_end(lt_b)
    bars['3e_last_fly_stitch_row'] = {'value': se_n, 'hisright': se_r, 'before': se_b, 'bar': '1238-1248',
                                      'pass': se_n is not None and 1238 <= se_n <= 1248}

    # ------------------------------------------------ outline
    on = outline_rows(LO, fo, 1180, 1302)
    os_ = outline_rows(LS, fs, 1180, 1302)
    mins = [v[0] for v in on.values()]
    widths = {y: v[1] for y, v in on.items() if not v[2]}
    widths_S = {y: v[1] for y, v in os_.items() if not v[2]}
    merged = [y for y, v in on.items() if v[2]]
    wvals = list(widths.values())
    bars['4_outline'] = {'min_luma_max_over_rows': r(max(mins)), 'min_luma_mean': r(np.mean(mins)),
                         'width_lt40_rows_measured': len(wvals),
                         'width_lt40_min_max': [int(min(wvals)), int(max(wvals))] if wvals else None,
                         'width_lt40_hisright_same_rows_min_max': [int(min(widths_S.values())), int(max(widths_S.values()))] if widths_S else None,
                         'rows_measured': [min(widths), max(widths)] if widths else None,
                         'rows_not_bounded(denim behind the line under 40, as on his-right)': len(merged),
                         'row_of_max_min_luma': int(max(on, key=lambda y: on[y][0])),
                         'hisright_min_luma_same_row': r(os_[int(max(on, key=lambda y: on[y][0]))][0]),
                         'bar': 'min luma <= 14 every row 1180-1302; line (luma < 40) 3-5 px where lit denim (>= 40) bounds it within 6 px',
                         'pass': max(mins) <= 14 and (not wvals or (min(wvals) >= 3 and max(wvals) <= 5))}
    P['outline_rows_every5'] = {y: {'min': r(on[y][0]), 'width_lt40': on[y][1], 'merged': on[y][2],
                                    'S_width_lt40': os_[y][1]} for y in range(1180, 1303, 5)}

    # ------------------------------------------------ seam / halo
    ring_d, ring_pre, ring_edit = [], [], []
    for y in range(1181, 1293):
        fi = int(np.floor(fo[y]))
        ref = LA[y, fi - 20:fi - 9].mean()
        ring_d.append(float(LO[y, fi - 6:fi].mean() - ref))          # after vs his-left background further out
        ring_pre.append(float(LA[y, fi - 6:fi].mean() - ref))        # the same pixels before the edit
        ring_edit.append(float(np.abs(LO[y, fi - 6:fi] - LA[y, fi - 6:fi]).max()))
    ring_d, ring_pre, ring_edit = np.array(ring_d), np.array(ring_pre), np.array(ring_edit)
    blk = []
    for i in range(0, len(ring_d), 10):
        da, dp = float(ring_d[i:i + 10].mean()), float(ring_pre[i:i + 10].mean())
        blk.append({'rows': [1181 + i, min(1181 + i + 9, 1292)], 'after_minus_ref': r(da, 2), 'before_minus_ref': r(dp, 2),
                    'ok': abs(da) <= 2 or abs(da - dp) <= 0.5})
    bars['5a_ring_1_6px_in_front'] = {'mean_after_minus_ref': r(ring_d.mean(), 2), 'mean_before_same_px_minus_ref': r(ring_pre.mean(), 2),
                                      'max_abs_change_by_edit_in_ring_luma': r(ring_edit.max(), 1),
                                      'blocks_10_rows': blk, 'rows': [1181, 1292],
                                      'bar': '+-2 per 10-row block, or the same as before the edit (pre-existing background, within 0.5)',
                                      'pass': all(b['ok'] for b in blk) and abs(ring_d.mean()) <= 2}
    gx = ndi.sobel(LO, 1)
    gy = ndi.sobel(LO, 0)
    sob = np.hypot(gx, gy) / 8.0
    gxa = ndi.sobel(LA, 1)
    gya = ndi.sobel(LA, 0)
    soba = np.hypot(gxa, gya) / 8.0
    exA = rip_exclusion(A)
    den = np.zeros((H, W), bool)
    for y in range(1150, 1331):
        den[y, int(np.ceil(fa[y])) + 5:761] = True
    den &= ~exA & ~M
    p90 = float(np.percentile(soba[den], 90))
    bands = {}
    top = np.zeros((H, W), bool)
    for y in range(1180, 1193):
        top[y, int(np.ceil(fo[y])) + 4:int(back_limit(y)) + 1] = True
    bands['top_rows_1180_1192'] = top & M
    fb_band = (Wt > 0.03) & (Wt < 0.97) & M
    bk = fb_band.copy()
    bk[:1193] = False
    bk[1290:] = False
    bands['back_rows_1193_1289'] = bk
    bt = fb_band.copy()
    bt[:1290] = False
    bands['bottom_rows_1290_1302'] = bt
    sb = {}
    ok = True
    for nm, m in bands.items():
        v = float(sob[m].mean())
        va = float(soba[m].mean())
        sb[nm] = {'mean_abs_sobel_after': r(v, 2), 'same_px_before': r(va, 2), 'n_px': int(m.sum())}
        ok &= v <= p90
    bars['5b_feather_sobel'] = {'bands': sb, 'hisleft_denim_p90': r(p90, 2), 'bar': 'each band mean <= p90', 'pass': ok}
    # stitch-line continuity rows 1180-1196
    lines = []
    for y in range(1176, 1200):
        lines.append(light_lines(LO, y, 681, 698))
    tracks_x = {0: [], 1: [], 2: []}
    ok_st, worst = True, 0
    prev = None
    for i, y in enumerate(range(1176, 1200)):
        pk_ = sorted(lines[i])
        if len(pk_) < 3:
            continue
        pk_ = pk_[:3]
        if prev is not None and 1180 <= y <= 1196:
            for j in range(3):
                dd = abs(pk_[j] - prev[j])
                worst = max(worst, dd)
        prev = pk_
        for j in range(3):
            tracks_x[j].append((y, pk_[j]))
    ok_st = worst <= 1
    bars['5c_stitch_lines_continuous_1180_1196'] = {'max_row_to_row_dx': int(worst),
                                                    'line_x_at_1176_1188_1196': {
                                                        str(j): [x for (y, x) in tracks_x[j] if y in (1176, 1188, 1196)]
                                                        for j in range(3)},
                                                    'bar': '<= 1 px', 'pass': ok_st}

    # ------------------------------------------------ front view cover
    t0, t1 = pn['swell_top_row'], pn['thigh_junction_row']
    cov = max(0, min(t1, 1296) - max(t0, 1205) + 1) / float(1296 - 1205 + 1)
    bars['7_front_view_rows_cover'] = {'mound_rows_after': [t0, t1], 'front_view_bulge_rows': [1205, 1296],
                                       'cover': r(cov * 100, 1), 'bar': '>= 90 %', 'pass': cov >= 0.9}

    P['bars'] = bars
    P['all_pass'] = all(b['pass'] for b in bars.values())
    json.dump(P, open(a.json, 'w'), indent=1, default=lambda o: o.tolist() if hasattr(o, 'tolist') else str(o))
    for k, v in bars.items():
        print(('PASS ' if v['pass'] else 'FAIL ') + k, {kk: vv for kk, vv in v.items() if kk not in ('pass',)})
    print('ALL PASS' if P['all_pass'] else 'NOT ALL PASS', '| diff', P['diff'], '| md5', P['md5'])


if __name__ == '__main__':
    main()
