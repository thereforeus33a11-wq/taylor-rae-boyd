"""Build H1 into fire/options/H1/: front.png, diffs, build_log.json, femme_guards.json (reused 1-17, read-only),
guards.json (the H1 guard set from fire/PLAN.md: femme 1-5, 6-8, 10, 12, 14, 15, 16, 17 + 9', 11', 12', 13',
under-eye, freckle rims, outside-mask). Stops (no write to options/) if any H1 guard fails."""
import sys, os, json, numpy as np, cv2
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/fire/tools')
import base
import canon as C, h1, eyes2, femme_guards as FG, femme_measure as FM
from scipy import ndimage as ndi
from PIL import Image

OUT = base.FIRE + '/options/H1'


def jdump(o, path):
    base._check_path(path)
    json.dump(o, open(path, 'w'), indent=1,
              default=lambda v: v.tolist() if hasattr(v, 'tolist') else (list(v) if isinstance(v, tuple) else
                                                                        (bool(v) if isinstance(v, np.bool_) else str(v))))


def disk_mask(shape, pts, r):
    m = np.zeros(shape, np.uint8)
    for x, y in pts:
        cv2.circle(m, (int(round(x)), int(round(y))), int(r), 1, -1)
    return m > 0


def guard_9p(can, out, log):
    """Brow lifted, not thickened: dark (L<60) px in the brow box, the box extended up by the lift + 1, barbell
    balls masked out (old and new positions)."""
    L0, L1 = C.lum(can), C.lum(out)
    lift = int(np.ceil(h1.PRM['brow_lift'])) + 1
    res = {}
    balls = log['brow']['barbell_balls']
    moved = [(x, y - log['brow']['lift_at_x'][920]) for x, y in balls]
    for name, (x0, y0, x1, y1), mask_balls in [('his left (lifted)', (855, 318 - lift, 960, 346), True),
                                               ('his right (under fringe, not edited)', (730, 320, 815, 358), False)]:
        ex = disk_mask(L0.shape, balls + moved, 7) if mask_balls else np.zeros(L0.shape, bool)
        b = int(((L0 < 60) & ~ex)[y0:y1, x0:x1].sum()); n = int(((L1 < 60) & ~ex)[y0:y1, x0:x1].sum())
        res[name] = dict(box=(x0, y0, x1, y1), base=b, new=n, rel=round((n - b) / max(b, 1), 4))
    ok = all(abs(v['rel']) <= 0.03 for v in res.values())
    return dict(value=res, limit='|rel| <= 0.03 per brow box', ok=ok)


def guard_11p(can, out):
    """Iris unchanged (visible iris/pupil pixels below the new lid identical to base); opening >= 17; liner, wing,
    lower-lash dark pixels present (>= 0.95 x base), liner measured at non-pupil columns."""
    L0, L1 = C.lum(can), C.lum(out)
    res = {}
    for cfg in eyes2.FRONT:
        x0, y0, x1, y1 = cfg['box']
        st, st0 = FM.eye_stats(out, cfg), FM.eye_stats(can, cfg)
        m1, _ = eyes2.eye_mask(out, cfg['box']); m0, _ = eyes2.eye_mask(can, cfg['box'])
        f0 = can.astype(int); iris0 = (f0[..., 2] > f0[..., 1] + 8) & (f0[..., 0] > f0[..., 1]) & (L0 < 170) & (L0 > 25)
        irisdisc = ndi.binary_fill_holes((iris0 | (L0 < 45)) & m0)
        vis = irisdisc & C.erode(m1, 1)                      # iris/pupil still visible under the new lid
        same = (out == can).all(-1)
        cl = np.zeros(same.shape, bool)
        if cfg.get('catchlight'):
            (qx0, qy0, qx1, qy1), _ = cfg['catchlight']; cl[qy0 - 2:qy1 + 8, qx0 - 2:qx1 + 2] = True
        iris_same = float((same & vis & ~cl).sum() / max((vis & ~cl).sum(), 1))
        cx = cfg['c'][0]
        cols = [x for x in range(int(cfg['lid_span'][0]), int(cfg['lid_span'][1]) + 1) if abs(x - cx) > 10]

        def liner_th(L, m):
            th = []
            for x in cols:
                ys = np.where(m[:, x])[0]
                if not len(ys):
                    continue
                y = ys.min() - 1; n_ = 0
                while y > y0 and L[y, x] < 80:
                    n_ += 1; y -= 1
                if n_:
                    th.append(n_)
            return float(np.mean(th))
        lt0, lt1 = liner_th(L0, m0), liner_th(L1, m1)
        # wing / outer liner: the box part beyond the lid span (+taper) is untouched by the lid step
        lower_box = (x0, int(cfg['c'][1]) + 12, x1, y1)
        lx0, ly0, lx1, ly1 = lower_box
        lash0 = int((L0[ly0:ly1, lx0:lx1] < 70).sum()); lash1 = int((L1[ly0:ly1, lx0:lx1] < 70).sum())
        res[cfg['name']] = dict(open_h=(st0['open_h'], st['open_h']), open_w=(st0['open_w'], st['open_w']),
                                iris_vis=((st0['iris_vis_w'], st0['iris_vis_h']), (st['iris_vis_w'], st['iris_vis_h'])),
                                visible_iris_px_identical=round(iris_same, 4),
                                liner_thickness_nonpupil=(round(lt0, 2), round(lt1, 2)), lower_lash_dark_px=(lash0, lash1))
    # wing: his left wing box (936..968, 330..360) dark px
    wb = (936, 330, 968, 360)
    w0 = int((L0[wb[1]:wb[3], wb[0]:wb[2]] < 60).sum()); w1 = int((L1[wb[1]:wb[3], wb[0]:wb[2]] < 60).sum())
    res['wing_his_left_dark_px'] = (w0, w1)
    ok = all(v['open_h'][1] >= 17 and v['visible_iris_px_identical'] >= 0.98 and
             v['liner_thickness_nonpupil'][1] >= 0.95 * v['liner_thickness_nonpupil'][0] and
             v['lower_lash_dark_px'][1] >= 0.95 * v['lower_lash_dark_px'][0]
             for k, v in res.items() if isinstance(v, dict)) and w1 >= 0.95 * w0
    return dict(value=res, limit='open_h >= 17; visible iris px identical >= 0.98; liner (non-pupil cols), lower lashes, '
                                 'wing dark px >= 0.95 x base', ok=ok)


def guard_12p(can, out):
    lb, ln = FM.lips_front(can), FM.lips_front(out)
    (xr, yr), (xl, yl) = ln['corners']
    diff = abs(yr - yl)
    ratio = ln['lower_lip_h_centre'] / max(ln['upper_lip_h_centre'], 1)
    # closed: no dark (L<50) run thicker than 2 px between the lips, x 822..862
    L = C.lum(out); L0 = C.lum(can)
    bites = disk_mask(L.shape, [(x, y) for x, y in h1.LAST.get('bites_new', [])] +
                      [(856.9, 469.0), (823.1, 471.7)], 7)
    def gap(Lx):
        mx = 0
        for x in range(822, 863):
            col = (Lx[448:468, x] < 50) & ~bites[448:468, x]
            run = 0
            for v in col:
                run = run + 1 if v else 0; mx = max(mx, run)
        return mx
    g0, g1 = gap(L0), gap(L)
    ok = diff <= 4 and ln['mouth_w'] <= 47 and ratio >= 1.1 and g1 <= max(2, g0)
    return dict(value=dict(corners_base=lb['corners'], corners_new=ln['corners'], corner_height_diff=diff,
                           mouth_w=(lb['mouth_w'], ln['mouth_w']), lower_over_upper=round(ratio, 2),
                           dark_gap_run_px=(g0, g1)),
                limit='corner diff <= 4; mouth <= 47; lower/upper >= 1.1; no dark gap (closed)', ok=ok)


def guard_13p(g):
    kept = g['13_face_blush_kept']['value']; nose = g['13_nose_share']['value']; ins = g['13_share_inside_cheekbone_ellipses']['value']
    ok = kept >= 0.18 and nose <= 0.06 and ins >= 0.50
    return dict(value=dict(face_redness_kept=kept, nose_share=nose, share_inside_cheekbone_ellipses=ins),
                limit='kept >= 0.18; nose <= 0.06; inside ellipses >= 0.50', ok=ok)


def hue_deg(rgb):
    hsv = cv2.cvtColor(np.uint8([[np.clip(np.rint(rgb), 0, 255)]]), cv2.COLOR_RGB2HSV_FULL)[0, 0].astype(float)
    return hsv[0] * 360 / 256.0


def guard_undereye(can, out):
    """Under-eye band (3..9 px below the lower lash line, skin only) vs the cheek 14..24 px below: mean hue within
    +-3 deg of the cheek, and band lightness not lower than base."""
    res = {}
    import blush
    ok = True
    for (bx0, bx1, yg, h) in blush.CFG['front']['bands']:
        rows = blush.lower_lid_rows(can, bx0, bx1, yg)
        band = np.zeros(can.shape[:2], bool); cheek = np.zeros(can.shape[:2], bool)
        for x, yb in rows.items():
            band[yb + 3:yb + 10, x] = True; cheek[yb + 14:yb + 25, x] = True
        sk = C.skinmask_wide(out) & C.skinmask_wide(can)
        sp = C.lum(can) < cv2.GaussianBlur(C.lum(can), (0, 0), 4) - 9
        band &= sk & ~C.dilate(sp, 1); cheek &= sk & ~C.dilate(sp, 1)
        bn, cn, b0 = out[band].mean(0), out[cheek].mean(0), can[band].mean(0)
        dh = (hue_deg(bn) - hue_deg(cn) + 180) % 360 - 180
        Ln, L0 = float(bn.mean()), float(b0.mean())
        okk = abs(dh) <= 3 and Ln >= L0
        ok &= okk
        res['x %d-%d' % (bx0, bx1)] = dict(band_rgb_new=[round(float(v), 1) for v in bn], cheek_rgb_new=[round(float(v), 1) for v in cn],
                                         hue_diff_deg=round(float(dh), 2), band_L_base=round(L0, 1), band_L_new=round(Ln, 1), ok=okk)
    return dict(value=res, limit='hue within +-3 deg of cheek; band lightness >= base', ok=bool(ok))


def guard_freckle_rims(can, out, box=(735, 380, 950, 455)):
    """No dark-ring / light-centre freckles: per freckle (base spot components, 2..40 px), the contrast
    L(ring 1-2 px outside) - L(centre) must not drop by more than 4 levels vs base (a drop = lighter centre or
    darker ring than before, relative to each other)."""
    x0, y0, x1, y1 = box
    L0 = C.lum(can).astype(np.float32); L1 = C.lum(out).astype(np.float32)
    sp = (L0 < cv2.GaussianBlur(L0, (0, 0), 4) - 9)
    reg = np.zeros(sp.shape, bool); reg[y0:y1, x0:x1] = True
    sk = C.skinmask_wide(can) | ((can[..., 0].astype(int) - can[..., 1]) > 30)
    sp &= reg & C.erode(sk | sp, 2)
    # not freckles: lash lines, liner, outlines, moles, hair, piercings (spots within 3 px of them are skipped)
    lines = L0 < 80
    labl, nl = ndi.label(lines)
    szl = ndi.sum(np.ones_like(L0), labl, range(1, nl + 1))
    bigl = np.isin(labl, np.where(szl > 30)[0] + 1) | (L0 < 60)
    near = C.dilate(bigl, 3)
    lab, n = ndi.label(sp)
    drops = []
    for i in range(1, n + 1):
        c = lab == i
        s = int(c.sum())
        if s < 2 or s > 40 or (c & near).any():
            continue
        ring = C.dilate(c, 2) & ~C.dilate(c, 0) & ~sp
        if ring.sum() < 4:
            continue
        k0 = L0[ring].mean() - L0[c].mean(); k1 = L1[ring].mean() - L1[c].mean()
        drops.append(float(k0 - k1))
    drops = np.array(drops)
    worst = float(drops.max()) if len(drops) else 0.0
    return dict(value=dict(freckles=int(len(drops)), worst_contrast_drop=round(worst, 2),
                           p95=round(float(np.percentile(drops, 95)), 2) if len(drops) else 0,
                           mean=round(float(drops.mean()), 2) if len(drops) else 0),
                limit='worst ring-minus-centre contrast change <= 4 levels lighter-centre', ok=worst <= 4.0)


H1_FEMME = ['1a_jaw_outward_px_rows_440_457', '1b_jaw_width_vs_base_at_equal_height_above_tip_max', '2_chin_v_angle_deg',
            '2_taper_w10_over_w40', '3_jaw_smoothness_d2', '4_flat_chin_base_px', '6_throat_edge_px',
            '6_adams_apple_zone_changed_px', '7_shoulder_width_y635', '8_neck_skin_w', '10_nose_outline_px_diff',
            '12_lower_over_upper_lip', '12_mouth_width', '12_lip_colour_rg_rel', '14_lower_face_small_dark_spots',
            '15_head_scale', '15_heads_tall', '15_face_over_shoulders', '16_hair_overlap', '16_crimson_hue_shift_deg',
            '16_black_fringe_lightness_shift', '17_tee_px_changed', '17_y_ge_1000_changed', '17_outside_declared_px',
            '17_protected_fly_box_changed']


def main(write=True):
    can, out, log = h1.build()
    fg = FG.run('front', out, can, [h1.FACE_BOX], lift=0, chin=0.0, k_iris=1.0)
    gb = FG.run('front', can, can, [h1.FACE_BOX], lift=0, chin=0.0, k_iris=1.0)
    G = {}
    for k in H1_FEMME:
        G['femme_' + k] = fg[k]
    G["9'_brow_lifted_not_thickened"] = guard_9p(can, out, log)
    G["11'_eyes"] = guard_11p(can, out)
    G["12'_smirk"] = guard_12p(can, out)
    G["13'_blush"] = guard_13p(fg)
    G['13b_under_eye_band'] = guard_undereye(can, out)
    G['13c_freckle_rims'] = guard_freckle_rims(can, out)
    x0, y0, x1, y1 = h1.FACE_BOX
    d = (out != can).any(-1)
    outside = d.copy(); outside[y0:y1, x0:x1] = False
    G['outside_face_mask_changed_px'] = dict(value=int(outside.sum()), limit=0, ok=int(outside.sum()) == 0)
    G['base_vs_base_selfcheck'] = dict(value={k: gb[k]['ok'] for k in H1_FEMME}, limit='all True',
                                       ok=all(gb[k]['ok'] for k in H1_FEMME))
    G['not_in_H1_set (replaced by primes, reported only)'] = {k: fg[k] for k in fg if isinstance(fg[k], dict) and 'ok' in fg[k] and k not in H1_FEMME}
    G['all_ok'] = all(v['ok'] for k, v in G.items() if isinstance(v, dict) and 'ok' in v)
    for k, v in G.items():
        if isinstance(v, dict) and 'ok' in v:
            print(('  ' if v['ok'] else '!!'), k, json.dumps(v['value'], default=str)[:220])
    print('ALL_OK', G['all_ok'], 'changed px', int(d.sum()), 'bbox', C.bbox(d))
    if not write:
        return can, out, G
    if not G['all_ok']:
        jdump(G, '/dev/shm/fire/H1_guards_FAILED.json')
        raise SystemExit('H1 guard failed')
    os.makedirs(OUT, exist_ok=True)
    C.save(out, OUT + '/front.png')
    C.save_any((d * 255).astype(np.uint8), OUT + '/diff_front.png')
    amp = np.clip(np.abs(out.astype(np.int16) - can.astype(np.int16)).max(-1) * 6, 0, 255).astype(np.uint8)
    C.save_any(amp[250:540, 660:1030], OUT + '/diff_front_x6_facecrop.png')
    jdump(log, OUT + '/build_log.json')
    jdump(fg, OUT + '/femme_guards.json')
    jdump(G, OUT + '/guards.json')
    # check sheets: base | H1
    def pair(box, sc):
        bx0, by0, bx1, by1 = box
        b = np.concatenate([can[by0:by1, bx0:bx1], np.full((by1 - by0, 4, 3), 255, np.uint8), out[by0:by1, bx0:bx1]], 1)
        return Image.fromarray(b).resize((int(b.shape[1] * sc), int(b.shape[0] * sc)), Image.LANCZOS)
    pair((560, 40, 1110, 660), 1).save(OUT + '/check_head_shoulders_1x_base_vs_H1.png')
    pair((690, 290, 1000, 505), 2).save(OUT + '/check_face_2x_base_vs_H1.png')
    pair((0, 0, C.W, C.H), 1 / 3).save(OUT + '/check_fullbody_third_base_vs_H1.png')
    pair((0, 0, C.W, C.H), 1 / 6).save(OUT + '/check_fullbody_sixth_base_vs_H1.png')
    print('written to', OUT)
    return can, out, G


if __name__ == '__main__':
    main(write='--dry' not in sys.argv)
