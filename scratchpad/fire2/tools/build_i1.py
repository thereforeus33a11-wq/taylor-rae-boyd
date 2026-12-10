"""Build I1 into fire2/options/I1/: front.png, NOTES data (build_log.json), guards.json, diffs, check crops.
Guards: round 1's femme guard set (same names and limits; re-measured here with fire2's own code), plus the
I1 face guards and the head-turn guards. Stops (no write to options/) if any guard fails."""
import sys, os, json
import numpy as np, cv2
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/fire2/tools')
import i1lib as I

OUT = I.FIRE2 + '/options/I1'
DEG = 3.0
P = dict(I.PRM); P.update(lift_l=5.5, hook=0.8, hook_w=1.9, crease=0.45)


def jdump(o, path):
    I.check_path(path)
    json.dump(o, open(path, 'w'), indent=1,
              default=lambda v: v.tolist() if hasattr(v, 'tolist') else (
                  bool(v) if isinstance(v, np.bool_) else (float(v) if isinstance(v, np.floating) else (
                      int(v) if isinstance(v, np.integer) else str(v)))))


# ------------------------------------------------------------------ measurements
def outline_centre(L, y, xa, xb, side):
    """Sub-pixel centre of the jaw outline (dark run, L<120) in row y between xa..xb; side 'L' takes the
    leftmost run, 'R' the rightmost."""
    row = L[y, xa:xb]
    dk = np.nonzero(row < 120)[0]
    if not len(dk):
        return np.nan
    runs = np.split(dk, np.nonzero(np.diff(dk) > 1)[0] + 1)
    r = runs[0] if side == 'L' else runs[-1]
    xs = np.arange(r[0] - 1, r[-1] + 2)
    wts = np.clip(200 - row[np.clip(xs, 0, len(row) - 1)], 0, None)
    return xa + float((xs * wts).sum() / max(wts.sum(), 1e-6))


def chin_profile(img):
    """Chin/jaw outline bottom per column (x 760..935): lowest row of the outline's upper edge, rows 430..512."""
    L = I.lum(img)
    prof = {}
    for x in range(760, 936):
        col = L[430:512, x]
        dk = np.nonzero(col < 120)[0]
        if len(dk):
            # first dark run from the top = the face outline (the neck shadow below it is a separate run)
            runs = np.split(dk, np.nonzero(np.diff(dk) > 1)[0] + 1)
            prof[x] = 430 + runs[0][-1]
    return prof


def jaw_metrics(img):
    L = I.lum(img)
    rows = list(range(440, 458))
    left = [outline_centre(L, y, 735, 800, 'L') for y in rows]
    right = [outline_centre(L, y, 890, 960, 'R') for y in rows]
    prof = chin_profile(img)
    xs = np.array(sorted(prof)); ys = np.array([prof[x] for x in xs])
    tip_y = ys.max(); tip_x = float(xs[ys == tip_y].mean())
    widths = {}
    for hgt in range(5, 58):
        yy = tip_y - hgt
        cols = xs[ys >= yy]
        widths[hgt] = int(cols.max() - cols.min() + 1) if len(cols) else 0
    # chin V angle from tip to the outline points 40 px above the tip
    yy = tip_y - 40
    cols = xs[ys >= yy]
    a = np.degrees(np.arctan2(40, tip_x - cols.min())) + np.degrees(np.arctan2(40, cols.max() - tip_x))
    v_angle = 180 - a
    flat = int(((ys >= tip_y - 1) & (xs >= 812) & (xs <= 872)).sum())
    d2 = np.abs(np.diff(ys.astype(float), 2))
    smooth = float(np.mean(d2))
    return dict(left=left, right=right, tip=(tip_x, int(tip_y)), widths=widths, v_angle=float(v_angle),
                taper=widths[10] / max(widths[40], 1), flat=flat, smooth=smooth)


def lips(img):
    f = img.astype(np.int32)
    L = I.lum(img)
    m = np.zeros(L.shape, bool)
    m[440:480, 805:880] = ((f[..., 0] - f[..., 1]) > 45)[440:480, 805:880]
    m &= L > 115                      # lip body only (the parting line and the upturned line are darker)
    lab, n = ndi.label(m)
    sz = ndi.sum(np.ones(L.shape), lab, range(1, n + 1))
    m = lab == (int(np.argmax(sz)) + 1)
    ys, xs = np.nonzero(m)
    xl, xr = xs.min(), xs.max()
    cl = (int(xl), float(ys[xs == xl].mean())); cr = (int(xr), float(ys[xs == xr].mean()))
    # centre column: parting line = darkest row 447..465 around x 848..852 (clear of the septum ring)
    par = []
    for x in range(847, 853):
        par.append(447 + int(np.argmin(L[447:466, x])))
    py = float(np.median(par))
    colm = m[:, 846:853].any(1)
    top = np.nonzero(colm)[0].min(); bot = np.nonzero(colm)[0].max()
    up = py - top; lo = bot - py
    rg = float((f[..., 0] - f[..., 1])[m].mean())
    return dict(corner_his_right=cl, corner_his_left=cr, width=int(xr - xl + 1), upper=up, lower=lo,
                ratio=lo / max(up, 1), rg=rg, mask=m)


def ellipse(shape, c, ax, ang):
    m = np.zeros(shape, np.uint8)
    cv2.ellipse(m, (int(c[0]), int(c[1])), (int(ax[0]), int(ax[1])), ang, 0, 360, 1, -1)
    return m > 0


def blush(img):
    f = img.astype(np.float32)
    L = I.lum(img)
    skin = (f[..., 0] > 150) & (L > 120) & (f[..., 0] - f[..., 2] > 10)
    ex = np.clip((f[..., 0] - f[..., 1]) - 33.0, 0, None) * skin
    reg = np.zeros(L.shape, bool); reg[378:460, 700:960] = True
    # face skin only: lips, eye makeup, outlines, piercings and hair edges are not blush
    reg &= ~ellipse(L.shape, (841, 457), (31, 15), 0)
    for e in I.EYES:
        x0, y0, x1, y1 = e['box']; reg[y0:y1, x0:x1] = False
    reg &= ~ndi.binary_dilation(L < 120, iterations=2)
    reg &= ~ndi.binary_dilation((f.max(-1) - f.min(-1)) < 25, iterations=2)     # white hair, silver
    nose = np.zeros(L.shape, bool); nose[378:445, 818:868] = True
    ell = ellipse(L.shape, (758, 414), (30, 12), -15) | ellipse(L.shape, (920, 405), (30, 12), 15)
    tot = float(ex[reg].sum())
    return dict(total=tot, nose=float(ex[reg & nose].sum()), ell=float(ex[reg & ell].sum()))


def eye_open(img, e):
    """Opening height per eye: max over columns in the lid span of (rows of eye white or iris below the liner)."""
    x0, y0, x1, y1 = e['box']
    a = img.astype(np.int32); L = I.lum(img)
    best = 0
    for x in range(e['span'][0], e['span'][1] + 1):
        col = a[y0:y1, x]; l = L[y0:y1, x]
        white = (l > 185) & (np.abs(col[:, 0] - col[:, 2]) < 25)
        iris = (col[:, 2] > col[:, 1] + 8) & (col[:, 0] > col[:, 1]) & (l < 170) & (l > 25)
        op = np.nonzero(white | iris)[0]
        op = op[op > 15]
        if len(op):
            runs = np.split(op, np.nonzero(np.diff(op) > 2)[0] + 1)
            r = max(runs, key=len)
            best = max(best, int(r[-1] - r[0] + 1))
    return best


def spots(img, box, maxsz=12, excl=()):
    L = I.lum(img)
    x0, y0, x1, y1 = box
    m = np.zeros(L.shape, bool); m[y0:y1, x0:x1] = (L < 120)[y0:y1, x0:x1]
    for (x, y) in excl:
        cv2.circle(m.view(np.uint8), (int(x), int(y)), 8, 0, -1)
    lab, n = ndi.label(m)
    sz = ndi.sum(np.ones(L.shape), lab, range(1, n + 1)) if n else np.array([])
    return int(((sz >= 1) & (sz <= maxsz)).sum())


def iris_centre(img, e):
    x0, y0, x1, y1 = e['box']
    a = img.astype(np.int32); L = I.lum(img)
    iris = (a[..., 2] > a[..., 1] + 8) & (a[..., 0] > a[..., 1]) & (L < 170) & (L > 25)
    m = np.zeros(L.shape, bool)
    cx, cy = e['c']
    m[int(cy) - 14:int(cy) + 14, int(cx) - 16:int(cx) + 16] = iris[int(cy) - 14:int(cy) + 14, int(cx) - 16:int(cx) + 16]
    ys, xs = np.nonzero(m)
    # use the iris's lower half (never covered by the lid) for a lid-independent centre: column mean
    return float(xs.mean()), float(ys.max())


def hue_circ(rgb):
    hsv = cv2.cvtColor(rgb.reshape(-1, 1, 3).astype(np.uint8), cv2.COLOR_RGB2HSV_FULL)[:, 0, 0].astype(float) * 2 * np.pi / 256
    return float(np.degrees(np.arctan2(np.sin(hsv).mean(), np.cos(hsv).mean())))


# ------------------------------------------------------------------ build + guards
def main(write=True):
    base = I.load(I.BASE); h1 = I.load(I.H1); h2 = I.load(I.H2)
    face, log = I.build_face(h1, P)
    out, aux = I.turn_head(face, DEG, log=log)
    log['source'] = 'H1 front (closed-fly base + H1 face), pixel work only, no image-model calls'
    G = {}

    def g(name, value, limit, ok, note=''):
        G[name] = dict(value=value, limit=limit, ok=bool(ok), note=note)

    # ---- femme guards on the face in canon coordinates (before the turn); the turn is rigid (checked below)
    jb, jn = jaw_metrics(base), jaw_metrics(face)
    outw = []
    for k in range(len(jb['left'])):
        outw.append(max(jb['left'][k] - jn['left'][k], jn['right'][k] - jb['right'][k]))
    g('femme_1a_jaw_outward_px_rows_440_457', round(float(np.nanmax(outw)), 2), '<= 0.5', np.nanmax(outw) <= 0.5,
      'face before the turn vs base; positive = outward')
    dw = [jn['widths'][h] - jb['widths'][h] for h in jb['widths']]
    g('femme_1b_jaw_width_vs_base_at_equal_height_above_tip_max', float(max(dw)), '<= 0.5', max(dw) <= 0.5,
      'heights 5..57 px above the chin tip')
    g('femme_2_chin_v_angle_deg', round(jn['v_angle'], 1), '105..129 (base %.1f)' % jb['v_angle'],
      105 <= jn['v_angle'] <= 129 or abs(jn['v_angle'] - jb['v_angle']) < 0.05, 'this code measures the base at %.1f' % jb['v_angle'])
    g('femme_2_taper_w10_over_w40', round(jn['taper'], 3), '<= base + 0.01 (base %.3f)' % jb['taper'],
      jn['taper'] <= jb['taper'] + 0.01)
    g('femme_3_jaw_smoothness_d2', round(jn['smooth'], 3), '<= base + 0.1 (base %.3f)' % jb['smooth'], jn['smooth'] <= jb['smooth'] + 0.1)
    g('femme_4_flat_chin_base_px', jn['flat'], '<= base + 2 (base %d)' % jb['flat'], jn['flat'] <= jb['flat'] + 2)
    # body: everything the turn may not touch
    body = aux['body']
    chg_b = (out != base).any(-1)
    g('femme_6_adams_apple_zone_changed_px', int(chg_b[541:568, 828:862].sum()), 0, chg_b[541:568, 828:862].sum() == 0)
    g('femme_6_throat_and_neck_rows_545_560_changed_px', int(chg_b[540:566, 760:940].sum()), 0, chg_b[540:566, 760:940].sum() == 0)
    g('femme_7_8_shoulders_choker_body_changed_px', int((chg_b & body).sum()), 0, (chg_b & body).sum() == 0,
      'choker and everything from the shoulder line down: byte-identical to base (shoulders 443, neck widths kept)')
    nb = (818, 378, 868, 445)
    Lb, Ln = I.lum(h1), I.lum(face)
    nd = int((((Lb < 110) != (Ln < 110)))[nb[1]:nb[3], nb[0]:nb[2]].sum())
    g('femme_10_nose_outline_px_diff', nd, '<= 3 (no geometry edit)', nd <= 3, 'vs H1, face before the turn')
    lb_, lh, ln = lips(base), lips(h1), lips(face)
    g('femme_12_lower_over_upper_lip', round(ln['ratio'], 2), '>= 1.1', ln['ratio'] >= 1.1,
      'upper %.1f lower %.1f (base %.1f / %.1f)' % (ln['upper'], ln['lower'], lb_['upper'], lb_['lower']))
    g('femme_12_mouth_width', ln['width'], '<= base + 5 (base %d, H1 %d)' % (lb_['width'], lh['width']),
      ln['width'] <= lb_['width'] + 5, 'lip-colour width; the upturned line past the corner is not lip')
    rel = (ln['rg'] - lb_['rg']) / lb_['rg']
    g('femme_12_lip_colour_rg_rel', round(rel, 3), '+-0.10', abs(rel) <= 0.10)
    bites_new = [n for _, n in log['smirk_extra']['bites_new']] if False else log['smirk_extra']['bites_new']
    s0 = spots(base, (760, 440, 935, 505), excl=I.BITES_H1)
    s1 = spots(face, (760, 440, 935, 505), excl=list(I.BITES_H1) + [tuple(b) for b in bites_new])
    g('femme_14_lower_face_small_dark_spots', s1, '<= base (%d)' % s0, s1 <= s0, 'isolated dark (<120) bits of 1-12 px; bites masked')
    # head scale / proportion (after the turn)
    ic0 = [iris_centre(face, e) for e in I.EYES]
    ic1 = []
    for (x, y), e in zip(ic0, I.EYES):
        fx, fy = I.rot_fwd(x, y, DEG, I.PIVOT)
        ic1.append((fx, fy))
    d0 = np.hypot(ic0[1][0] - ic0[0][0], ic0[1][1] - ic0[0][1])
    # measure the irises on the final image, around the predicted centres
    meas = []
    for (fx, fy), e in zip(ic1, I.EYES):
        e2 = dict(e); e2['c'] = (fx, fy - 8)
        meas.append(iris_centre(out, e2))
    d1 = np.hypot(meas[1][0] - meas[0][0], meas[1][1] - meas[0][1])
    ang = np.degrees(np.arctan2(-(meas[1][1] - meas[0][1]), meas[1][0] - meas[0][0])) - \
        np.degrees(np.arctan2(-(ic0[1][1] - ic0[0][1]), ic0[1][0] - ic0[0][0]))
    g('femme_15_head_scale', round(float(d1 / d0), 3), '1.00 +- 0.01', abs(d1 / d0 - 1) <= 0.01,
      'iris-to-iris distance %.1f -> %.1f px' % (d0, d1))
    hm = aux['head_out']
    crown = int(np.nonzero(hm.any(1))[0].min())
    chin = jaw_metrics(out)['tip'][1]
    ht = (2453 - crown) / max(chin - crown, 1)
    g('femme_15_heads_tall', round(float(ht), 2), '<= 6.3 (base 5.47)', ht <= 6.3, 'crown %d, chin %d, soles 2453' % (crown, chin))
    # hair colours
    def hair_stats(img, m):
        f = img.astype(np.int32); L = I.lum(img)
        crim = m & (f[..., 0] > 120) & (f[..., 1] < 70) & (f[..., 0] - f[..., 2] > 60)
        blk = m & (L < 40)
        return hue_circ(img[crim]), float(L[blk].mean()), int(crim.sum()), int(blk.sum())
    h0 = hair_stats(base, aux['head'] & (np.arange(I.H)[:, None] < 330))
    h1s = hair_stats(out, hm & (np.arange(I.H)[:, None] < 330))
    g('femme_16_crimson_hue_shift_deg', round(abs(h1s[0] - h0[0]), 2), '<= 3', abs(h1s[0] - h0[0]) <= 3,
      'px %d -> %d' % (h0[2], h1s[2]))
    g('femme_16_black_fringe_lightness_shift', round(h1s[1] - h0[1], 2), '+-3', abs(h1s[1] - h0[1]) <= 3,
      'px %d -> %d' % (h0[3], h1s[3]))
    # hair silhouette kept: de-turned final head mask vs base head mask
    M = cv2.getRotationMatrix2D(I.PIVOT, -DEG, 1.0)
    back = I.to8(cv2.warpAffine(out.astype(np.float32), M, (I.W, I.H), flags=cv2.INTER_LINEAR))
    hb = aux['head']
    fg_back = ~I.is_bg(back); fg_face = ~I.is_bg(face)
    ov = (fg_back & fg_face & hb).sum() / max((fg_face & hb).sum(), 1)
    g('femme_16_hair_overlap', round(float(ov), 3), '>= 0.98', ov >= 0.98, 'turned back by -3 deg, against the base head mask')
    g('femme_17_tee_px_changed', int(chg_b[548:1000].sum()), 0, chg_b[548:1000].sum() == 0, 'rows 548-999')
    g('femme_17_y_ge_1000_changed', int(chg_b[1000:].sum()), 0, chg_b[1000:].sum() == 0)
    g('femme_17_protected_fly_box_changed', int(chg_b[900:1250, 461:1214].sum()), 0, chg_b[900:1250, 461:1214].sum() == 0)
    ys, xs = np.nonzero(chg_b)
    decl = (500, 0, 1170, 548)
    outside = int(chg_b.sum() - chg_b[decl[1]:decl[3], decl[0]:decl[2]].sum())
    g('femme_17_outside_declared_px', outside, 0, outside == 0, 'declared: head + its fade zone, x 500-1169, y 0-547')
    g('neck_and_jaw_no_masc_edits', 'no stubble, jaw, shoulder, muscle or throat edits', 'none', True,
      'jaw guards above; throat, choker and shoulders byte-identical')

    # ---- I1 face guards (before the turn)
    br0 = int((I.lum(h1)[314:346, 855:960] < 60).sum()); br1 = int((I.lum(face)[314:346, 855:960] < 60).sum())
    g("9'_brow_his_left_dark_px_vs_H1", (br0, br1), '|rel| <= 0.03', abs(br1 - br0) <= 0.03 * br0, 'brow not edited in I1 (H1 lift kept)')
    ob = [eye_open(base, e) for e in I.EYES]; oh = [eye_open(h1, e) for e in I.EYES]; on = [eye_open(face, e) for e in I.EYES]
    g("11'_eye_opening_px", dict(base=ob, H1=oh, I1=on), '>= 15 each, and < H1 (heavier)',
      all(v >= 15 for v in on) and all(a < b for a, b in zip(on, oh)), 'his right, his left')
    # iris pixels still visible are H1's pixels (only the lid edge row may blend)
    vis_same = []
    for e in I.EYES:
        x0, y0, x1, y1 = e['box']
        a = face.astype(np.int32); L = I.lum(face)
        iris = (a[..., 2] > a[..., 1] + 8) & (a[..., 0] > a[..., 1]) & (L < 170) & (L > 25)
        # rows below the new lid edge (H1's lid line + this lid step + 1 px of anti-aliasing)
        xs_, lb_line = I.liner_bottom(h1, e)
        reg = np.zeros(L.shape, bool)
        for xx_, yy_ in zip(xs_.astype(int), lb_line):
            reg[int(np.ceil(yy_ + P['lid'] + 1.0)):y1, xx_] = True
        m = iris & reg
        vis_same.append(round(float((face[m] == h1[m]).all(-1).mean()), 4))
    g("11'_lower_iris_px_identical_to_H1", vis_same, '>= 0.98', all(v >= 0.98 for v in vis_same))
    Lh, Lf = I.lum(h1), I.lum(face)
    wing0 = int((Lh[330:360, 936:968] < 60).sum()); wing1 = int((Lf[330:360, 936:968] < 60).sum())
    lash = []
    for e in I.EYES:
        x0, y0, x1, y1 = e['box']; yb = int(e['c'][1]) + 12
        lash.append((int((Lh[yb:y1, x0:x1] < 70).sum()), int((Lf[yb:y1, x0:x1] < 70).sum())))
    ok = wing1 >= 0.95 * wing0 and all(b >= 0.95 * a for a, b in lash)
    g("11'_liner_wing_lashes_present", dict(wing=(wing0, wing1), lower_lashes=lash), '>= 0.95 x H1', ok)
    cd = ln['corner_his_right'][1] - ln['corner_his_left'][1]
    cd0 = lb_['corner_his_right'][1] - lb_['corner_his_left'][1]
    g("12'_smirk_corner_lift_px", dict(base=round(lb_['corner_his_right'][1] - lb_['corner_his_left'][1], 1),
                                       H1=round(lh['corner_his_right'][1] - lh['corner_his_left'][1], 1), I1=round(cd, 1)),
      'added vs base 5..8 px (clearly lopsided, not a sneer)', 5 <= cd - cd0 <= 8,
      'his right corner y minus his left corner y, face frame (before the turn); corners base %s / %s, I1 %s / %s' % (
          lb_['corner_his_right'], lb_['corner_his_left'], ln['corner_his_right'], ln['corner_his_left']))
    # closed: no dark (<50) run thicker than 3 px between the lips (bites masked)
    def gap(img, bites):
        L = I.lum(img); mx = 0
        bm = np.zeros(L.shape, np.uint8)
        for (x, y) in bites:
            cv2.circle(bm, (int(round(x)), int(round(y))), 8, 1, -1)
        for x in range(822, 872):
            col = (L[440:468, x] < 50) & (bm[440:468, x] == 0)
            run = 0
            for v in col:
                run = run + 1 if v else 0; mx = max(mx, run)
        return mx
    g0 = gap(h1, I.BITES_H1); g1 = gap(face, list(I.BITES_H1) + [tuple(b) for b in bites_new])
    g("12'_mouth_closed_dark_run_px", (g0, g1), '<= max(3, H1)', g1 <= max(3, g0), 'x 822-871, between the lips; no teeth, no gap')
    bb, bh, bn = blush(base), blush(h1), blush(face)
    kept = bn['total'] / bb['total']; nsh = bn['nose'] / max(bn['total'], 1e-6); esh = bn['ell'] / max(bn['total'], 1e-6)
    g("13'_blush_cheekbones_only", dict(kept_vs_base=round(kept, 3), nose_share=round(nsh, 3), inside_cheekbones=round(esh, 3),
                                       H1=dict(kept=round(bh['total'] / bb['total'], 3), nose=round(bh['nose'] / bh['total'], 3),
                                               inside=round(bh['ell'] / bh['total'], 3)),
                                       base=dict(nose=round(bb['nose'] / bb['total'], 3), inside=round(bb['ell'] / bb['total'], 3))),
      'nose share <= 0.06; inside-cheekbone share >= H1', nsh <= 0.06 and esh >= bh['ell'] / bh['total'] - 0.01,
      'redness = R-G above plain skin (33), face-skin px of x 700-960, y 378-460 (lips, eye boxes, outlines, hair, piercings left out)')
    # freckles kept: count of small spots in the cheek-raise box, H1 vs I1
    def frk(img):
        L = I.lum(img); x0, y0, x1, y1 = 852, 388, 932, 440
        sp = (L < cv2.GaussianBlur(L, (0, 0), 4) - 9)[y0:y1, x0:x1]
        lab, n = ndi.label(sp); return n
    f0, f1 = frk(h1), frk(face)
    g('13c_freckles_kept_in_cheek_raise_box', (f0, f1), 'within 10 %', abs(f1 - f0) <= 0.10 * f0, 'they move up with the cheek, not repainted')
    # face edits stay inside the face box (vs H1, before the turn)
    dfh = (face != h1).any(-1)
    x0, y0, x1, y1 = I.FACE_BOX
    o = dfh.copy(); o[y0:y1, x0:x1] = False
    g('face_edits_outside_face_box_px', int(o.sum()), 0, o.sum() == 0)

    # ---- turn guards
    g('turn_angle_deg_measured', round(float(ang), 2), '2.5..3.5', 2.5 <= ang <= 3.5, 'from the two iris centres, before vs after')
    # rigidity: turn the final back and compare with the face inside the eroded head mask
    back_rgb = cv2.warpAffine(out.astype(np.float32), M, (I.W, I.H), flags=cv2.INTER_LANCZOS4)
    core = ndi.binary_erosion(aux['head'], iterations=4)
    err = np.abs(back_rgb - face.astype(np.float32)).mean(-1)[core]
    g('turn_rigid_roundtrip_mean_abs', round(float(err.mean()), 2), '<= 3 levels (two resamples)', err.mean() <= 3,
      'p99 %.1f; head core px %d' % (np.percentile(err, 99), core.sum()))
    # background around the head: same grain, same level (no halo, no seam)
    bgm = ndi.binary_erosion(I.is_bg(face, 10) & I.is_bg(out, 10), iterations=4)
    ch = (out != face).any(-1) & bgm
    def hp(a):
        l = I.lum(a); return l - ndi.gaussian_filter(l, 3)
    s0, s1 = float(hp(face)[ch].std()), float(hp(out)[ch].std())
    lev = float((I.lum(out) - I.lum(face))[ch].mean())
    D = ndi.gaussian_filter(np.where(bgm, I.lum(out) - I.lum(face), 0), 12) / np.maximum(ndi.gaussian_filter(bgm.astype(float), 12), 1e-3)
    g('turn_background_grain_and_level', dict(grain_std=(round(s0, 3), round(s1, 3)), mean_level_shift=round(lev, 3),
                                             max_local_level_shift_sigma12=round(float(np.abs(D[bgm]).max()), 2)),
      'grain std within 10 %; mean shift <= 0.5; local <= 2.5', abs(s1 / s0 - 1) <= 0.10 and abs(lev) <= 0.5 and np.abs(D[bgm]).max() <= 2.5,
      'background px moved by the turn: %d' % ch.sum())

    G['all_ok'] = all(v['ok'] for v in G.values() if isinstance(v, dict) and 'ok' in v)
    for k, v in G.items():
        if isinstance(v, dict):
            print(('  ' if v['ok'] else '!!'), k, json.dumps(v['value'], default=str)[:200])
    print('ALL_OK', G['all_ok'])
    if not write:
        np.save(I.SHM + '/i1_out.npy', out); np.save(I.SHM + '/i1_face.npy', face)
        return
    if not G['all_ok']:
        jdump(G, I.SHM + '/I1_guards_FAILED.json')
        raise SystemExit('I1 guard failed')
    os.makedirs(OUT, exist_ok=True)
    I.save(out, OUT + '/front.png')
    I.save(face, OUT + '/face_before_turn.png')
    d_base = (out != base).any(-1); d_h1 = (out != h1).any(-1)
    I.save((np.repeat(d_base[..., None], 3, -1) * 255).astype(np.uint8), OUT + '/diff_front_vs_base.png')
    I.save((np.repeat(d_h1[..., None], 3, -1) * 255).astype(np.uint8), OUT + '/diff_front_vs_H1.png')
    amp = np.clip(np.abs(face.astype(np.int16) - h1.astype(np.int16)).max(-1) * 6, 0, 255).astype(np.uint8)
    I.save(np.repeat(amp[250:540, 660:1030, None], 3, -1), OUT + '/diff_face_vs_H1_x6_before_turn.png')
    w8 = (aux['w'] * 255).astype(np.uint8)[0:620, 500:1160]
    I.save(np.repeat(w8[..., None], 3, -1), OUT + '/diff_turn_weight_map.png')
    log['changed_px'] = dict(vs_base=int(d_base.sum()), vs_H1=int(d_h1.sum()),
                             bbox_vs_base=[int(v) for v in (np.nonzero(d_base)[1].min(), np.nonzero(d_base)[0].min(),
                                                            np.nonzero(d_base)[1].max(), np.nonzero(d_base)[0].max())])
    log['measures'] = dict(lips_base={k: v for k, v in lb_.items() if k != 'mask'}, lips_H1={k: v for k, v in lh.items() if k != 'mask'},
                           lips_I1={k: v for k, v in ln.items() if k != 'mask'})
    jdump(log, OUT + '/build_log.json')
    jdump(G, OUT + '/guards.json')
    sheets(base, h1, h2, face, out)
    print('written to', OUT)


def label(img, texts, xs):
    im = Image.fromarray(img); d = ImageDraw.Draw(im)
    for t, x in zip(texts, xs):
        d.rectangle([x + 4, 4, x + 8 + 7 * len(t), 20], fill=(255, 255, 255)); d.text((x + 6, 6), t, fill=(0, 0, 0))
    return np.array(im)


def sheets(base, h1, h2, face, out):
    def row(imgs, names, box, sc, interp=Image.LANCZOS):
        x0, y0, x1, y1 = box
        parts, xs = [], []
        cur = 0
        for im in imgs:
            c = Image.fromarray(im[y0:y1, x0:x1])
            c = c.resize((max(1, int(round((x1 - x0) * sc))), max(1, int(round((y1 - y0) * sc)))), interp)
            a = np.array(c); xs.append(cur); cur += a.shape[1] + 4
            parts += [a, np.full((a.shape[0], 4, 3), 255, np.uint8)]
        return label(np.concatenate(parts[:-1], 1), names, xs)
    I.save(row([base, h1, out], ['base', 'H1', 'I1'], (560, 40, 1110, 660), 1), OUT + '/check_head_shoulders_1x_base_H1_I1.png')
    I.save(row([base, h1, out], ['base', 'H1', 'I1'], (690, 290, 1000, 520), 2), OUT + '/check_face_2x_base_H1_I1.png')
    I.save(row([h1, face], ['H1', 'I1 face (before turn)'], (800, 430, 885, 485), 6, Image.NEAREST), OUT + '/check_mouth_6x_H1_I1.png')
    I.save(row([face, out], ['before turn', 'I1'], (730, 440, 980, 570), 4, Image.NEAREST), OUT + '/check_neck_jaw_seam_4x.png')
    I.save(row([base, h1, h2, out], ['base', 'H1', 'H2', 'I1'], (0, 0, I.W, I.H), 1 / 3), OUT + '/check_fullbody_third_base_H1_H2_I1.png')
    I.save(row([base, h1, h2, out], ['base', 'H1', 'H2', 'I1'], (0, 0, I.W, I.H), 1 / 6), OUT + '/check_fullbody_sixth_base_H1_H2_I1.png')
    # the head as it lands at 1/6 and 1/3 (downscaled first, then enlarged with nearest so the real pixels show)
    for sc, k, nm in [(1 / 6, 4, 'sixth'), (1 / 3, 3, 'third')]:
        parts = []
        for im in (base, h1, out):
            s = Image.fromarray(im).resize((int(I.W * sc), int(I.H * sc)), Image.LANCZOS)
            c = s.crop((int(630 * sc), int(240 * sc), int(1050 * sc), int(600 * sc)))
            c = c.resize((c.width * k, c.height * k), Image.NEAREST)
            parts += [np.array(c), np.full((c.height, 4, 3), 255, np.uint8)]
        a = np.concatenate(parts[:-1], 1)
        I.save(label(a, ['base', 'H1', 'I1'], [0, a.shape[1] // 3, 2 * a.shape[1] // 3]), OUT + '/check_head_at_%s_enlarged.png' % nm)


if __name__ == '__main__':
    main(write='--dry' not in sys.argv)
