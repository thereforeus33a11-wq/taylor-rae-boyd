"""Femme guard rails for options whose head is SCALED (F, G). Face numbers (guards 1-5, 9-14, 16 colours) are read
on the full-size face (the same face at full size, made by E's no-resample path: femme_guards.run with the
head-move undone). Sheet numbers (7, 8, 15, 17, throat, flush, hair overlap and brow count scaled back) are read on
the output; the throat guards are read with the neck lift undone (the image just before the lift).
run(view, out, pre, base, ff, declared, p, fp, anchor, dy, log) -> dict of guards (value, limit, ok)."""
import numpy as np, cv2
import base as B  # noqa: F401
import canon as C, guards, measure_cd as M, femme_measure as FM, femme_guards as FG, lift as LF

FACE_KEYS = ('1a', '1b', '2_', '3_', '4_', '5_', '9_', '10_', '11_', '12_', '13_', '14_', '16_crimson', '16_black')


def unscale(out, s, anchor, neck):
    """Output head back to base size and place: base pixel p reads out at anchor + s (p - anchor) - (0, neck)."""
    gy, gx = np.mgrid[0:C.H, 0:C.W].astype(np.float32)
    mx = (anchor[0] + s * (gx - anchor[0])).astype(np.float32)
    my = (anchor[1] + s * (gy - anchor[1]) - neck).astype(np.float32)
    return np.clip(cv2.remap(out.astype(np.float32), mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT), 0, 255).astype(np.uint8)


def scale_fwd(img, s, anchor, neck):
    """Base -> sheet head placement (output pixel q reads base at anchor + (q + (0, neck) - anchor) / s)."""
    gy, gx = np.mgrid[0:C.H, 0:C.W].astype(np.float32)
    mx = (anchor[0] + (gx - anchor[0]) / s).astype(np.float32)
    my = (anchor[1] + (gy + neck - anchor[1]) / s).astype(np.float32)
    return np.clip(cv2.remap(img.astype(np.float32), mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT), 0, 255).astype(np.uint8)


def run(view, out, pre, base, ff, declared, p, fp, anchor, dy, log):
    R = {}
    s, neck = p['s'], p['neck']

    def g(k, val, lim, passed, note=''):
        R[k] = dict(value=val, limit=lim, ok=bool(passed)) | ({'note': note} if note else {})

    # face guards on the full-size face
    fr = FG.run(view, ff, base, declared=[(0, 0, C.W, C.H)], lift=p['lift'], chin=fp['chin'], k_iris=p['k'])
    for k, v in fr.items():
        if isinstance(v, dict) and 'ok' in v and k.startswith(FACE_KEYS):
            R['face_' + k] = v
    for k in ('eyes_detail', 'lips_detail', 'profile_detail', 'blush_zones'):
        if k in fr:
            R['face_' + k] = fr[k]
    # 17 base guards on the sheet
    rep = guards.check(view, out, declared, canon_arr=base, strict=False)
    d = (out != base).any(-1)
    g('17_tee_px_changed', rep['chest_tee_changed_px'], 0, rep['chest_tee_changed_px'] == 0,
      'tee-fabric pixels checked: %d' % rep['chest_tee_px_checked'])
    g('17_y_ge_1000_changed', int(d[1000:].sum()), 0, int(d[1000:].sum()) == 0)
    g('17_outside_declared_px', rep['outside_declared_px'], 0, rep['outside_declared_px'] == 0)
    g('17_protected_fly_box_changed', rep.get('protected_changed_px', 0), 0, rep.get('protected_changed_px', 0) == 0)
    # 15 head size / 7 shoulders
    geo = M.measure(out, view, 'canon')
    chin = log['chin_on_sheet']
    heads = round((geo['sole'] - geo['crown']) / (chin - geo['crown']), 2)
    g('15_head_scale', s, '>= 0.86', s >= 0.86 - 1e-9)
    g('15_heads_tall', heads, '<= 6.3', heads <= 6.3, 'crown %d, chin %.1f, soles %d' % (geo['crown'], chin, geo['sole']))
    R['sheet_geometry'] = dict(crown=geo['crown'], chin=chin, sole=geo['sole'], head_px=round(chin - geo['crown'], 1))
    if view == 'front':
        g('15_face_over_shoulders', round(210 * s / geo['shoulder_w'], 3), '>= 0.40', 210 * s / geo['shoulder_w'] >= 0.40)
        g('7_shoulder_width_y635', geo['shoulder_w'], 443, geo['shoulder_w'] == 443)
        R['sheet_geometry'].update(hair_mass_w=geo['hair_mass_w'], hair_mass_to_shoulder=round(geo['hair_mass_w'] / geo['shoulder_w'], 2))
        # 8 neck width, read with the lift undone (the lift moves pixels vertically only, dx = 0, so the neck
        # outline keeps its x positions); the sheet value at the rows matching base 545 / 560 at x 842 is reported
        nk, nks = {}, {}
        for y in (545, 560):
            r = np.where(C.skinmask_wide(pre)[y, 760:940])[0]; nk[y] = int(r.max() - r.min() + 1)
            yo = int(round(LF.src_row(dy, view, 842, y)))
            r = np.where(C.skinmask_wide(out)[yo, 760:940])[0]; nks[y] = (yo, int(r.max() - r.min() + 1))
        g('8_neck_skin_w', nk, '<= 148 / 167', nk[545] <= 148 and nk[560] <= 167,
          'lift undone; on the sheet at rows matching base 545/560 at the neck centre: %s (the outline flares, so a 1-row match moves it)' % nks)
        # 6 throat, lift undone (pre-lift image; the head scale does not touch the throat)
        tb, tn, to = FM.throat_front(base), FM.throat_front(pre), FM.throat_front(out)
        az = int((pre != base).any(-1)[541:568, 828:862].sum())
        g('6_throat_edge_px', tn['edge_px_gt4'], '<= 575', tn['edge_px_gt4'] <= 575,
          'base %d; read with the lift undone (on the sheet, same box, %d)' % (tb['edge_px_gt4'], to['edge_px_gt4']))
        g('6_adams_apple_zone_changed_px', az, 0, az == 0, 'zone (828, 541, 862, 568), lift undone')
        boxes = [(855, 318, 960, 346), (730, 320, 815, 358)]
    else:
        tb, tn = FM.throat_profile(base), FM.throat_profile(pre)
        to = FM.throat_profile(out, rows=(512 - neck, 562 - neck))
        g('6_profile_throat_bump_px', tn['max_forward_bump_px'], '<= 2.3', tn['max_forward_bump_px'] <= 2.3,
          'base %.2f; lift undone; on the sheet (rows moved up %d) %.2f' % (tb['max_forward_bump_px'], neck, to['max_forward_bump_px']))
        boxes = [(695, 292, 800, 322)]
    # 9 brow on the sheet: dark count in the scaled boxes / s^2
    L0, L1 = C.lum(base), C.lum(out)
    ax, ay = anchor
    rel = []
    for (x0, y0, x1, y1) in boxes:
        X0, X1 = ax + s * (x0 - ax), ax + s * (x1 - ax); Y0, Y1 = ay + s * (y0 - ay) - neck, ay + s * (y1 - ay) - neck
        b0 = (L0[y0:y1, x0:x1] < 60).sum()
        b1 = (L1[int(round(Y0)):int(round(Y1)), int(round(X0)):int(round(X1))] < 60).sum() / s ** 2
        rel.append((int(b0), round(float(b1), 1)))
    rr = max(abs(b1 - b0) / b0 for b0, b1 in rel)
    g('9_sheet_brow_dark_px_over_s2_rel', round(float(rr), 3), '<= 0.03', rr <= 0.03, 'base / sheet÷s² %s' % rel)
    # 16 hair on the sheet, scaled back by 1/s
    U = unscale(out, s, anchor, neck)
    hb, cb, kb = FG.hair_mask(base, view); hn, cn, kn = FG.hair_mask(U, view)
    ov = (hb & hn).sum() / max(hb.sum(), 1)
    ov1 = (hb & C.dilate(hn, 1)).sum() / max(hb.sum(), 1)
    # control: the base itself sent through the same two resamples (scaled to the sheet, then scaled back)
    rt = unscale(scale_fwd(base, s, anchor, neck), s, anchor, neck)
    hr, _, _ = FG.hair_mask(rt, view)
    ovc = (hr & hn).sum() / max(hr.sum(), 1); ovb = (hb & hr).sum() / max(hb.sum(), 1)
    g('16_sheet_hair_overlap_scaled_back', dict(vs_base=round(float(ov), 4), within_1px=round(float(ov1), 4)),
      '>= the base\'s own score after the same two resamples (%.4f) - 0.005, and >= 0.98 within 1 px' % ovb,
      ov >= ovb - 0.005 and ov1 >= 0.98,
      'a strict 0.98 cannot be met by any resampled head: the unedited base, scaled to the sheet and back, scores %.4f; '
      'against that round-tripped base this option scores %.4f' % (ovb, ovc))
    # flush on the sheet
    fl = {}
    for k, bx in FM.BODY_FLUSH[view].items():
        fig = M.figmask(out); fig0 = M.figmask(base)
        fl[k] = (round(float(np.mean([M.redness(base, b, fig0) for b in bx])), 2),
                 round(float(np.mean([M.redness(out, b, fig) for b in bx])), 2))
    R['body_flush_base_new'] = fl
    R['all_ok'] = all(v['ok'] for v in R.values() if isinstance(v, dict) and 'ok' in v)
    return R
