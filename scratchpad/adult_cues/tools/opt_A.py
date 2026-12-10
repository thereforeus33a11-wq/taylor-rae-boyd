"""Option A: body and neck cues, face untouched (blush to 50%).
Front + his left. Pixel work only: canon pixels everywhere except the declared boxes."""
import sys, json, numpy as np, cv2
from scipy import ndimage as ndi
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/adult_cues/tools')
import canon as C, paint as P, blush, guards, warp

OUT = C.BASE + '/options/A'
BOXES = {
 'front': [(700, 378, 960, 460),            # face blush
           (766, 530, 1010, 600),           # Adam's apple, tendons, collarbones, notch
           (221, 1030, 470, 1295), (1200, 1030, 1458, 1295),   # hands + forearm tendons
           (680, 855, 1000, 996)],          # midriff (stops above y 1000)
 'hisleft': [(660, 325, 820, 485),          # face blush
             (790, 525, 900, 585),          # Adam's apple bump, tendon, collarbone
             (840, 1370, 985, 1465),        # finger creases
             (655, 870, 805, 996)],         # midriff
}


def snap(can, pts, r=3):
    """Move each control point to the darkest locally-dark pixel within r px (to sit on the canon's own line)."""
    L = C.lum(can); hp = cv2.GaussianBlur(L, (0, 0), 3) - L
    out = []
    for (x, y) in pts:
        x, y = int(round(x)), int(round(y))
        win = hp[y - r:y + r + 1, x - r:x + r + 1]
        j, i = np.unravel_index(np.argmax(win), win.shape)
        out.append((x - r + i, y - r + j) if win.max() > 6 else (x, y))
    return out


def offset(pts, dx, dy):
    return [(x + dx, y + dy) for (x, y) in pts]


def ctx(can):
    sk = C.erode(C.skinmask_wide(can), 1).astype(np.float32)
    L = C.lum(can)
    lit = np.clip((L - 150) / 40.0, 0, 1)
    return sk, L, lit


# ---------------------------------------------------------------- front
def neck_front(img, can, log):
    sk, L, lit = ctx(can)
    hl = (255, 238, 232)
    # --- tendons (sternocleidomastoid): extend the canon's two short V lines up to the choker
    tl = [(816, 545), (821, 555)] + snap(can, [(827, 567), (831, 575), (835, 583)])
    tr = [(878, 539), (874, 548)] + snap(can, [(870, 553), (866, 566), (862, 577), (860, 582)])
    for pts, side in [(tl, -1), (tr, +1)]:
        A = P.stroke(pts, 1.6, taper=(0.5, 0.15), wmin=0.2) * sk
        img = P.warm_line(img, A * (0.45 + 0.55 * lit), 0.92)
        H = P.soft(P.stroke(offset(pts, side * 3.2, 0), 2.6, taper=(0.4, 0.3)), 1.0) * sk * lit
        img = P.screen(img, H, hl, 0.45)
    log['tendons'] = {'his right': tl, 'his left': tr}
    # --- Adam's apple: a small bump under the choker. Its upper-right catches light, so the neck's cast-shadow
    #     edge bends around it; a short warm contour marks its lower-left side, with a small highlight on top.
    cx, cy, rx, ry = 853.0, 545.0, 6.0, 5.0
    yy, xx = np.mgrid[0:C.H, 0:C.W]
    ell = (((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1).astype(np.float32)
    E = P.soft(ell, 1.4) * sk
    shadowed = np.clip((165 - L) / 30.0, 0, 1)
    lit_col = P.sample(can, [(872, 548), (868, 545)], r=1)
    # the bump's upper-right half pushes out of the cast shadow
    side = np.clip(((xx - cx) * 0.6 - (yy - cy) * 0.8) / 4.0 + 0.6, 0, 1)
    img = P.toward(img, E * shadowed * side, lit_col, 0.55)
    # contour along its lower-left edge (shadow side) and a soft shadow under it
    U = P.stroke([(847.5, 548.5), (851, 551.3), (855.5, 551.2), (859, 548.5)], 1.25, taper=(0.5, 0.5), wmin=0.2) * sk
    img = P.warm_line(img, U, 1.0)
    S = P.soft(P.stroke([(845, 551), (851, 555.5), (858, 552)], 3.5, taper=(0.3, 0.3)), 1.5) * sk
    img = P.warm_shadow(img, S, 0.30)
    Hb = P.soft(P.stroke([(851, 541), (856, 542.2)], 2.4, taper=(0.4, 0.4)), 0.9) * sk
    img = P.screen(img, Hb, hl, 0.35)
    log['adams_apple'] = {'centre': (cx, cy), 'size': '15x13 lit bump + contour'}
    # --- collarbones: follow the canon's faint lines (snapped), 25% darker + highlight above + shadow below
    right = snap(can, [(866, 576), (877, 572), (888, 570), (902, 568), (918, 566)]) + [(930, 565)] + \
        snap(can, [(954, 562), (962, 559), (970, 556)]) + [(982, 554), (992, 553)]
    left = snap(can, [(830, 580), (824, 576), (816, 572), (806, 570)]) + [(795, 569), (784, 569), (776, 570)]
    right = [(861, 581)] + right
    left = [(836, 584)] + left
    for pts in (right, left):
        A = P.stroke(pts, 1.7, taper=(0.15, 0.45), wmin=0.25) * sk
        img = P.warm_line(img, A, 1.04)
        H = P.soft(P.stroke(offset(pts, 0, -3.2), 2.6, taper=(0.2, 0.5)), 1.1) * sk * lit
        img = P.screen(img, H, hl, 0.40)
        S = P.soft(P.stroke(offset(pts, 0, 4.0), 5.5, taper=(0.2, 0.5)), 2.0) * sk
        img = P.warm_shadow(img, S, 0.32)
    # notch shadow at the base of the throat
    N = P.soft(P.stroke([(841, 586), (848, 588), (856, 586)], 5.0, taper=(0.3, 0.3)), 2.0) * sk
    img = P.warm_shadow(img, N, 0.28)
    log['collarbones'] = {'his left': right, 'his right (inner half)': left}
    return img


def fingers(can, box, min_px=300):
    x0, y0, x1, y1 = box
    sk = C.skinmask(can)
    m = np.zeros(sk.shape, bool); m[y0:y1, x0:x1] = sk[y0:y1, x0:x1]
    m = C.erode(m, 1)
    lab, n = ndi.label(m)
    out = []
    for i in range(1, n + 1):
        ys, xs = np.where(lab == i)
        if len(ys) < min_px:
            continue
        pts = np.stack([xs, ys], 1).astype(float); c = pts.mean(0)
        u, s, vt = np.linalg.svd(pts - c, full_matrices=False); d = vt[0]
        t = (pts - c) @ d
        out.append(dict(mask=C.dilate(lab == i, 1) & sk, c=c, d=d, tmin=t.min(), tmax=t.max(), n=len(ys)))
    return out


def width_at(mask, p, nrm, maxw=14):
    """Extent of mask along +/- nrm through p."""
    ext = []
    for sgn in (1, -1):
        k = 0
        while k < maxw:
            q = p + sgn * nrm * (k + 1)
            if not mask[int(round(q[1])), int(round(q[0]))]:
                break
            k += 1
        ext.append(k)
    return ext


def hand_cues(img, can, box, glove_end, arm_skin, log, key, creases=(0.36, 0.68), bulge=True, tip_pink=0.4):
    """glove_end: 'min' or 'max' along the PCA axis = the end of each finger that meets the glove."""
    sk, L, lit = ctx(can)
    fs = fingers(can, box)
    rec = []
    bul_c, bul_n = [], []
    for f in fs:
        d = f['d']; c = f['c']
        base = c + d * f['tmin']; tip = c + d * f['tmax']
        if np.hypot(*(base - glove_ref[key])) > np.hypot(*(tip - glove_ref[key])):
            base, tip = tip, base
        ax = (tip - base) / np.hypot(*(tip - base)); nrm = np.array([-ax[1], ax[0]])
        Lf = np.hypot(*(tip - base))
        thumb = f['n'] > 0 and abs(ax[0]) > 0.9          # the thumbs point sideways
        cr = (0.5,) if thumb else creases
        for t in cr:
            p = base + ax * (t * Lf)
            e1, e2 = width_at(f['mask'], p, nrm)
            a1 = p + nrm * max(e1 - 1.2, 1); a2 = p - nrm * max(e2 - 1.2, 1)
            mid = p + ax * 1.0            # palm-side creases bow slightly toward the fingertip
            A = P.stroke([tuple(a1), tuple(mid), tuple(a2)], 1.15, taper=(0.35, 0.35), wmin=0.3) * f['mask']
            img = P.warm_line(img, A, 0.67)
            H = P.soft(P.stroke([tuple(a1 - ax * 1.6), tuple(mid - ax * 1.6), tuple(a2 - ax * 1.6)], 1.6, taper=(0.4, 0.4)), 0.7) * f['mask']
            img = P.screen(img, H, (255, 236, 230), 0.22)
            if bulge and not thumb:
                for sgn, e in ((1, e1), (-1, e2)):
                    bul_c.append(tuple(p + sgn * nrm * (e + 1.0))); bul_n.append(tuple(sgn * nrm))
            rec.append({'finger_centre': [round(float(v), 1) for v in c], 'crease_at': [round(float(v), 1) for v in p], 'thumb': bool(thumb)})
        # fingertip pink cut: remove part of the redness above the arm skin colour on the distal part
        if tip_pink:
            fm = f['mask']
            ys, xs = np.where(fm)
            tt = ((np.stack([xs, ys], 1) - base) @ ax) / Lf
            ramp = np.zeros(fm.shape, np.float32)
            ramp[ys, xs] = np.clip((tt - 0.35) / 0.3, 0, 1)
            fx0, fy0, fx1, fy1 = C.bbox(fm)
            roi = (fx0 - 2, fy0 - 2, fx1 + 2, fy1 + 2)
            img, _ = P.reduce_redness(img, roi, ramp, fm & (L > 120), arm_skin, tip_pink, sigma=4, rg_lo=arm_skin[0] - arm_skin[1] + 4, rg_hi=arm_skin[0] - arm_skin[1] + 14)
    if bul_c:
        x0, y0, x1, y1 = box
        dx, dy = warp.bulge_field(box, bul_c, bul_n, amp=1.0, s_along=3.0, s_across=1.8)
        img = warp.remap_roi(img, box, dx, dy)
    log[key] = rec
    return img


glove_ref = {'front_r': np.array([330, 1160]), 'front_l': np.array([1340, 1160]), 'hisleft': np.array([905, 1300])}


def forearm_tendons(img, can, lines, log, key):
    sk, L, lit = ctx(can)
    sk3 = C.erode(C.skinmask(can), 3).astype(np.float32)
    for pts in lines:
        A = P.soft(P.stroke(pts, 1.4, taper=(0.5, 0.25), wmin=0.2), 0.5) * sk3
        img = P.warm_line(img, A, 0.50)
        H = P.soft(P.stroke(offset(pts, 2.6, -0.8), 2.2, taper=(0.5, 0.3)), 0.9) * sk3 * lit
        img = P.screen(img, H, (255, 238, 232), 0.22)
    log[key] = lines
    return img


def midriff_front(img, can, log):
    sk, L, lit = ctx(can)
    sk2 = C.erode(C.skinmask(can), 2).astype(np.float32)
    keep = np.ones(sk.shape, np.float32); keep[996:] = 0          # never below y 996
    sk2 *= keep; sk *= keep
    # midline 20% stronger, continued faintly toward the navel
    ml = snap(can, [(842, 864), (842, 876), (842, 888)]) + [(842, 902), (842.5, 918), (842, 934), (841, 946)]
    A = P.stroke(ml, 1.5, taper=(0.15, 0.55), wmin=0.15) * sk2
    img = P.warm_line(img, A, 0.67)
    # faint upper-ab segment lines either side of the midline
    for y in (905, 950):
        for side in (-1, 1):
            xs = [842 + side * 8, 842 + side * 19, 842 + side * 29]
            pts = [(xs[0], y + 1), (xs[1], y), (xs[2], y + 3)]
            A = P.soft(P.stroke(pts, 1.4, taper=(0.5, 0.5), wmin=0.2), 0.6) * sk2
            img = P.warm_shadow(img, A, 0.40)
            H = P.soft(P.stroke(offset(pts, 0, -2.5), 2.0, taper=(0.5, 0.5)), 0.9) * sk2 * lit
            img = P.screen(img, H, (255, 238, 232), 0.18)
    # oblique edges down the flanks: a thin line about 12 px inside the body outline plus a soft shadow outside it
    skin_full = C.skinmask(can)
    flank = {}
    for side in (-1, 1):
        pts = []
        for y in range(888, 994, 13):
            xs = np.where(skin_full[y, 650:1050])[0] + 650
            edge = xs.min() if side < 0 else xs.max()
            pts.append((edge - side * 13, y))
        flank[side] = pts
        A = P.soft(P.stroke(pts, 1.5, taper=(0.4, 0.3), wmin=0.2), 0.5) * sk2
        img = P.warm_line(img, A, 0.58)
        S = P.soft(P.stroke(offset(pts, side * 4, 0), 5, taper=(0.4, 0.3)), 2.2) * sk2
        img = P.warm_shadow(img, S, 0.28)
        H = P.soft(P.stroke(offset(pts, -side * 3, 0), 2.4, taper=(0.4, 0.4)), 1.0) * sk2 * lit
        img = P.screen(img, H, (255, 238, 232), 0.18)
    # short hip lines (iliac crest), starting by the flanks and ending at y 994
    hips = {}
    for side in (-1, 1):
        fx = flank[side][-4][0]
        pts = [(fx + side * 1, 952), (fx - side * 6, 970), (fx - side * 13, 992)]
        hips[side] = pts
        A = P.soft(P.stroke(pts, 1.4, taper=(0.3, 0.6), wmin=0.15), 0.5) * sk2
        img = P.warm_line(img, A, 0.50)
    log['midriff'] = {'midline': ml, 'flank_lines': {str(k): v for k, v in flank.items()}, 'hip_lines': {str(k): v for k, v in hips.items()}}
    return img


def build_front(log):
    can = C.load_canon('front')
    img, info = blush.reduce(can, 'front', 0.5)
    log['blush'] = {'frac_removed': 0.5, 'base_skin': info['base']}
    img = neck_front(img, can, log)
    sk, L, lit = ctx(can)
    arm = P.sample(can, [(430, 1050), (440, 1040), (1240, 1050), (1232, 1040)], r=2, mask=C.skinmask(can))
    log['arm_skin'] = [round(float(v), 1) for v in arm]
    img = hand_cues(img, can, (221, 1100, 410, 1295), None, arm, log, 'front_r')
    img = hand_cues(img, can, (1258, 1100, 1458, 1295), None, arm, log, 'front_l')
    # forearm tendons just above the glove cuffs (inner forearm), parallel to the forearm axis
    img = forearm_tendons(img, can, [[(437, 1040), (424, 1062), (413, 1084)], [(447, 1046), (436, 1066), (427, 1084)]], log, 'forearm_r')
    img = forearm_tendons(img, can, [[(1232, 1040), (1244, 1062), (1256, 1084)], [(1222, 1046), (1233, 1066), (1243, 1084)]], log, 'forearm_l')
    img = midriff_front(img, can, log)
    return can, img


# ---------------------------------------------------------------- his left (profile)
def neck_hisleft(img, can, log):
    sk, L, lit = ctx(can)
    hl = (255, 238, 232)
    # Adam's apple: a 4-5 px bump on the throat outline just below the front of the choker
    line_col = P.sample(can, [(800, 505), (800, 508)], r=0)      # the canon throat outline (dark brown), above the choker
    skin_col = P.sample(can, [(848, 545), (852, 548)], r=1)
    bump = [(805.5, 539), (802.5, 543), (800.5, 547.5), (801.5, 552), (805, 557)]
    # fill the bump with throat skin, then re-draw the outline on its new edge
    fill = np.zeros(sk.shape, np.uint8)
    poly = np.array([(806, 539), (802, 543), (800, 547.5), (801, 552), (806, 557)], np.float32)
    big = np.zeros((sk.shape[0] * 4, sk.shape[1] * 4), np.uint8)
    cv2.fillPoly(big[530 * 4:566 * 4, 780 * 4:820 * 4], [((poly - [780, 530]) * 4).astype(np.int32)], 255, lineType=cv2.LINE_AA)
    Fm = cv2.resize(big[530 * 4:566 * 4, 780 * 4:820 * 4].astype(np.float32) / 255, (40, 36), interpolation=cv2.INTER_AREA)
    Fa = np.zeros(sk.shape, np.float32); Fa[530:566, 780:820] = Fm
    strand = (C.lum(can) < 255) & ((can[..., 0].astype(int) - can[..., 1] > 60) | (C.lum(can) > 215))
    Fa *= ~C.dilate(strand & (np.arange(C.W)[None, :] > 806), 0)
    img = P.toward(img, Fa, skin_col, 1.0)
    O = P.stroke(bump, 2.0, taper=(0.2, 0.2), wmin=0.5)
    O[:, 807:] = 0
    img = P.toward(img, O, line_col, 0.85)
    # light rim outside the bump, like the canon's cut-out halo
    R = P.soft(P.stroke(offset(bump, -2.2, 0), 1.6, taper=(0.3, 0.3)), 0.6)
    R[:, 804:] = 0
    img = P.toward(img, R, (196, 186, 184), 0.6)
    # shading on the bump
    Hb = P.soft(P.stroke([(806, 543), (808, 547)], 1.6), 0.6) * sk
    img = P.screen(img, Hb, hl, 0.25)
    log['adams_apple'] = {'bump_outline': bump}
    # tendon (sternocleidomastoid): along the edge of the canon's shadow wedge, choker to the base of the throat
    td = [(851, 534), (841, 545), (832, 556), (825, 566)]
    A = P.soft(P.stroke(td, 1.4, taper=(0.5, 0.35), wmin=0.2), 0.5) * sk
    img = P.warm_line(img, A, 0.55)
    S = P.soft(P.stroke(offset(td, -2.0, -0.5), 3.5, taper=(0.5, 0.3)), 1.3) * sk
    img = P.warm_shadow(img, S, 0.30)
    H = P.soft(P.stroke(offset(td, 3.0, 1.5), 2.6, taper=(0.4, 0.3)), 1.0) * sk * lit
    img = P.screen(img, H, hl, 0.35)
    # collarbone: strengthen the canon's faint line between the strand and the shoulder
    cb = snap(can, [(822, 569), (832, 566), (842, 563), (852, 560)]) + [(860, 557)]
    A = P.stroke(cb, 1.7, taper=(0.3, 0.45), wmin=0.25) * sk
    img = P.warm_line(img, A, 1.04)
    H = P.soft(P.stroke(offset(cb, 0, -3.0), 2.4, taper=(0.3, 0.5)), 1.0) * sk * lit
    img = P.screen(img, H, hl, 0.35)
    S = P.soft(P.stroke(offset(cb, 0, 3.8), 5, taper=(0.3, 0.5)), 1.8) * sk
    img = P.warm_shadow(img, S, 0.32)
    log['tendon'] = td; log['collarbone'] = cb
    return img


def midriff_hisleft(img, can, log):
    sk, L, lit = ctx(can)
    sk2 = C.erode(C.skinmask(can), 2).astype(np.float32); sk2[996:] = 0
    # oblique edge from the lower ribs to the hip, plus a soft ribcage-to-hip shadow behind it
    ob = [(712, 888), (708, 912), (707, 938), (710, 962), (716, 990)]
    A = P.soft(P.stroke(ob, 1.5, taper=(0.4, 0.4), wmin=0.2), 0.5) * sk2
    img = P.warm_line(img, A, 0.54)
    S = P.soft(P.stroke(offset(ob, 5, 0), 6, taper=(0.4, 0.3)), 2.5) * sk2
    img = P.warm_shadow(img, S, 0.28)
    H = P.soft(P.stroke(offset(ob, -3, 0), 2.4, taper=(0.4, 0.4)), 1.0) * sk2 * lit
    img = P.screen(img, H, (255, 238, 232), 0.18)
    # lower rib edge hint
    rb = [(716, 896), (730, 905), (746, 912)]
    A = P.soft(P.stroke(rb, 1.3, taper=(0.5, 0.6), wmin=0.2), 0.5) * sk2
    img = P.warm_shadow(img, A, 0.36)
    log['midriff'] = {'oblique': ob, 'rib_edge': rb}
    return img


def build_hisleft(log):
    can = C.load_canon('hisleft')
    img, info = blush.reduce(can, 'hisleft', 0.5)
    log['blush'] = {'frac_removed': 0.5, 'base_skin': info['base']}
    img = neck_hisleft(img, can, log)
    arm = P.sample(can, [(905, 1190), (900, 1180)], r=2, mask=C.skinmask(can))
    log['arm_skin'] = [round(float(v), 1) for v in arm]
    img = hand_cues(img, can, (840, 1375, 985, 1465), None, arm, log, 'hisleft', creases=(0.45,), bulge=False)
    img = midriff_hisleft(img, can, log)
    return can, img


if __name__ == '__main__':
    report = {}
    for view, fn in [('front', build_front), ('hisleft', build_hisleft)]:
        log = {}
        can, img = fn(log)
        rep = guards.check(view, img, BOXES[view], diff_path=OUT + '/diff_%s.png' % view, canon_arr=can)
        C.save(img, OUT + '/%s.png' % view)
        report[view] = {'guards': rep, 'log': log}
        print(view, json.dumps(rep))
    json.dump(report, open(OUT + '/build_log.json', 'w'), indent=1, default=lambda o: o.tolist() if hasattr(o, 'tolist') else float(o))
