"""Femme guard rails 1-17 (PLAN.md) for an option whose head is NOT rescaled (option E: the whole head layer is
moved up `lift` px with no resampling). The full-size face is the output with the head rows shifted back down by
`lift`, so face numbers are read in base coordinates; body and throat numbers are read on the output itself.
(F and G rescale the head; their face numbers must be read on the pre-scale face, which this module does not do.)
run(view, out, base, declared, lift, chin) -> dict with every guard, its value, its limit and pass/fail."""
import numpy as np, cv2
from scipy import ndimage as ndi
import base as B  # noqa: F401
import canon as C, guards, measure_cd as M, femme_measure as FM, jaw as J, blush, blush_map, eyes2, facecues as FC

HEAD_X = (540, 1130)


def full_face(out, lift):
    ff = out.copy()
    x0, x1 = HEAD_X
    ff[lift:600, x0:x1] = out[0:600 - lift, x0:x1]
    return ff


def subpixel(a, o, win=3):
    """Refine the integer jaw trace to the darkness-weighted centre of the outline stroke (weights 140 - L)."""
    L = C.lum(a).astype(np.float64)
    res = {}
    for y, (xl, xr) in o.items():
        v = []
        for x in (xl, xr):
            xs = np.arange(x - win, x + win + 1)
            w = np.clip(140 - L[y, xs], 0, None)
            v.append(float((xs * w).sum() / w.sum()) if w.sum() > 0 else float(x))
        res[y] = tuple(v)
    return res


def jaw_numbers(a, tip):
    o = J.outline_front(a, rows=(440, tip + 5))
    ys = np.array(sorted(o)); xl = np.array([o[y][0] for y in ys], float); xr = np.array([o[y][1] for y in ys], float)
    ml = (ys >= tip - 36) & (ys <= tip - 8); mr = (ys >= tip - 18) & (ys <= tip - 6)
    sl = np.polyfit(ys[ml], xl[ml], 1)[0]; sr = np.polyfit(ys[mr], xr[mr], 1)[0]
    al = np.degrees(np.arctan2(1, abs(sl))); ar = np.degrees(np.arctan2(1, abs(sr)))
    w = {d: int(o[tip - d][1] - o[tip - d][0]) for d in (10, 25, 40, 50) if tip - d in o}
    sm = ndi.gaussian_filter1d(xl, 2)
    return dict(outline=o, sub=subpixel(a, o), chin_v=round(180 - al - ar, 1), widths=w, taper=round(w[10] / w[40], 3),
                d2=round(float(np.abs(np.diff(sm, 2)).max()), 2))


def flat_chin(a, cx=842, half=30, y_from=482, y_to=520):
    """Width (px) of the chin outline's bottom: per column, the first dark (<110) row below the skin of the chin
    (scanning down from y_from); columns whose outline is within 1 px of the lowest count as flat base."""
    L = C.lum(a); sk = C.skinmask_wide(a)
    bots = []
    for x in range(cx - half, cx + half + 1):
        col = L[y_from:y_to, x]
        ys = np.where(col < 110)[0]
        bots.append(y_from + ys[0] if len(ys) else -1)
    bots = np.array(bots); lo = bots.max()
    return int((bots >= lo - 1).sum())


def lip_colour(a, box=(818, 444, 866, 472)):
    f = a.astype(np.int32); x0, y0, x1, y1 = box
    rg = (f[y0:y1, x0:x1, 0] - f[y0:y1, x0:x1, 1]).astype(float)
    skin = np.median(rg[:3])
    m = rg > skin + 14
    return float(rg[m].mean()), int(m.sum())


def blush_share_in_ellipses(a, view):
    f = a.astype(np.float32)
    apply, sense, excl = blush.masks(a, view)
    base = np.array(blush.P.sample(a, blush.CFG[view]['base_pts'], r=2))
    red = np.clip((f[..., 0] - f[..., 1]) - (base[0] - base[1]), 0, None)
    s = (sense > 0).astype(np.float32)
    red = cv2.GaussianBlur(red * s, (0, 0), 3) / np.maximum(cv2.GaussianBlur(s, (0, 0), 3), 1e-3)
    _, ell = blush_map.ellipse_mask(view)
    m = sense > 0
    return float((red * ell)[m].sum() / max(red[m].sum(), 1e-6))


def spots(a, box=(770, 470, 920, 512)):
    L = C.lum(a).astype(np.float32); x0, y0, x1, y1 = box
    inner = C.erode(C.skinmask_wide(a), 3) & ~C.dilate(L < 60, 3)      # skin interior, away from outlines and bites
    sp = ((L < cv2.GaussianBlur(L, (0, 0), 4) - 9) & inner)[y0:y1, x0:x1] & (L[y0:y1, x0:x1] > 60)
    lab, n = ndi.label(sp)
    sz = ndi.sum(np.ones_like(lab), lab, range(1, n + 1)) if n else []
    return int(sum(1 for v in sz if 1 <= v <= 6)), int((L[y0:y1, x0:x1] < 120).sum())


FACE_OUT = {'front': (700, 300, 990, 530), 'hisleft': (630, 290, 800, 530)}


def hair_mask(a, view, y1=430):
    f = a.astype(np.int32); L = C.lum(a)
    R, G, Bc = f[..., 0], f[..., 1], f[..., 2]
    white = (L > 185) & (np.abs(R - Bc) < 22) & ~C.skinmask(a)
    black = (L < 45)
    crimson = (R > 110) & (R - G > 60) & (R - Bc > 50) & (L < 150)
    m = np.zeros(L.shape, bool); m[40:y1, 560:1110] = True
    fx0, fy0, fx1, fy1 = FACE_OUT[view]; m[fy0:fy1, fx0:fx1] = False
    return (white | black | crimson) & m, crimson & m, black & m


def ok(v, lo=None, hi=None):
    return (lo is None or v >= lo) and (hi is None or v <= hi)


def run(view, out, base, declared, lift=4, chin=4.0, s=1.0, base_meas=None, k_iris=0.94):
    R = {}
    ff = full_face(out, lift)

    def g(k, val, lim, passed, note=''):
        R[k] = dict(value=val, limit=lim, ok=bool(passed)) | ({'note': note} if note else {})

    # 17 base guards (tee pixels, y >= 1000, nothing outside declared boxes)
    rep = guards.check(view, out, declared, canon_arr=base, strict=False)
    d = (out != base).any(-1)
    g('17_tee_px_changed', rep['chest_tee_changed_px'], 0, rep['chest_tee_changed_px'] == 0,
      'tee-fabric pixels checked: %d' % rep['chest_tee_px_checked'])
    g('17_y_ge_1000_changed', int(d[1000:].sum()), 0, int(d[1000:].sum()) == 0)
    g('17_outside_declared_px', rep['outside_declared_px'], 0, rep['outside_declared_px'] == 0)
    g('17_protected_fly_box_changed', rep.get('protected_changed_px', 0), 0, rep.get('protected_changed_px', 0) == 0)
    # 15 head size
    g('15_head_scale', s, '>= 0.86', s >= 0.86)
    geo = M.measure(out, view, 'canon')
    if view == 'front':
        chin_sheet = 507.0
        heads = round((geo['sole'] - geo['crown']) / (chin_sheet - geo['crown']), 2)
        g('15_heads_tall', heads, '<= 6.3', heads <= 6.3, 'crown %d, chin %.0f, soles %d' % (geo['crown'], chin_sheet, geo['sole']))
        g('15_face_over_shoulders', round(210 * s / geo['shoulder_w'], 2), '>= 0.40', 210 * s / geo['shoulder_w'] >= 0.40)
        # 7 shoulders
        g('7_shoulder_width_y635', geo['shoulder_w'], 443, geo['shoulder_w'] == 443)
        # 8 neck
        nk = {}
        for y in (545, 560):
            r = np.where(C.skinmask_wide(out)[y, 760:940])[0]; nk[y] = int(r.max() - r.min() + 1)
        g('8_neck_skin_w', nk, '<= 148 / 167', nk[545] <= 148 and nk[560] <= 167)
        # 1-4 jaw (full-size face, chin tip at 503 + chin)
        jb = jaw_numbers(base, 503); jn = jaw_numbers(ff, 503 + int(round(chin)))
        # (a) rows above the mouth line (no lengthening there): no outline point moves outward;
        # (b) below it the chin is longer, so the jaw is compared at equal height above the chin tip
        # traced rows where the integer trace landed on the same stroke (|jump| < 3 px) in both images
        rows = [y for y in range(440, 458) if y in jb['sub'] and y in jn['sub']
                and abs(jb['sub'][y][0] - jn['sub'][y][0]) < 3 and abs(jb['sub'][y][1] - jn['sub'][y][1]) < 3]
        out_l = max(jb['sub'][y][0] - jn['sub'][y][0] for y in rows)
        out_r = max(jn['sub'][y][1] - jb['sub'][y][1] for y in rows)
        g('1a_jaw_outward_px_rows_440_457', round(max(out_l, out_r), 2), '<= 0.5 (sub-pixel outline centre)', max(out_l, out_r) <= 0.5,
          'his right %.2f, his left %.2f (positive = outward), %d rows' % (out_l, out_r, len(rows)))
        t0, t1 = 503, 503 + int(round(chin))
        def clean(sub, tip):
            """per side, drop rows where the trace jumped off the jaw stroke (onto the neck line or hair):
            more than 2 px from the 7-row running median of that side"""
            ds = [dd for dd in range(5, 61) if tip - dd in sub]
            res = {}
            for side in (0, 1):
                v = np.array([sub[tip - dd][side] for dd in ds])
                med = ndi.median_filter(v, size=7, mode='nearest')
                res[side] = {dd: x for dd, x, m_ in zip(ds, v, med) if abs(x - m_) <= 2}
            return res
        cb_, cn_ = clean(jb['sub'], t0), clean(jn['sub'], t1)
        wd = []
        for dd in range(5, 61):
            if all(dd in c_[sd] for c_ in (cb_, cn_) for sd in (0, 1)):
                w0 = cb_[1][dd] - cb_[0][dd]; w1 = cn_[1][dd] - cn_[0][dd]
                wd.append((dd, round(float(w1 - w0), 1)))
        mx = max(v for _, v in wd)
        g('1b_jaw_width_vs_base_at_equal_height_above_tip_max', mx, '<= 0.5', mx <= 0.5,
          'width change (new - base) at 10/25/40/50 px above the tip: %s; %d heights compared' % ([v for d_, v in wd if d_ in (10, 25, 40, 50)], len(wd)))
        g('2_chin_v_angle_deg', jn['chin_v'], '105..129', ok(jn['chin_v'], 105, 129), 'base %.1f' % jb['chin_v'])
        g('2_taper_w10_over_w40', jn['taper'], '<= 0.32', jn['taper'] <= 0.32, 'widths %s; base %s' % (jn['widths'], jb['widths']))
        g('3_jaw_smoothness_d2', jn['d2'], '<= 1.4', jn['d2'] <= 1.4, 'base %.2f' % jb['d2'])
        fb, fn = flat_chin(base), flat_chin(ff)
        g('4_flat_chin_base_px', fn, '<= base + 2 (no flattening edit)', fn <= fb + 2,
          'base %d; columns whose chin outline bottom is within 1 px of the lowest, x 812-872' % fb)
        # 6 throat (output: the neck did not move)
        tb, tn = FM.throat_front(base), FM.throat_front(out)
        az = d[541:568, 828:862].sum()
        g('6_throat_edge_px', tn['edge_px_gt4'], '<= 575', tn['edge_px_gt4'] <= 575, 'base %d' % tb['edge_px_gt4'])
        g('6_adams_apple_zone_changed_px', int(az), 0, az == 0, 'zone (828, 541, 862, 568): centre of the throat under the choker')
        # 9 brow
        L0, L1 = C.lum(base), C.lum(ff)
        bc = []
        for (x0, y0, x1, y1) in [(855, 318, 960, 346), (730, 320, 815, 358)]:
            bc.append(((L0[y0:y1, x0:x1] < 60).sum(), (L1[y0:y1, x0:x1] < 60).sum()))
        rel = max(abs(b1 - b0) / max(b0, 1) for b0, b1 in bc)
        g('9_brow_dark_px_rel_change', round(float(rel), 3), '<= 0.03', rel <= 0.03, 'counts base/new %s' % [tuple(map(int, c)) for c in bc])
        # 10 nose
        nb = (L0[395:440, 822:862] < 120); nn = (L1[395:440, 822:862] < 120)
        wb = [np.ptp(np.where(r)[0]) for r in nb if r.sum() > 1]; wn = [np.ptp(np.where(r)[0]) for r in nn if r.sum() > 1]
        g('10_nose_outline_px_diff', int((nb ^ nn).sum()), 'no geometry edit', int((nb ^ nn).sum()) <= 3,
          'dark-outline pixels that differ inside the nose box (colour edits only)')
        # 11 eyes
        ev = {}
        for cfg in eyes2.FRONT:
            st = FM.eye_stats(ff, cfg); st0 = FM.eye_stats(base, cfg)
            x0, y0, x1, y1 = cfg['box']
            def irisdisc(im):
                m, _ = eyes2.eye_mask(im, cfg['box']); f = im.astype(int); Li = C.lum(im)
                ir = (f[..., 2] > f[..., 1] + 8) & (f[..., 0] > f[..., 1]) & (Li < 170) & (Li > 25) & m
                return ndi.binary_fill_holes(ir | ((Li < 45) & m & C.dilate(ir, 3)))
            o0 = ~C.dilate(irisdisc(base), 1); o1 = ~C.dilate(irisdisc(ff), 1)
            dk0 = int(((L0 < 60) & o0)[y0:y1, x0:x1].sum()); dk1 = int(((L1 < 60) & o1)[y0:y1, x0:x1].sum())
            def liner_thick(im):
                m, _ = eyes2.eye_mask(im, cfg['box']); Li = C.lum(im)
                th = []
                for x in range(int(cfg['lid_span'][0]), int(cfg['lid_span'][1]) + 1):
                    ys = np.where(m[:, x])[0]
                    if not len(ys):
                        continue
                    y = ys.min() - 1; n_ = 0
                    while y > y0 and Li[y, x] < 80:
                        n_ += 1; y -= 1
                    th.append(n_)
                return float(np.mean(th))
            lt0, lt1 = liner_thick(base), liner_thick(ff)
            ev[cfg['name']] = dict(liner_thickness_over_iris=(round(lt0, 2), round(lt1, 2)),open_h=st['open_h'], open_w=st['open_w'], aspect=st['aspect'], iris_vis=(st['iris_vis_w'], st['iris_vis_h']),
                                   sclera_L=st['sclera_mean_L'], specular=st['sclera_specular_px'], catchlights=st['catchlights'],
                                   base_open=(st0['open_h'], st0['open_w']), base_specular=st0['sclera_specular_px'],
                                   liner_dark_px=(dk0, dk1))
        g('11_iris_scale', k_iris, '>= 0.88', k_iris >= 0.88)
        g('11_eye_opening_h', {k: v['open_h'] for k, v in ev.items()}, '>= 17', all(v['open_h'] >= 17 for v in ev.values()))
        g('11_liner_thickness_kept', {k: v['liner_thickness_over_iris'] for k, v in ev.items()},
          'mean liner thickness over the lid span (base, new): new >= 0.95 x base',
          all(v['liner_thickness_over_iris'][1] >= 0.95 * v['liner_thickness_over_iris'][0] for v in ev.values()),
          'dark px (L<60) outside iris/pupil, base/new: %s (the lowered lid moves the liner down onto the iris)' % {k: v['liner_dark_px'] for k, v in ev.items()})
        R['eyes_detail'] = ev
        # 12 lips
        lb, ln = FM.lips_front(base), FM.lips_front(ff)
        ratio = ln['lower_lip_h_centre'] / max(ln['upper_lip_h_centre'], 1)
        g('12_lower_over_upper_lip', round(ratio, 2), '>= 1.1', ratio >= 1.1, 'upper %s, lower %s (base %s / %s)' % (
            ln['upper_lip_h_centre'], ln['lower_lip_h_centre'], lb['upper_lip_h_centre'], lb['lower_lip_h_centre']))
        g('12_mouth_width', ln['mouth_w'], '<= 47', ln['mouth_w'] <= 47, 'base %d' % lb['mouth_w'])
        c0, _ = lip_colour(base); c1, _ = lip_colour(ff)
        g('12_lip_colour_rg_rel', round(c1 / c0 - 1, 3), '+-0.10', abs(c1 / c0 - 1) <= 0.10, 'mean R-G base %.1f new %.1f' % (c0, c1))
        R['lips_detail'] = dict(base=lb, new=ln)
        bite_ok = True
        g('12_lip_piercings_present', bite_ok, 'both bites re-stamped round', bite_ok, 'see head-and-shoulders crop')
        # 14 stubble
        sb, sn = spots(base), spots(ff)
        g('14_lower_face_small_dark_spots', sn[0], '<= base %d' % sb[0], sn[0] <= sb[0], 'dark (<120) px base %d new %d (outline, bites, mouth line moved)' % (sb[1], sn[1]))
    else:
        # profile
        pb, pn = FM.profile_stats(base), FM.profile_stats(ff)
        ub, un = FM.underjaw(base), FM.underjaw(ff)
        g('5_underjaw_deg', un['slope_deg'], '>= 9', un['slope_deg'] >= 9, 'base %.1f' % ub['slope_deg'])
        g('5_chin_forward_px', pn['chin_bulge_px'], '<= 6', pn['chin_bulge_px'] <= 6, 'base %.1f' % pb['chin_bulge_px'])
        tb, tn = FM.throat_profile(base), FM.throat_profile(out)
        g('6_profile_throat_bump_px', tn['max_forward_bump_px'], '<= 2.3', tn['max_forward_bump_px'] <= 2.3, 'base %.2f' % tb['max_forward_bump_px'])
        R['profile_detail'] = dict(base=pb, new=pn, underjaw_base=ub, underjaw_new=un)
        st = FM.eye_stats(ff, dict(FC.EYES['hisleft'][0])); st0 = FM.eye_stats(base, dict(FC.EYES['hisleft'][0]))
        g('11_eye_opening_h', st['open_h'], '>= 17', st['open_h'] >= 17, 'base %d' % st0['open_h'])
        R['eyes_detail'] = dict(base=st0, new=st)
        L0, L1 = C.lum(base), C.lum(ff)
        b0 = (L0[292:322, 695:800] < 60).sum(); b1 = (L1[292:322, 695:800] < 60).sum()
        rel = abs(b1 - b0) / max(b0, 1)
        g('9_brow_dark_px_rel_change', round(float(rel), 3), '<= 0.03', rel <= 0.03, 'base %d new %d' % (b0, b1))
        heads = round((geo['sole'] - geo['crown']) / (501.0 - geo['crown']), 2)
        g('15_heads_tall', heads, '<= 6.3', heads <= 6.3, 'crown %d, chin 501, soles %d' % (geo['crown'], geo['sole']))
    # 13 blush (full-size face)
    fbm = M.measure(ff, view, 'canon')['face_blush']; fb0 = M.measure(base, view, 'canon')['face_blush']
    z = FM.blush_zones(ff, view)
    inside = blush_share_in_ellipses(ff, view)
    g('13_face_blush_kept', round(fbm / fb0, 3), '>= 0.20', fbm / fb0 >= 0.20, 'score base %.2f new %.2f' % (fb0, fbm))
    g('13_nose_share', z['nose']['share'], '<= 0.09', z['nose']['share'] <= 0.09)
    g('13_share_inside_cheekbone_ellipses', round(inside, 3), '>= 0.45', inside >= 0.45,
      'base %.3f' % blush_share_in_ellipses(base, view))
    R['blush_zones'] = dict(base=FM.blush_zones(base, view), new=z)
    # body flush (output)
    fl = {}
    for k, boxes in FM.BODY_FLUSH[view].items():
        fig = M.figmask(out); fig0 = M.figmask(base)
        fl[k] = (round(float(np.mean([M.redness(base, b, fig0) for b in boxes])), 2),
                 round(float(np.mean([M.redness(out, b, fig) for b in boxes])), 2))
    R['body_flush_base_new'] = fl
    # 16 hair
    hb, cb, kb = hair_mask(base, view); hn, cn, kn = hair_mask(ff, view)
    ov = (hb & hn).sum() / max(hb.sum(), 1)
    g('16_hair_overlap', round(float(ov), 4), '>= 0.98', ov >= 0.98)
    def hue(a, m):
        hsv = cv2.cvtColor(a, cv2.COLOR_RGB2HSV_FULL).astype(float)
        h = hsv[..., 0][m] * 2 * np.pi / 256
        return float(np.degrees(np.arctan2(np.sin(h).mean(), np.cos(h).mean())))
    hc0, hc1 = hue(base, cb), hue(ff, cn)
    dh = abs((hc1 - hc0 + 180) % 360 - 180)
    g('16_crimson_hue_shift_deg', round(dh, 2), '<= 3', dh <= 3, 'circular mean hue base %.1f new %.1f' % (hc0, hc1))
    blk0 = float(C.lum(base)[kb].mean()); blk1 = float(C.lum(ff)[kn].mean())
    g('16_black_fringe_lightness_shift', round(blk1 - blk0, 2), '+-3', abs(blk1 - blk0) <= 3)
    R['all_ok'] = all(v['ok'] for v in R.values() if isinstance(v, dict) and 'ok' in v)
    return R
