"""Option E: adult-femme face cues, light. The head stays the same size (lifted 4 px whole, no resampling, so
the 4 px longer chin lands where the chin was). Less pink flush on the shoulders and elbows, collarbones a little
clearer. Nothing masculine: no Adam's apple, no tendons, no jaw or shoulder push. Pixel work only."""
import sys, os, json, copy, numpy as np, cv2
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/adult_femme/tools')
import base
import canon as C, paint as P, facecues as FC, headscale as HS, headscale_cd as HSCD, opt_C
import blush_map, eyes2, face_field, shift

ID = 'E'
PRM = dict(k=0.94, lid=2.0, corner=2.0, lower=1.0, spec_pull=0.5, darken=0.04, wing=3.0, prof_lid=2.0,
           keep_ell={'front': 0.65, 'hisleft': 0.70}, keep_nose=0.0, keep_rest=0.05, gate=(30, 44),
           nose_frac=0.9, nose_gate=(20, 34), flush={'front': (0.70, 32, 48), 'hisleft': (0.55, 40, 56)}, shine=0.5, bow_line=0.35,
           contour=0.07, collar=0.5, lift=4)
OUT = base.AF + '/options/' + ID
HEAD_ROI = (540, 0, 1130, 600)
CONTOUR = {'front': [[(752, 432), (769, 445), (786, 456)], [(920, 424), (904, 438), (887, 450)]], 'hisleft': []}


def body_boxes(view):
    bb = copy.deepcopy(FC.BODY_BLUSH[view])
    if view == 'hisleft':
        bb[1] = ((853, 842, 970, 1000), bb[1][1])           # stop at y 1000
    return bb


def declared(view):
    return [HEAD_ROI] + [r for r, _ in body_boxes(view)]


def flush(a, can, view, frac, rg_lo=40, rg_hi=56):
    saved = FC.BODY_BLUSH[view]
    FC.BODY_BLUSH[view] = body_boxes(view)
    try:
        out, info = FC.body_blush(a, can, view, frac, rg_lo, rg_hi)
    finally:
        FC.BODY_BLUSH[view] = saved
    if view == 'hisleft':                                    # fade the elbow change out between y 975 and 999
        x0, y0, x1, y1 = 853, 975, 970, 1000
        w = np.clip((999 - np.arange(y0, y1)) / 24.0, 0, 1)[:, None, None]
        o = a[y0:y1, x0:x1].astype(np.float32); n = out[y0:y1, x0:x1].astype(np.float32)
        out[y0:y1, x0:x1] = np.clip(np.rint(o + (n - o) * w), 0, 255).astype(np.uint8)
    return out, info


def lip_shine(a, view, strength):
    if view != 'front':
        return a, 0
    off, n = FC.lip_shine_off(a, view)
    t = np.full((C.H, C.W), strength / 0.9, np.float32)
    t[462:464] *= 0.4                                         # keep a thin horizontal sheen
    o = a.astype(np.float32); f = off.astype(np.float32)
    return np.clip(np.rint(o + (f - o) * t[..., None]), 0, 255).astype(np.uint8), n


def contour(a, can, view, opacity):
    sk = C.erode(C.skinmask_wide(can), 1).astype(np.float32)
    for pts in CONTOUR[view]:
        A = P.soft(P.stroke(pts, 10.0, taper=(0.35, 0.35), wmin=0.3), 5.0) * sk
        a = P.warm_shadow(a, A, opacity)
    return a


def bow_line(img, strength, dy):
    """Darken the upper-lip top outline along the new bow (front), 1 px. The edge is found as in
    femme_measure.lips_front (lip redness 14 over the skin just above), on the warped lips."""
    f = img.astype(np.int32)
    rg = cv2.GaussianBlur((f[..., 0] - f[..., 1]).astype(np.float32), (0, 0), 0.8)
    y0 = 440 - dy                                  # base row 440 after the 4 px lift
    pts = []
    for x in range(828, 857):
        col = rg[y0:y0 + 20, x]
        skin = float(np.median(rg[y0:y0 + 4, 812:870]))
        on = np.where(col > skin + 14)[0]
        if len(on):
            pts.append((x, y0 + on.min() - 0.5))
    if len(pts) < 10:
        return img, []
    pts = np.array(pts, float)
    ys = np.convolve(np.pad(pts[:, 1], 1, mode='edge'), np.ones(3) / 3, mode='valid')
    ctrl = [(x, y) for x, y in zip(pts[::3, 0], ys[::3])]
    A = P.stroke(ctrl, 1.0, taper=(0.3, 0.3), wmin=0.3)
    return P.warm_line(img, A, strength), [(float(x), round(float(y), 1)) for x, y in ctrl]


def collarbones(img, can, view, k):
    sk = C.erode(C.skinmask_wide(can), 1).astype(np.float32)
    L = C.lum(can); lit = np.clip((L - 150) / 40.0, 0, 1)
    hl = (255, 238, 232)
    import opt_A
    if view == 'front':
        right = opt_A.snap(can, [(866, 576), (877, 572), (888, 570), (902, 568), (918, 566)]) + [(930, 565)] + \
            opt_A.snap(can, [(954, 562), (962, 559), (970, 556)]) + [(982, 554), (992, 553)]
        left = opt_A.snap(can, [(830, 580), (824, 576), (816, 572), (806, 570)]) + [(795, 569), (784, 569), (776, 570)]
        strokes = [[(861, 581)] + right, [(836, 584)] + left]
        for pts in strokes:
            A = P.stroke(pts, 1.7, taper=(0.15, 0.45), wmin=0.25) * sk
            img = P.warm_line(img, A, 1.04 * k)
            H = P.soft(P.stroke(opt_A.offset(pts, 0, -3.2), 2.6, taper=(0.2, 0.5)), 1.1) * sk * lit
            img = P.screen(img, H, hl, 0.40 * k)
            S = P.soft(P.stroke(opt_A.offset(pts, 0, 4.0), 5.5, taper=(0.2, 0.5)), 2.0) * sk
            img = P.warm_shadow(img, S, 0.32 * k)
        N = P.soft(P.stroke([(841, 586), (848, 588), (856, 586)], 5.0, taper=(0.3, 0.3)), 2.0) * sk
        img = P.warm_shadow(img, N, 0.28 * k)
    else:
        cb = opt_A.snap(can, [(822, 569), (832, 566), (842, 563), (852, 560)]) + [(860, 557)]
        strokes = [cb]
        A = P.stroke(cb, 1.7, taper=(0.3, 0.45), wmin=0.25) * sk
        img = P.warm_line(img, A, 1.04 * k)
        H = P.soft(P.stroke(opt_A.offset(cb, 0, -3.0), 2.4, taper=(0.3, 0.5)), 1.0) * sk * lit
        img = P.screen(img, H, hl, 0.35 * k)
        S = P.soft(P.stroke(opt_A.offset(cb, 0, 3.8), 5, taper=(0.3, 0.5)), 1.8) * sk
        img = P.warm_shadow(img, S, 0.32 * k)
    return img, strokes


def face_prep(view, can, p, log):
    a = can.copy()
    a, binfo = blush_map.reduce(a, view, p['keep_ell'][view], p['keep_nose'], p['keep_rest'], *p['gate'])
    a = blush_map.nose_pass(a, view, p['nose_frac'], *p['nose_gate'])
    a, nshine = lip_shine(a, view, p['shine'])
    eyes = []
    if view == 'front':
        a = eyes2.front(a, p['k'], p['lid'], p['corner'], p['lower'], p['spec_pull'], p['darken'], p['wing'], eyes)
    else:
        a = eyes2.profile(a, p['prof_lid'], p['spec_pull'], p['darken'], eyes)
    a = contour(a, can, view, p['contour'])
    a, finfo = flush(a, can, view, *p['flush'][view])
    log.update(face_blush=binfo, lip_shine_px=nshine, eyes=eyes, flush=finfo)
    return a


NAPE_BOX = (920, 470, 921, 471)   # C/D's nape refill is for heads smaller than B's; a 4 px move needs none (1 px no-op box)


def bg_like(img):
    f = img.astype(np.float32)
    return np.sqrt(((f - C.BG) ** 2).sum(-1)) < 16


def fill_holes(out, can, dbg, roi=(840, 420, 960, 520)):
    """Profile, behind the ear and at the nape: where the head layer moved up it uncovers a few rows that the
    head-scale code refilled with background (the neck polygon does not reach under the earlobe or the nape hair).
    Those uncovered pixels that sit inside the body (not connected to the open background) are inpainted from
    their surroundings (neck shadow, hair, choker)."""
    from scipy import ndimage as ndi
    x0, y0, x1, y1 = roi
    fig = C.figmask(can, 18)
    exp_ = dbg['R_fill'] & (dbg['A_head'] < 0.98) & (dbg['Aj'] < 0.5) & fig
    zone = np.zeros(fig.shape, bool); zone[y0:y1, x0:x1] = True
    exp_ &= zone
    openbg = bg_like(out) & ~fig
    lab, n = ndi.label(C.dilate(exp_, 0))
    m = np.zeros(fig.shape, bool); comps = []
    for i in range(1, n + 1):
        c = lab == i
        if (C.dilate(c, 1) & openbg).sum() > 2:
            continue
        m |= c
        ys, xs = np.where(c)
        comps.append((int(c.sum()), int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())))
    fill_holes.comps = comps
    if not m.any():
        return out, 0
    res = cv2.inpaint(out, (C.dilate(m, 1) * 255).astype(np.uint8), 3, cv2.INPAINT_TELEA)
    return res, int(m.sum())


def jaw_specks(out, can, dy, zone=(760, 440, 935, 500)):
    """Front: single light specks left in the hair 2+ px outside the jaw outline after the inward taper (the
    outline's own light rim stays). Pixels much lighter than their 5x5 median that were not light in the base
    (at the moved position) and are not next to the outline get the median colour."""
    x0, y0, x1, y1 = zone
    sh = can.copy(); sh[0:C.H - dy] = can[dy:]
    def spec(x):
        L = C.lum(x).astype(np.float32)
        return L - cv2.medianBlur(np.clip(L, 0, 255).astype(np.uint8), 5).astype(np.float32)
    m = (spec(out) > 22) & (spec(sh) < 8)
    m &= ~C.dilate(C.lum(out) < 110, 1)
    z = np.zeros(m.shape, bool); z[y0:y1, x0:x1] = True; m &= z
    med = cv2.medianBlur(out, 5)
    res = out.copy(); res[m] = med[m]
    return res, int(m.sum())


def head_step(view, can, a, p, fp, log):
    dy = p['lift']
    if view == 'front':
        F = face_field.front(fp)
        with shift.HeadShift(dy), FC.HeadWarpHook(HS, F, stamps=FC.STAMPS['front']):
            out, hl = HSCD.head_scale_front(a, can, s=1.0, anchor=(842.0, 507.0))
        out, nfix = opt_C.neck_rim_restore(out, can)
        out, nsp = jaw_specks(out, can, dy)
        log['jaw_specks_fixed_px'] = nsp
        log['neck_rim_px_restored'] = nfix
        cw = F.fwd(np.array([842.0]), np.array([507.0]))
        log['chin_outer_on_sheet'] = round(float(cw[1][0]) - dy, 2)
    else:
        F = face_field.profile(fp)
        with shift.HeadShift(dy), FC.HeadWarpHook(HS, F, stamps=FC.STAMPS['hisleft']):
            out, hl, dbg = HSCD.head_scale_hisleft(a, can, s=1.0, anchor=(840.0, 490.0), nape_box=NAPE_BOX)
        out, nh = fill_holes(out, can, dbg)
        log['enclosed_holes_filled'] = dict(px=nh, comps=getattr(fill_holes, 'comps', []))
        cw = F.fwd(np.array([728.0]), np.array([505.0]))
        log['chin_low_on_sheet'] = round(float(cw[1][0]) - dy, 2)
    log['head'] = {k: v for k, v in hl.items() if k in ('scale', 'strand', 'nape_refill_px', 'nape_seam_px',
                                                         'throat_top_new', 'crown_before')}
    log['head']['move'] = 'whole head layer up %d px, integer shift, no resampling' % dy
    return out, F


def build(view, p=PRM, fp=None):
    fp = face_field.PARAMS[ID] if fp is None else fp
    can = base.load_base(view)
    log = {'params': p, 'face_params': fp}
    a = face_prep(view, can, p, log)
    out, F = head_step(view, can, a, p, fp, log)
    if view == 'front':
        out, bow = bow_line(out, p['bow_line'], p['lift'])
        log['bow_line_ctrl'] = bow
    out, cb = collarbones(out, can, view, p['collar'])
    log['collarbone_strokes'] = cb
    return can, out, log, F


def jdump(o, path):
    json.dump(o, open(path, 'w'), indent=1,
              default=lambda v: v.tolist() if hasattr(v, 'tolist') else (list(v) if isinstance(v, tuple) else
                                                                        (bool(v) if isinstance(v, np.bool_) else str(v))))


if __name__ == '__main__':
    import femme_guards as FG
    from PIL import Image
    os.makedirs(OUT, exist_ok=True)
    report, glog = {}, {}
    for view in ('front', 'hisleft'):
        can, img, log, F = build(view)
        g = FG.run(view, img, can, declared(view), lift=PRM['lift'], chin=face_field.PARAMS[ID]['chin'])
        g['base_vs_base_ok'] = {k: v['ok'] for k, v in FG.run(view, can, can, declared(view), lift=0, chin=0).items()
                                if isinstance(v, dict) and 'ok' in v}
        if not g['all_ok']:
            jdump(g, '/dev/shm/af/E_%s_guards_FAILED.json' % view)
            raise SystemExit('femme guard failed for %s: %s' % (view, [k for k, v in g.items() if isinstance(v, dict) and v.get('ok') is False]))
        C.save(img, OUT + '/%s.png' % view)
        d = (img != can).any(-1)
        C.save_any((d * 255).astype(np.uint8), OUT + '/diff_%s.png' % view)
        amp = np.clip(np.abs(img.astype(np.int16) - can.astype(np.int16)).max(-1) * 6, 0, 255).astype(np.uint8)
        C.save_any(amp, OUT + '/diff_%s_x6.png' % view)
        from scipy import ndimage as ndi
        fig = C.figmask(can, 18)[:900]; lab, n = ndi.label(fig)
        big = lab == (np.argmax(ndi.sum(fig, lab, range(1, n + 1))) + 1); xs = np.where(big.any(0))[0]
        x0, x1 = max(0, xs.min() - 10), min(C.W, xs.max() + 11)
        C.save_any(img[0:900, x0:x1], OUT + '/check_%s_head_shoulders.png' % view)
        report[view] = log; glog[view] = g
        print(view, 'saved; guards all ok; changed px', int(d.sum()), 'y>=1000 changed', int(d[1000:].sum()))
    jdump(report, OUT + '/build_log.json')
    jdump(glog, OUT + '/femme_guards.json')
