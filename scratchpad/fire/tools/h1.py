"""H1 "bite": expression only, on the closed-fly front. Pixel work only (numpy / OpenCV / scipy).

Order (all inside the face box (690, 290, 1000, 505); every pixel outside it stays byte-identical):
  1. blush -> faint cheekbone flush (smooth field, applied to every skin pixel incl. freckles and the under-eye band);
  2. upper lids lowered over the iris span (liner + lid skin move down as one layer, iris untouched);
  3. outer lower lash line raised (his right 1 px, his left / smirk side 2 px);
  4. his left brow lifted (outer two-thirds, up to 3 px), brow barbell re-stamped round;
  5. smirk: pout off (lower-lip squash), lopsided corner lift, smirk crease, cheek bunch; bites re-stamped round.
"""
import sys, json, numpy as np, cv2
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/fire/tools')
import base
import canon as C, paint as P, facecues as FC, blush, blush_map, eyes2
from scipy import ndimage as ndi
from scipy.interpolate import PchipInterpolator

FACE_BOX = (690, 290, 1000, 505)
PRM = dict(
    keep_ell=0.50, keep_nose=0.0, keep_rest=0.03, line_L=80, gate=(30, 44), nose_frac=1.0, nose_gate=(20, 34),
    lid=4.0, lower={'his right': 1.0, 'his left': 2.0},
    brow_lift=3.0,
    squash=0.90, stretch=1.05, corner_l=3.5, corner_l_out=1.5, corner_r=2.5,
    crease=0.30, bunch=1.0,
)
NOSE_ROI = (804, 368, 882, 458)   # nose pass box: wider than the measured nose zone so its 10 px edge ramp sits outside it
LAST = {}
BROW_DOTS = [(920.5, 311.5, 4.2), (921.0, 326.0, 4.2)]   # brow barbell balls (x, y, r), refined at run time


# ------------------------------------------------------------------ 1. blush
def blush_flush(a, p, log):
    view = 'front'
    cfg = blush.CFG[view]
    x0, y0, x1, y1 = cfg['roi']
    f = a.astype(np.int32); R, G, B = f[..., 0], f[..., 1], f[..., 2]
    L = C.lum(a)
    region = np.zeros(L.shape, bool); region[y0:y1, x0:x1] = True
    skinish = (R > 110) & (R - G > 8) & (R - B > 8)
    # freckles and small spots are filled into the skin mask, so the change has no edge around any freckle
    skin_closed = ndi.binary_closing(skinish, structure=C.disk(2) > 0, iterations=1) | skinish
    lines = (L < p['line_L']) & region
    lab, n = ndi.label(lines)
    sz = ndi.sum(np.ones_like(L), lab, range(1, n + 1))
    big = np.isin(lab, np.where(sz > 30)[0] + 1)             # outlines, liner, lash lines (not freckles)
    very_dark = (L < 60) & (R < 90)                          # moles, bites, liner cores, black fringe
    grey = (np.abs(R - B) < 14) & (np.abs(R - G) < 18) & (L > 60)   # silver piercings, white hair
    # only the septum ring keeps a 2 px margin (its own shading); the white nose stud and the white hair strands get
    # none, so their anti-aliased rims shift with the skin (no dark or pink halo round them)
    septum = np.zeros(L.shape, bool); septum[425:452, 824:860] = True
    excl = C.dilate(big, 1) | C.dilate(very_dark, 1) | (C.dilate(grey, 2) & septum) | grey
    yy, xx = np.mgrid[0:C.H, 0:C.W]
    for (cx, cy), (rx, ry) in cfg['lips']:
        excl |= ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1
    # NOTE: the under-eye bands are NOT excluded (E's smudge came from leaving them red while the cheek lightened)
    ramp = np.zeros(L.shape, np.float32)
    yy2, xx2 = np.mgrid[y0:y1, x0:x1]
    dist = np.minimum.reduce([xx2 - x0, x1 - 1 - xx2, yy2 - y0, y1 - 1 - yy2]).astype(np.float32)
    ramp[y0:y1, x0:x1] = np.clip(dist / 10.0, 0, 1)
    apply = C.feather(region & skin_closed & ~excl, 0.8) * ramp
    spots = (L < cv2.GaussianBlur(L, (0, 0), 4) - 9) & region
    sense = region & skinish & ~C.dilate(spots, 1) & ~excl    # freckle-free skin estimate for the colour field
    basec = P.sample(a, cfg['base_pts'], r=2)
    w = apply * (1 - blush_map.keep_map(view, p['keep_ell'], p['keep_nose'], p['keep_rest']))
    out, gate = P.reduce_redness(a, cfg['roi'], w, sense, basec, 1.0, sigma=6, rg_lo=p['gate'][0], rg_hi=p['gate'][1])
    # nose-only second pass (same smooth-field method, same freckle-inclusive apply mask)
    nx0, ny0, nx1, ny1 = NOSE_ROI
    nreg = np.zeros(L.shape, bool); nreg[ny0:ny1, nx0:nx1] = True
    nramp = np.zeros(L.shape, np.float32)
    yy3, xx3 = np.mgrid[ny0:ny1, nx0:nx1]
    d3 = np.minimum.reduce([xx3 - nx0, nx1 - 1 - xx3, yy3 - ny0, ny1 - 1 - yy3]).astype(np.float32)
    nramp[ny0:ny1, nx0:nx1] = np.clip(d3 / 10.0, 0, 1)
    f2 = out.astype(np.int32); L2 = C.lum(out)
    sk2 = (f2[..., 0] > 110) & (f2[..., 0] - f2[..., 1] > 8) & (f2[..., 0] - f2[..., 2] > 8)
    sk2c = ndi.binary_closing(sk2, structure=C.disk(2) > 0) | sk2
    napply = C.feather(nreg & sk2c & ~excl, 0.8) * nramp
    nsense = nreg & sk2 & ~C.dilate(spots, 1) & ~excl
    out, _ = P.reduce_redness(out, NOSE_ROI, napply, nsense, basec, p['nose_frac'], sigma=5,
                              rg_lo=p['nose_gate'][0], rg_hi=p['nose_gate'][1])
    log['blush'] = dict(keep=(p['keep_ell'], p['keep_nose'], p['keep_rest']), gate=p['gate'], nose_frac=p['nose_frac'],
                        base_skin=[round(float(v), 1) for v in basec],
                        method='smooth redness field from freckle-free skin, applied to every skin pixel incl. freckles; '
                               'under-eye band included (warm shift toward local skin)')
    return out


# ------------------------------------------------------------------ 2. upper lids
def liner_bottom(img, cfg):
    """Per column, the row just above the eye opening (white + iris), smoothed; cfg liner points where the
    opening is absent (corners). Returns a function of x (continuous)."""
    x0, y0, x1, y1 = cfg['box']
    m, _ = eyes2.eye_mask(img, cfg['box'])
    lb_pts = np.array(cfg['liner'], np.float64)
    lb = PchipInterpolator(lb_pts[:, 0], lb_pts[:, 1], extrapolate=True)
    xs = np.arange(x0, x1); ys = []
    for x in xs:
        r = np.where(m[:, x])[0]
        ys.append(r.min() - 0.5 if len(r) else np.nan)
    ys = np.array(ys, float)
    cx = cfg['c'][0]
    ok = ~np.isnan(ys) & (np.abs(xs - cx) > 10)       # pupil columns are dark to the liner: interpolated over
    ref = lb(np.clip(xs, lb_pts[0, 0], lb_pts[-1, 0]))
    ok &= np.abs(ys - ref) < 4                        # outliers (lashes, corner) fall back to the traced liner
    ys_f = np.interp(xs, xs[ok], ys[ok]) if ok.sum() > 5 else ref
    far = (xs < xs[ok].min()) | (xs > xs[ok].max()) if ok.sum() > 5 else np.ones_like(xs, bool)
    ys_f = np.where(far, ref + (ys_f - ref), ys_f)
    ys_s = ndi.gaussian_filter1d(ys_f, 2.0, mode='nearest')
    ys_vs = ndi.gaussian_filter1d(ys_f, 6.0, mode='nearest')
    return (lambda x: np.interp(x, xs, ys_s)), (lambda x: np.interp(x, xs, ys_vs))


def lid_lower(img, cfg, lid_dy, taper=14.0):
    """Upper lid layer (liner + lid skin above it) moved down by lid_dy, flat across the iris span, cosine
    taper over `taper` px beyond it; the iris and eye white under it are covered, not moved or squashed."""
    out = img.astype(np.float32).copy()
    x0, y0, x1, y1 = cfg['box']
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float64)
    fb, fvs = liner_bottom(img, cfg)
    ylb = fb(xx); ylb_s = fvs(xx)
    sx0, sx1, _tp = cfg['lid_span']
    w = FC.costaper(np.where(xx < sx0, xx - sx0, np.where(xx > sx1, xx - sx1, 0.0)), 0.0, taper)
    v_up = FC.smoothstep((yy - (ylb_s - 30)) / 12.0)
    dyv = lid_dy * w * v_up
    box_now = out[y0:y1, x0:x1]
    mx = xx.astype(np.float32); my = (yy - dyv).astype(np.float32)
    lid_img = cv2.remap(np.ascontiguousarray(box_now), mx - x0, my - y0, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    lid_img = np.where((dyv > 1e-3)[..., None], lid_img, box_now)
    ynb = ylb + lid_dy * w
    beta = np.clip(ynb + 0.5 - yy, 0, 1)
    beta = np.where(dyv > 1e-3, beta, 1.0)
    out[y0:y1, x0:x1] = lid_img * beta[..., None] + box_now * (1 - beta[..., None])
    res = np.clip(np.rint(out), 0, 255).astype(np.uint8)
    if cfg.get('catchlight'):
        res = FC._restore_catchlight(img, res, cfg, 1.0, lid_dy)
    return res


# ------------------------------------------------------------------ 4. brow
def brow_profile(x, lift):
    return lift * FC.smoothstep((x - 866.0) / 32.0) * FC.smoothstep((948.0 - x) / 9.0)


def find_dots(a, guesses):
    L = C.lum(a)
    res = []
    for (gx, gy, r) in guesses:
        X0, Y0 = int(gx) - 6, int(gy) - 6
        sub = L[Y0:Y0 + 13, X0:X0 + 13]
        m = sub < 70
        lab, n = ndi.label(m)
        if n == 0:
            res.append((gx, gy, r)); continue
        cy_, cx_ = 6, 6
        best = min(range(1, n + 1), key=lambda i: np.hypot(*(np.array(ndi.center_of_mass(lab == i)) - (cy_, cx_))))
        cy, cx = ndi.center_of_mass(lab == best)
        res.append((X0 + cx, Y0 + cy, r))
    return res


def brow_bottom(x):
    return np.interp(x, [855, 870, 900, 920, 935, 950], [345, 341, 333, 331, 327, 325])


def brow_lift(img, lift, log):
    def inv(x, y):
        up = brow_profile(x, lift)
        yb = brow_bottom(x)
        v_top = FC.smoothstep((y - 298.0) / 7.0)
        v_bot = FC.smoothstep((yb + 9.0 - y) / 8.0)
        return x, y + up * v_top * v_bot          # content moves up by up*v
    F = FC.Field((850, 297, 952, 352))
    F.add_last(inv)
    dots = find_dots(img, BROW_DOTS)
    out = F.apply(img)
    out = stamp(img, out, F, dots)
    log['brow'] = dict(lift_px_max=lift, lift_at_x={x: round(float(brow_profile(x, lift)), 2) for x in (870, 885, 900, 920, 935, 945)},
                       barbell_balls=[(round(x, 1), round(y, 1)) for x, y, _ in dots])
    return np.clip(np.rint(out), 0, 255).astype(np.uint8), F


def stamp(orig, warped, F, dots):
    """Re-stamp small round dots (unwarped original pixels, round alpha) at their warped centres."""
    rgb_w = warped.astype(np.float32).copy()
    o = orig.astype(np.float32)
    for (cx, cy, r) in dots:
        fx, fy = F.fwd(np.array([cx]), np.array([cy]))
        dx, dy = float(fx[0]) - cx, float(fy[0]) - cy
        R = int(r) + 4
        X0, Y0 = int(cx) - R, int(cy) - R
        src = o[Y0:Y0 + 2 * R + 1, X0:X0 + 2 * R + 1]
        yy, xx = np.mgrid[0:2 * R + 1, 0:2 * R + 1].astype(np.float32)
        d = np.sqrt((xx + X0 - cx) ** 2 + (yy + Y0 - cy) ** 2)
        al = np.clip((r + 0.75 - d) / 1.5, 0, 1).astype(np.float32)
        M = np.float32([[1, 0, dx], [0, 1, dy]])
        ws = cv2.warpAffine(src, M, (2 * R + 1, 2 * R + 1), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        wa = cv2.warpAffine(al, M, (2 * R + 1, 2 * R + 1), flags=cv2.INTER_LINEAR)[..., None]
        tgt = rgb_w[Y0:Y0 + 2 * R + 1, X0:X0 + 2 * R + 1]
        rgb_w[Y0:Y0 + 2 * R + 1, X0:X0 + 2 * R + 1] = tgt * (1 - wa) + ws * wa
    return rgb_w


# ------------------------------------------------------------------ 5. smirk
def inv_corner(cx, cy, up, out_dx, x_mid, side, sy=6.0, tail=7.0, plateau=3.0):
    """Lift one mouth corner: content near the corner moves up by `up` (and outward by out_dx), ramping in along
    the lip from x_mid and fading past the corner over `tail` px; vertical plateau +-plateau then gaussian sy."""
    def f(x, y):
        u = (x - x_mid) * side
        span = abs(cx - x_mid)
        ramp = FC.smoothstep(u / span)
        past = u - span
        tailw = np.where(past > 0, np.exp(-(past / tail) ** 2), 1.0)
        hx = ramp * tailw
        dyy = np.maximum(np.abs(y - cy) - plateau, 0)
        hy = np.exp(-(dyy / sy) ** 2)
        g = hx * hy
        go = np.exp(-((x - cx) / 6.0) ** 2 - ((y - cy) / 6.0) ** 2)
        return x - side * out_dx * go, y + up * g
    return f


def smirk(img, p, log):
    F = FC.Field((780, 425, 905, 500))
    F.add_last(FC.inv_mouth(squash=p['squash'], stretch=p['stretch'], y_band=(441, 447, 468, 476)))
    F.add_last(inv_corner(861.0, 459.0, p['corner_l'], p['corner_l_out'], 842.0, +1))
    F.add_last(inv_corner(820.0, 462.0, p['corner_r'], 0.0, 841.0, -1))
    # cheek above the lifted corner bunches up a little
    F.add_last(FC.inv_push([((870.0, 446.0), (0.0, -1.0))], p['bunch'], 10.0))
    dots = [(x, y, r) for (x, y, r) in [(856.9, 469.0, 4.5), (823.1, 471.7, 4.5)]]
    dots = find_dots(img, dots)
    hole = np.zeros((C.H, C.W), np.uint8)
    for (x, y, r) in dots:
        cv2.circle(hole, (int(round(x * 4)), int(round(y * 4))), int(round((r + 2.5) * 4)), 255, -1, lineType=cv2.LINE_8, shift=2)
    clean = cv2.inpaint(img, hole, 4, cv2.INPAINT_TELEA)
    out = F.apply(clean)
    out = stamp(img, out, F, [(x, y, r + 1.6) for (x, y, r) in dots])
    bx, by = F.fwd(np.array([d[0] for d in dots]), np.array([d[1] for d in dots]))
    LAST['bites_new'] = [(float(a), float(b)) for a, b in zip(bx, by)]
    out = np.clip(np.rint(out), 0, 255).astype(np.uint8)
    # smirk crease just outside the lifted corner: a short warm 1 px curve, 30 %
    cx, cy = F.fwd(np.array([861.0]), np.array([459.0]))
    cx, cy = float(cx[0]), float(cy[0])
    pts = [(cx + 2.8, cy - 3.2), (cx + 4.0, cy - 0.6), (cx + 3.8, cy + 2.4)]
    A = P.stroke(pts, 1.0, taper=(0.45, 0.45), wmin=0.2)
    A = P.soft(A, 0.35)
    out = P.warm_line(out, A, p['crease'])
    log['smirk'] = dict(squash=p['squash'], stretch=p['stretch'], corner_lift_his_left=p['corner_l'],
                        corner_out_his_left=p['corner_l_out'], corner_lift_his_right=p['corner_r'],
                        new_corner_his_left=(round(cx, 1), round(cy, 1)), crease_pts=[(round(a, 1), round(b, 1)) for a, b in pts],
                        crease_strength=p['crease'], cheek_bunch_px=p['bunch'], bites=[(round(x, 1), round(y, 1)) for x, y, _ in dots],
                        bites_new=[(round(a, 1), round(b, 1)) for a, b in LAST['bites_new']])
    return out, F


# ------------------------------------------------------------------ build
def build(p=PRM):
    can = base.load_base('front')
    log = {'params': p}
    a = blush_flush(can, p, log)
    for cfg in eyes2.FRONT:
        a = lid_lower(a, cfg, p['lid'])
        amp = p['lower'][cfg['name']]
        if amp:
            a = eyes2.lower_lid_raise(a, cfg['name'], amp)
    log['eyes'] = dict(lid_px=p['lid'], lower_lid_raise_px=p['lower'], iris='unchanged (size, colour, pupil, position)')
    a, _ = brow_lift(a, p['brow_lift'], log)
    a, _ = smirk(a, p, log)
    # final composite: only the face box can differ, feathered over its outer 6 px
    x0, y0, x1, y1 = FACE_BOX
    m = np.zeros((C.H, C.W), np.float32); m[y0 + 3:y1 - 3, x0 + 3:x1 - 3] = 1
    m = cv2.GaussianBlur(m, (0, 0), 1.0)
    box = np.zeros((C.H, C.W), bool); box[y0:y1, x0:x1] = True
    m = m * box
    out = can.astype(np.float32) * (1 - m[..., None]) + a.astype(np.float32) * m[..., None]
    out = np.clip(np.rint(out), 0, 255).astype(np.uint8)
    out[~box] = can[~box]
    # changes from the edits that were cut by the feather near the box edge (should be none: all edits are inside)
    lost = int(((a != can).any(-1) & (m < 0.999)).sum())
    log['changed_px_cut_by_box_feather'] = lost
    return can, out, log
