"""H3 = H2 + option E's light adult-femme cues, re-run by E's recipe on the H1 head (canon coordinates), never E's
pixels. Then posed with exactly H2's pose (same parameters, same segmentation)."""
import sys, os, json, numpy as np, cv2
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/fire/tools')
import base
import canon as C, paint as P, facecues as FC, eyes2, face_field, opt_E, h1
import femme_guards as FG, build_h1 as B1, build_h2 as B2, h2seg as S
from scipy import ndimage as ndi
from PIL import Image

OUT = base.FIRE + '/options/H3'
FP = dict(squash=round(0.88 / 0.90, 4), stretch=1.0, bow=1.5, peak=0.5, corner_l=0.0, corner_r=0.0, chin=0.0, taper=0.0,
          lip_back=0.0, chin_fwd=0.0)   # E's mouth field; H1's smirk numbers win (E's symmetric corner lift dropped).
# E's chin +4 / taper 2 (with the 4 px head lift) was tried and DROPPED: it broke guard 13' (cheekbone share 0.448 < 0.50,
# nose share 0.071 > 0.06; at half strength 0.473 / 0.060). With no chin step the head is not moved at all.
PE = dict(k=0.94, lid=0.0, corner=0.0, lower=0.0, spec_pull=0.5, darken=0.04, wing=3.0, contour=0.07, collar=0.5,
          lift=0, body_keep=0.60, body_gate=(32, 48))
BITES_H1 = [(857.8, 465.9, 4.5), (822.6, 470.0, 4.5)]   # H1's bites (already moved by the smirk)


def body_flush(a, keep, gate, log):
    """Shoulders and elbows: keep `keep` of the smooth redness, smooth-field method (freckles included in the apply
    mask, so no freckle rims)."""
    out = a.copy()
    f = a.astype(np.int32); R, G, B = f[..., 0], f[..., 1], f[..., 2]; L = C.lum(a)
    skinish = (R > 110) & (R - G > 8) & (R - B > 8)
    skin_closed = ndi.binary_closing(skinish, structure=C.disk(2) > 0) | skinish
    info = []
    for roi, pts in FC.BODY_BLUSH['front']:
        x0, y0, x1, y1 = roi
        region = np.zeros(L.shape, bool); region[y0:y1, x0:x1] = True
        lines = (L < 80) & region
        lab, n = ndi.label(lines); sz = ndi.sum(np.ones_like(L), lab, range(1, n + 1))
        big = np.isin(lab, np.where(sz > 30)[0] + 1)
        tee = C.dilate(~skin_closed & (L < 70) & region, 3)
        hl = C.dilate(L > 225, 2)
        excl = C.dilate(big, 1) | tee | hl
        yy2, xx2 = np.mgrid[y0:y1, x0:x1]
        dist = np.minimum.reduce([xx2 - x0, x1 - 1 - xx2, yy2 - y0, y1 - 1 - yy2]).astype(np.float32)
        ramp = np.zeros(L.shape, np.float32); ramp[y0:y1, x0:x1] = np.clip(dist / 10.0, 0, 1)
        apply = C.feather(region & skin_closed & ~excl, 0.8) * ramp
        spots = (L < cv2.GaussianBlur(L, (0, 0), 4) - 9) & region
        sense = region & skinish & ~C.dilate(spots, 1) & ~excl
        basec = P.sample(a, pts, r=2)
        out, _ = P.reduce_redness(out, roi, apply, sense, basec, 1 - keep, sigma=7, rg_lo=gate[0], rg_hi=gate[1])
        info.append(dict(roi=roi, px=int((apply > 0).sum())))
    log['body_flush'] = dict(keep=keep, gate=gate, boxes=info, method='smooth field, freckles inside the apply mask')
    return out


def keep_lid(a, h1img):
    """The upper lid/liner stays exactly H1's: the 0.94 iris rebuild opened 1 px bright slivers inside the dark lid
    where the old iris rim met it. Per eye, H1's lid bottom line is fitted (quadratic) from columns where the lid's dark
    run ends on eye-white, and every changed pixel on or above that line gets H1's value back."""
    L1 = h1img.astype(np.float32).mean(-1)
    out = a.copy(); n = 0
    changed = (a != h1img).any(-1)
    for cfg in eyes2.FRONT:
        x0, y0, x1, y1 = cfg['box']; cx = cfg['c'][0]
        pts = []
        for x in range(x0, x1):
            col = L1[y0:y1, x]; d = np.where(col < 40)[0]
            if not len(d): continue
            ys = d[0]; ye = ys
            while ye + 1 < len(col) and col[ye + 1] < 40: ye += 1
            if ye + 1 < len(col) and col[ye + 1] > 120 and ye - ys >= 2:
                pts.append((x, y0 + ye))
        pts = np.array(pts, float)
        pts = pts[np.abs(pts[:, 0] - cx) < 34]
        c = np.polyfit(pts[:, 0], pts[:, 1], 2)
        for x in range(int(cx) - 30, int(cx) + 31):
            yl = np.polyval(c, x)
            for y in range(y0, int(np.floor(yl + 0.5)) + 1):
                if changed[y, x]:
                    out[y, x] = h1img[y, x]; n += 1
    return out, n


def lid_shadow(a, h1img, depth=3, k=0.78):
    """The 0.94 iris leaves bright sclera slivers right under the lowered lid at the iris corners (white ticks).
    New sclera pixels (changed vs H1, light, low saturation) with liner (L<60) within `depth` px above get the lid
    shadow: multiplied by k (fading with distance from the liner)."""
    f = a.astype(np.float32); L = f.mean(-1); sat = f.max(-1) - f.min(-1)
    changed = (a != h1img).any(-1)
    out = f.copy(); n = 0
    for cfg in eyes2.FRONT:
        x0, y0, x1, y1 = cfg['box']
        for y in range(y0, y1):
            for x in range(x0, x1):
                if not changed[y, x] or L[y, x] < 170 or sat[y, x] > 40:
                    continue
                for dd in range(1, depth + 1):
                    if L[y - dd, x] < 60:
                        t = k + (1 - k) * (dd - 1) / depth
                        out[y, x] *= t; n += 1; break
    return np.clip(np.rint(out), 0, 255).astype(np.uint8), n


def head_cues(h1img, can):
    log = {'params': PE, 'face_params': FP}
    a = h1img.copy()
    eyes = []
    a = eyes2.front(a, PE['k'], PE['lid'], PE['corner'], PE['lower'], PE['spec_pull'], PE['darken'], PE['wing'], eyes)
    log['eyes'] = eyes
    a, nr = keep_lid(a, h1img); log['lid_px_restored_from_H1'] = nr
    a, nt = lid_shadow(a, h1img); log['lid_shadow_px'] = nt
    a = opt_E.contour(a, can, 'front', PE['contour'])
    a = body_flush(a, PE['body_keep'], PE['body_gate'], log)
    # mouth field (squash to E's 0.88, cupid's bow) applied in place; bites re-stamped round at their moved centres
    F = face_field.front(FP)
    w = F.apply(a.astype(np.float32), cv2.INTER_CUBIC)
    for (cx, cy, r) in BITES_H1:
        fx, fy = F.fwd(np.array([cx]), np.array([cy])); dx, dy = float(fx[0]) - cx, float(fy[0]) - cy
        R = int(r) + 4; X0, Y0 = int(cx) - R, int(cy) - R
        src = a[Y0:Y0 + 2 * R + 1, X0:X0 + 2 * R + 1].astype(np.float32)
        yy, xx = np.mgrid[0:2 * R + 1, 0:2 * R + 1].astype(np.float32)
        al = np.clip((r + 0.75 - np.sqrt((xx + X0 - cx) ** 2 + (yy + Y0 - cy) ** 2)) / 1.5, 0, 1).astype(np.float32)
        M = np.float32([[1, 0, dx], [0, 1, dy]])
        ws = cv2.warpAffine(src, M, (2 * R + 1, 2 * R + 1), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        wa = cv2.warpAffine(al, M, (2 * R + 1, 2 * R + 1), flags=cv2.INTER_LINEAR)[..., None]
        w[Y0:Y0 + 2 * R + 1, X0:X0 + 2 * R + 1] = w[Y0:Y0 + 2 * R + 1, X0:X0 + 2 * R + 1] * (1 - wa) + ws * wa
        log.setdefault('bites_moved', []).append((round(dx, 2), round(dy, 2)))
    out = np.clip(np.rint(w), 0, 255).astype(np.uint8)
    log['head'] = 'not moved (no chin step); head scale 1.00'
    out, bow = opt_E.bow_line(out, 0.35, PE['lift']); log['bow_line_ctrl'] = bow
    out, cb = opt_E.collarbones(out, can, 'front', PE['collar']); log['collarbone_strokes'] = cb
    return out, log


if __name__ == '__main__':
    can = base.load_base('front'); h1img = S.load(S.H1)
    src, log = head_cues(h1img, can)
    os.makedirs(OUT, exist_ok=True)
    B2.save(src, '/dev/shm/fire/H3_src.png')
    # ---- face/femme guards on the canon-coordinate head (E's limits) ----
    fg = FG.run('front', src, can, opt_E.declared('front'), lift=0, chin=0.0, k_iris=PE['k'])
    ff = src
    G = {}
    for k in ['1a_jaw_outward_px_rows_440_457', '1b_jaw_width_vs_base_at_equal_height_above_tip_max', '2_chin_v_angle_deg',
              '2_taper_w10_over_w40', '3_jaw_smoothness_d2', '4_flat_chin_base_px', '6_throat_edge_px',
              '6_adams_apple_zone_changed_px', '8_neck_skin_w', '10_nose_outline_px_diff', '11_iris_scale', '11_eye_opening_h',
              '12_lower_over_upper_lip', '12_mouth_width', '12_lip_colour_rg_rel', '14_lower_face_small_dark_spots',
              '15_head_scale', '16_hair_overlap', '16_crimson_hue_shift_deg', '16_black_fringe_lightness_shift',
              '13_face_blush_kept', '13_nose_share', '13_share_inside_cheekbone_ellipses']:
        if k in fg: G['femme_' + k] = fg[k]
    G["12'_smirk"] = B1.guard_12p(can, ff)
    G["13'_blush"] = B1.guard_13p(fg)
    G['13b_under_eye_band'] = B1.guard_undereye(can, ff)
    G['13c_freckle_rims_face'] = B1.guard_freckle_rims(can, ff)
    G['13d_freckle_rims_shoulders'] = dict(B1.guard_freckle_rims(can, src, box=(612, 545, 1070, 652)))
    G['13e_freckle_rims_elbows'] = {'his right': B1.guard_freckle_rims(can, src, box=(460, 810, 612, 988)),
                                    'his left': B1.guard_freckle_rims(can, src, box=(1065, 820, 1216, 982))}
    G['13e_freckle_rims_elbows']['ok'] = all(v['ok'] for v in G['13e_freckle_rims_elbows'].values() if isinstance(v, dict))
    G['13e_freckle_rims_elbows']['value'] = {k: v['value'] for k, v in G['13e_freckle_rims_elbows'].items() if isinstance(v, dict)}
    G['reported_only'] = {k: fg[k] for k in fg if isinstance(fg[k], dict) and 'ok' in fg[k] and 'femme_' + k not in G}
    for k, v in G.items():
        if isinstance(v, dict) and 'ok' in v:
            v['ok'] = bool(v['ok']); print(('  ' if v['ok'] else '!!'), k, json.dumps(v['value'], default=str)[:200])
    # ---- pose (H2 parameters) ----
    res, plog, aux = B2.build(src, src)
    g2 = B2.guards(res, src, can, aux, src)
    for k, v in g2.items():
        if isinstance(v, dict): G['H2_' + k] = v
    G['all_ok'] = all(v['ok'] for k, v in G.items() if isinstance(v, dict) and 'ok' in v)
    print('H2 body guards:', {k: v['ok'] for k, v in g2.items() if isinstance(v, dict)})
    print('ALL_OK', G['all_ok'])
    B2.save(res, OUT + '/front.png')
    h2 = S.load(base.FIRE + '/options/H2/front.png')
    d = (res != h2).any(-1); B2.save((d * 255).astype(np.uint8), OUT + '/diff_front_vs_H2.png')
    amp = np.clip(np.abs(res.astype(np.int16) - h2.astype(np.int16)).max(-1) * 6, 0, 255).astype(np.uint8)
    B2.save(amp[200:1100, 380:1300], OUT + '/diff_front_vs_H2_x6_crop.png')
    log['pose'] = plog; log['changed_px_vs_H2'] = int(d.sum()); ys, xs = np.where(d)
    log['changed_bbox_vs_H2'] = (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())) if len(xs) else None
    B2.jdump(log, OUT + '/build_log.json'); B2.jdump(G, OUT + '/guards.json'); B2.jdump(fg, OUT + '/femme_guards.json')
    print(json.dumps(B2.sheets(res, can, 'H3', OUT, 'base_vs_H3')))
    print(json.dumps(B2.sheets(res, h2, 'H3', OUT, 'H2_vs_H3')))
