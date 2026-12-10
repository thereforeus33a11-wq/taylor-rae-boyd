"""Face cues for options C and D, all at canon size (before the single head-scale step).

- Field: a smooth backward displacement map (content displacement D in output coordinates:
  out(p) = in(p - D(p))), built by composing explicit sub-warps. Used for the lower lip, mouth width,
  chin length, flat chin base, jaw push and (profile) lip pull-back. The field is applied to the head
  layer only (rgb and alpha together), through a hook in headscale.
- eye_edit: iris+pupil shrink about the iris centre (the iris is a separate layer scaled once over a
  rebuilt sclera plate), upper lid lowered over the iris span, optional inner-corner move.
- lip_shine_off: the lower lip's top-centre shine is repainted with the surrounding lip tone.
- body_blush: shoulder / elbow blush reduced by removing a share of the blurred redness (freckles keep
  their contrast), skin only, never on tee pixels.
Pixel work only (numpy / OpenCV / scipy / PIL)."""
import numpy as np, cv2
from scipy import ndimage as ndi
from scipy.interpolate import PchipInterpolator
import canon as C, paint as P


def smoothstep(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def costaper(u, full, zero):
    """1 for |u|<=full, cosine down to 0 at |u|>=zero."""
    a = np.abs(u)
    t = np.clip((a - full) / float(zero - full), 0, 1)
    return 0.5 * (1 + np.cos(np.pi * t))


# ------------------------------------------------------------------ displacement fields
class Field:
    """Backward map inside roi: src(p) = p - D(p). Sub-warps are composed in the order they act on the
    content: add(f) where f(gx, gy) -> (sx, sy) is that warp's own inverse (output -> its input)."""

    def __init__(self, roi):
        self.roi = roi
        x0, y0, x1, y1 = roi
        gy, gx = np.mgrid[y0:y1, x0:x1].astype(np.float64)
        self.gx, self.gy = gx, gy
        self.sx, self.sy = gx.copy(), gy.copy()      # source coords for each output pixel
        self.invs = []

    def add_last(self, inv):
        """Append a warp that acts AFTER the ones already added (its inverse is applied first)."""
        self.invs.append(inv)
        sx, sy = self.gx.copy(), self.gy.copy()
        for f in reversed(self.invs):
            sx, sy = f(sx, sy)
        self.sx, self.sy = sx, sy

    @property
    def dx(self):
        return (self.gx - self.sx).astype(np.float32)

    @property
    def dy(self):
        return (self.gy - self.sy).astype(np.float32)

    def src_of(self, x, y):
        for f in reversed(self.invs):
            x, y = f(x, y)
        return x, y

    def fwd(self, x, y, it=30):
        """Where a source point ends up (fixed-point inversion of src_of)."""
        x = np.asarray(x, np.float64); y = np.asarray(y, np.float64)
        px, py = x.copy(), y.copy()
        for _ in range(it):
            sx, sy = self.src_of(px, py)
            px, py = px + (x - sx), py + (y - sy)
        return px, py

    def apply(self, arr, interp=cv2.INTER_CUBIC):
        """Warp a full-canvas array (HxW or HxWxC, any dtype) inside roi; outside roi unchanged.
        Pixels whose displacement is below 1e-3 px keep their exact value."""
        x0, y0, x1, y1 = self.roi
        src = arr.astype(np.float32)
        mx = self.sx.astype(np.float32); my = self.sy.astype(np.float32)
        w = cv2.remap(src, mx, my, interp, borderMode=cv2.BORDER_REFLECT)
        out = arr.astype(np.float32).copy()
        moved = (np.abs(self.gx - self.sx) > 1e-3) | (np.abs(self.gy - self.sy) > 1e-3)
        sub = out[y0:y1, x0:x1]
        sub[moved] = w[moved]
        out[y0:y1, x0:x1] = sub
        return out

    def moved_mask(self, shape=(C.H, C.W)):
        x0, y0, x1, y1 = self.roi
        m = np.zeros(shape, bool)
        m[y0:y1, x0:x1] = (np.abs(self.gx - self.sx) > 1e-3) | (np.abs(self.gy - self.sy) > 1e-3)
        return m


# ---- front sub-warps (each returns its inverse: output coords -> input coords)
def inv_mouth(cx=841.0, y_lip=457.5, y_low=468.0, y_skin=478.0, squash=0.75, stretch=1.09,
              half_full=22.0, half_zero=34.0, st_full=26.0, st_zero=40.0, y_band=(441, 447, 468, 476)):
    yb_new = y_lip + squash * (y_low - y_lip)

    def f(x, y):
        u = x - cx
        # lower-lip squash about the lip line, skin below re-stretched down to y_skin
        ys = y.copy()
        a = (y > y_lip) & (y <= yb_new)
        ys = np.where(a, y_lip + (y - y_lip) / squash, ys)
        b = (y > yb_new) & (y < y_skin)
        ys = np.where(b, y_low + (y - yb_new) * (y_skin - y_low) / (y_skin - yb_new), ys)
        h = costaper(u, half_full, half_zero)
        ys = y + h * (ys - y)
        # mouth width: stretch about cx inside the mouth band, back to identity beyond the corners
        au = np.abs(u)
        d_in = u * (1 - 1 / stretch)
        dmax = st_full * (1 - 1 / stretch)
        d = np.where(au <= st_full, d_in, np.sign(u) * dmax * np.clip((st_zero - au) / (st_zero - st_full), 0, 1))
        v0, v1, v2, v3 = y_band
        vb = np.clip((y - v0) / (v1 - v0), 0, 1) * np.clip((v3 - y) / (v3 - v2), 0, 1)
        vb = smoothstep(vb)
        xs = x - d * vb
        return xs, ys
    return f


def inv_chin(c, cx=842.0, y_lip=457.0, y_chin=507.0, full=45.0, zero=95.0, y_hold=8.0, y_zero=548.0):
    """Lower face lengthened: content moves down by 0 at y_lip growing to c at the chin; constant c just
    below the chin, fading to 0 by y_zero (under the chin there is only the head layer's margin).
    Horizontal taper so the jaw sides move less than the chin and the hair/strand do not move."""
    yc_new = y_chin + c

    def f(x, y):
        h = costaper(x - cx, full, zero)
        d = np.zeros_like(y)
        a = (y > y_lip) & (y <= yc_new)
        d = np.where(a, (y - y_lip) * c / (y_chin - y_lip + c), d)
        b = (y > yc_new) & (y <= yc_new + y_hold)
        d = np.where(b, c, d)
        e = (y > yc_new + y_hold) & (y < y_zero)
        d = np.where(e, c * (1 - smoothstep((y - yc_new - y_hold) / (y_zero - yc_new - y_hold))), d)
        return x, y - d * h
    return f


def inv_flat_chin(a, y_tip, cx=842.0, sigma=30.0, ramp=(22.0, 4.0), soft=1.25):
    """Round the chin point into a flat base about 2a px wide: near the tip, pixels spread sideways from cx
    by a*tanh(u/a) (flat at the centre), fading with |u| (sigma) and above the tip (ramp, in px above y_tip)."""
    r0, r1 = ramp

    def f(x, y):
        u = x - cx
        w = smoothstep((y - (y_tip - r0)) / (r0 - r1))
        d = a * np.tanh(u / (soft * a)) * np.exp(-(u / sigma) ** 2) * w
        return x - d, y
    return f


def inv_push(points, amp, sigma):
    """Gaussian outward pushes: points = [((x, y), (nx, ny))]; content near each point moves amp px along n."""
    def f(x, y):
        dx = np.zeros_like(x); dy = np.zeros_like(y)
        for (px, py), (nx, ny) in points:
            g = amp * np.exp(-((x - px) ** 2 + (y - py) ** 2) / (2 * sigma ** 2))
            dx += g * nx; dy += g * ny
        return x - dx, y - dy
    return f


def inv_bump_x(cx, cy, amp, sx, sy):
    """Horizontal gaussian shift of content by amp px (used for the profile lip pull-back and the eye corner)."""
    def f(x, y):
        g = amp * np.exp(-((x - cx) / sx) ** 2 - ((y - cy) / sy) ** 2)
        return x - g, y
    return f


def inv_chin_profile(c, y_lip=455.0, y_chin=505.0, x_full=775.0, x_zero=815.0, y_hold=8.0, y_zero=545.0):
    yc_new = y_chin + c

    def f(x, y):
        h = np.where(x <= x_full, 1.0, 0.5 * (1 + np.cos(np.pi * np.clip((x - x_full) / (x_zero - x_full), 0, 1))))
        d = np.zeros_like(y)
        a = (y > y_lip) & (y <= yc_new)
        d = np.where(a, (y - y_lip) * c / (y_chin - y_lip + c), d)
        b = (y > yc_new) & (y <= yc_new + y_hold)
        d = np.where(b, c, d)
        e = (y > yc_new + y_hold) & (y < y_zero)
        d = np.where(e, c * (1 - smoothstep((y - yc_new - y_hold) / (y_zero - yc_new - y_hold))), d)
        return x, y - d * h
    return f


def front_field(chin_c, flat_a, jaw_amp=0.0, squash=0.75, stretch=1.09):
    F = Field((690, 430, 1000, 560))
    F.add_last(inv_mouth(squash=squash, stretch=stretch))
    F.add_last(inv_chin(chin_c))
    F.add_last(inv_flat_chin(flat_a, y_tip=507.0 + chin_c))
    if jaw_amp:
        n = np.array([-0.62, 0.78]); n2 = np.array([0.62, 0.78])
        F.add_last(inv_push([((775.0 + 0.3 * chin_c * 0, 468.0), tuple(n)), ((912.0, 462.0), tuple(n2))], jaw_amp, 12.0))
    return F


def hisleft_field(chin_c, lip_back=4.0, jaw_amp=0.0):
    F = Field((640, 420, 830, 560))
    F.add_last(inv_bump_x(689.0, 452.0, lip_back, 16.0, 12.0))
    F.add_last(inv_chin_profile(chin_c))
    if jaw_amp:
        F.add_last(inv_push([((786.0, 486.0), (0.45, 0.89))], jaw_amp, 11.0))
    return F


# ------------------------------------------------------------------ head-layer hook
class HeadWarpHook:
    """Temporarily wraps headscale.scale_layer so that every head-layer (rgb, alpha) pair is warped by the
    face field at canon size before the single scale step; map_pt also maps through the field."""

    def __init__(self, HS, field, box=(540, 20, 1130, 600), stamps=()):
        self.HS, self.F, self.box, self.stamps = HS, field, box, list(stamps)

    def __enter__(self):
        HS, F = self.HS, self.F
        self._sl, self._mp = HS.scale_layer, HS.map_pt
        orig_sl, orig_mp = self._sl, self._mp

        def scale_layer(rgb, alpha, s, anchor, out_box):
            # rgb/alpha are crops starting at the head box origin (both views use box x0=540, y0=20)
            bx0, by0 = self.box[0], self.box[1]
            h, w = alpha.shape
            full_rgb = np.zeros((C.H, C.W, 3), np.float32); full_a = np.zeros((C.H, C.W), np.float32)
            full_rgb[by0:by0 + h, bx0:bx0 + w] = rgb; full_a[by0:by0 + h, bx0:bx0 + w] = alpha
            pm = full_rgb * full_a[..., None]
            pm_w = F.apply(pm, cv2.INTER_CUBIC)
            a_w = np.clip(F.apply(full_a, cv2.INTER_CUBIC), 0, 1)
            rgb_w = np.where(a_w[..., None] > 1e-3, pm_w / np.maximum(a_w[..., None], 1e-3), full_rgb)
            rgb_w = np.clip(rgb_w, 0, 255)
            # small round piercings (vampire bites) move with the skin but keep their round shape:
            # the original dot is re-stamped, unwarped, at its warped centre
            for (cx, cy, r) in self.stamps:
                fx, fy = F.fwd(np.array([cx]), np.array([cy]))
                dx, dy = float(fx[0]) - cx, float(fy[0]) - cy
                R = int(r) + 4
                X0, Y0 = int(cx) - R, int(cy) - R
                src = full_rgb[Y0:Y0 + 2 * R + 1, X0:X0 + 2 * R + 1]
                yy, xx = np.mgrid[0:2 * R + 1, 0:2 * R + 1].astype(np.float32)
                d = np.sqrt((xx + X0 - cx) ** 2 + (yy + Y0 - cy) ** 2)
                al = np.clip((r + 0.75 - d) / 1.5, 0, 1).astype(np.float32)
                M = np.float32([[1, 0, dx], [0, 1, dy]])
                ws = cv2.warpAffine(src, M, (2 * R + 1, 2 * R + 1), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
                wa = cv2.warpAffine(al, M, (2 * R + 1, 2 * R + 1), flags=cv2.INTER_LINEAR)[..., None]
                tgt = rgb_w[Y0:Y0 + 2 * R + 1, X0:X0 + 2 * R + 1]
                rgb_w[Y0:Y0 + 2 * R + 1, X0:X0 + 2 * R + 1] = tgt * (1 - wa) + ws * wa
            return orig_sl(rgb_w[by0:by0 + h, bx0:bx0 + w], a_w[by0:by0 + h, bx0:bx0 + w], s, anchor, out_box)

        def map_pt(p, s, anchor):
            fx, fy = F.fwd(np.array([p[0]]), np.array([p[1]]))
            return orig_mp((float(fx[0]), float(fy[0])), s, anchor)

        HS.scale_layer, HS.map_pt = scale_layer, map_pt
        return self

    def __exit__(self, *a):
        self.HS.scale_layer, self.HS.map_pt = self._sl, self._mp


STAMPS = {'front': [(856.9, 469.0, 4.5), (823.1, 471.7, 4.5)], 'hisleft': [(706.8, 468.0, 4.5)]}


def eff_anchor(src_pt, dst_pt, s):
    """Fixed point of p -> dst + s (p - src): lets headscale's scale-about-anchor also translate."""
    return ((dst_pt[0] - s * src_pt[0]) / (1 - s), (dst_pt[1] - s * src_pt[1]) / (1 - s))


# ------------------------------------------------------------------ eyes
def eye_lid_field(img, cfg, lid_dy, log=None):
    """Profile eye: the upper lid (liner and the lid skin just above it) moves down by lid_dy over the iris
    span and the eye opening below it is compressed toward the lower lid, so the visible iris gets shorter.
    One smooth field, no layering (in profile the iris borders the liner, not sclera)."""
    x0, y0, x1, y1 = cfg['box']
    lb_pts = np.array(cfg['liner'], np.float64); ll_pts = np.array(cfg['lower'], np.float64)
    lb = PchipInterpolator(lb_pts[:, 0], lb_pts[:, 1]); ll = PchipInterpolator(ll_pts[:, 0], ll_pts[:, 1])
    sx0, sx1, tp = cfg['lid_span']

    def inv(x, y):
        xc = np.clip(x, lb_pts[0, 0], lb_pts[-1, 0]); xl = np.clip(x, ll_pts[0, 0], ll_pts[-1, 0])
        ylb = lb(xc); yll = ll(xl)
        w = smoothstep(np.clip(np.minimum((x - (sx0 - tp)) / tp, ((sx1 + tp) - x) / tp), 0, 1))
        up = smoothstep((y - (ylb - 24)) / 14.0)
        dn = np.clip((yll - y) / np.maximum(yll - ylb, 1.0), 0, 1)
        f = np.where(y <= ylb, up, dn)
        return x, y - lid_dy * w * f
    F = Field((x0, y0, x1, y1))
    F.add_last(inv)
    out = np.clip(np.rint(F.apply(img)), 0, 255).astype(np.uint8)
    if log is not None:
        log.update(dict(mode='field', lid_dy=lid_dy))
    return out


def eye_edit(img, cfg, k, lid_dy, corner_dx=0.0, log=None):
    if cfg.get('mode') == 'field':
        return eye_lid_field(img, cfg, lid_dy, log)
    res = _eye_layer(img, cfg, k, lid_dy, corner_dx, log)
    if cfg.get('catchlight'):
        res = _restore_catchlight(img, res, cfg, k, lid_dy)
    return res


def _restore_catchlight(orig, res, cfg, k, lid_dy):
    """The small white catchlight at the top of the pupil sits just under the liner; once the lid is lower
    it would be hidden, so it is re-stamped (same pixels, own alpha) just below the new lid line."""
    (qx0, qy0, qx1, qy1), (dx, dy) = cfg['catchlight']
    o = orig.astype(np.float32); r = res.astype(np.float32)
    patch = o[qy0:qy1, qx0:qx1]
    L = patch.mean(-1)
    al = np.clip((L - 8) / 128.0, 0, 1)
    if dy is None:
        dy = lid_dy + 0.5
    cx, cy = cfg['c']
    # scaled position of the patch, plus the extra drop below the lowered lid
    px = cx + k * (qx0 - cx) + dx; py = cy + k * (qy0 - cy) + dy
    M = np.float32([[1, 0, px - qx0], [0, 1, py - qy0]])
    H, W = r.shape[:2]
    big_al = np.zeros((H, W), np.float32); big_al[qy0:qy1, qx0:qx1] = al
    big_pm = np.zeros((H, W, 3), np.float32); big_pm[qy0:qy1, qx0:qx1] = patch * al[..., None]
    wa = cv2.warpAffine(big_al, M, (W, H), flags=cv2.INTER_LINEAR)
    wp = cv2.warpAffine(big_pm, M, (W, H), flags=cv2.INTER_LINEAR)
    out = r * (1 - wa[..., None]) + wp
    return np.clip(np.rint(out), 0, 255).astype(np.uint8)


def _eye_layer(img, cfg, k, lid_dy, corner_dx=0.0, log=None):
    """cfg: centre (cx, cy), radii (ax, ay) of the iris ellipse, liner-bottom points [(x, y)], box,
    lid span (x0, x1) with taper px, optional corner (x, y, side)."""
    out = img.astype(np.float32).copy()
    x0, y0, x1, y1 = cfg['box']
    cx, cy = cfg['c']; ax, ay = cfg['r']
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float64)
    lb_pts = np.array(cfg['liner'], np.float64)
    lb = PchipInterpolator(lb_pts[:, 0], lb_pts[:, 1], extrapolate=True)
    ylb = lb(np.clip(xx, lb_pts[0, 0], lb_pts[-1, 0]))
    sub = out[y0:y1, x0:x1]
    L = sub.mean(-1); R, G, B = sub[..., 0], sub[..., 1], sub[..., 2]
    rn = np.sqrt(((xx - cx) / ax) ** 2 + ((yy - cy) / ay) ** 2)
    rpx = rn * min(ax, ay)                                # approx px radius
    below = yy > ylb
    sclera = (L > 140) & (np.abs(R - B) < 26) & (R - G < 32)
    disc_in = rn <= 1 - 1.0 / min(ax, ay)
    interior = below & (sclera | disc_in | ((rn <= 1 + 1.5 / min(ax, ay)) & (L < 205)))
    lab, n = ndi.label(interior)
    keep = set(np.unique(lab[disc_in & below])) - {0}
    interior = np.isin(lab, list(keep))
    interior = ndi.binary_closing(interior, iterations=1) & below
    # iris layer alpha
    al = np.where(rn <= 1 - 3.0 / min(ax, ay), 1.0, np.clip((205 - L) / 50.0, 0, 1))
    al *= (rn <= 1 + 1.5 / min(ax, ay))
    al *= interior
    # sclera plate: nearest clean sclera pixel, then a light masked blur
    fill = interior & (rn <= 1 + 2.0 / min(ax, ay))
    src_ok = interior & sclera & (rn > 1 + 0.5 / min(ax, ay))
    _, (iy, ix) = ndi.distance_transform_edt(~src_ok, return_indices=True)
    plate = sub.copy()
    plate[fill] = sub[iy[fill], ix[fill]]
    m = (fill | src_ok).astype(np.float32)
    num = cv2.GaussianBlur(plate * m[..., None], (0, 0), 0.9); den = cv2.GaussianBlur(m, (0, 0), 0.9)[..., None]
    sm = num / np.maximum(den, 1e-4)
    plate[fill] = sm[fill]
    # scaled iris (premultiplied Lanczos, once) about the iris centre
    import headscale as HS
    rgb_s, al_s = HS.scale_layer(sub, al.astype(np.float32), k, (cx - x0, cy - y0), (0, 0, x1 - x0, y1 - y0))
    al_s = al_s * interior
    E = plate * (1 - al_s[..., None]) + rgb_s * al_s[..., None]
    sub2 = np.where(interior[..., None], E, sub)
    # optional inner-corner move (horizontal gaussian), applied to the whole eye box
    full = out.copy(); full[y0:y1, x0:x1] = sub2
    if corner_dx:
        ccx, ccy, side = cfg['corner']
        F = Field((x0, y0, x1, y1))
        F.add_last(inv_bump_x(ccx, ccy, side * corner_dx, cfg.get('corner_sx', 7.0), cfg.get('corner_sy', 6.0)))
        full = F.apply(full)
    # lid lowered over the iris span: the lid layer (liner + lid skin above it) moves down by lid_dy*w(x)
    sx0, sx1, tp = cfg['lid_span']
    w = np.clip(np.minimum((xx - (sx0 - tp)) / tp, ((sx1 + tp) - xx) / tp), 0, 1)
    w = smoothstep(w)
    v_up = smoothstep((yy - (ylb - 24)) / 14.0)            # 0 at 24 px above the liner bottom, 1 from 10 px above
    dyv = lid_dy * w * v_up
    mx = xx.astype(np.float32); my = (yy - dyv).astype(np.float32)
    box_now = full[y0:y1, x0:x1]
    lid_img = cv2.remap(np.ascontiguousarray(box_now), mx - x0, my - y0, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    lid_img = np.where((dyv > 1e-3)[..., None], lid_img, box_now)
    ynb = ylb + lid_dy * w
    beta = np.clip(ynb + 0.5 - yy, 0, 1)                   # 1 above the new liner bottom, AA 1 px
    beta = np.where(dyv > 1e-3, beta, 1.0)
    res = lid_img * beta[..., None] + box_now * (1 - beta[..., None])
    full[y0:y1, x0:x1] = res
    if log is not None:
        log.update(dict(centre=(cx, cy), radii=(ax, ay), k=k, lid_dy=lid_dy, corner_dx=corner_dx,
                        interior_px=int(interior.sum())))
    return np.clip(np.rint(full), 0, 255).astype(np.uint8)


EYES = {
 'front': [
   dict(name='his right', c=(775.5, 372.0), r=(18.7, 18.7), box=(728, 340, 812, 400),
        liner=[(742, 375.8), (744, 375.3), (750, 374.1), (756, 373.2), (762, 373.5), (766, 373.3), (770, 373.3),
               (774, 373.0), (782, 374.0), (786, 375.0), (788, 375.7), (794, 377.2), (797, 378.5)],
        lid_span=(757, 794, 4), catchlight=((772, 372, 776, 377), (0.0, None))),
   dict(name='his left', c=(897.8, 359.3), r=(18.1, 18.1), box=(855, 330, 945, 392),
        liner=[(866, 372.0), (868, 371.0), (872, 370.0), (876, 367.3), (880, 365.2), (884, 364.2), (888, 363.0),
               (892, 361.6), (906, 358.4), (910, 358.0), (918, 356.4), (930, 356.4), (934, 357.0)],
        lid_span=(879, 916, 5), corner=(866.0, 373.0, +1)),
 ],
 'hisleft': [
   dict(name='his left (profile)', mode='field', box=(712, 318, 776, 382),
        liner=[(722, 354.1), (724, 353.4), (728, 352.4), (730, 352.6), (734, 352.0), (736, 352.0), (738, 351.0),
               (740, 347.0), (742, 346.0), (746, 345.4), (750, 344.4), (754, 343.8), (758, 343.0), (762, 342.5), (766, 342.3)],
        lower=[(722, 373.0), (730, 371.5), (738, 369.5), (746, 364.0), (754, 358.0), (762, 352.0), (768, 347.5)],
        lid_span=(727, 750, 10)),
 ],
}


# ------------------------------------------------------------------ lips
def lip_shine_off(img, view):
    """Repaint the lower lip's top-centre shine with the surrounding lip tone (front only; in profile the
    lip highlight is a rim and stays)."""
    if view != 'front':
        return img, 0
    out = img.astype(np.float32).copy()
    x0, y0, x1, y1 = 822, 457, 862, 468
    sub = out[y0:y1, x0:x1]
    L = sub.mean(-1); R, G = sub[..., 0], sub[..., 1]
    lip = (R - G > 35) & (L > 110)
    base = cv2.GaussianBlur(L, (0, 0), 3)
    shine = lip & (L > np.percentile(L[lip], 55) + 4)
    yy, xx = np.mgrid[y0:y1, x0:x1]
    shine &= (np.abs(xx - 842) < 15) & (yy < 465)
    keep = lip & ~C.dilate(shine, 1)
    num = cv2.GaussianBlur(sub * keep[..., None], (0, 0), 2.5); den = cv2.GaussianBlur(keep.astype(np.float32), (0, 0), 2.5)[..., None]
    fillc = num / np.maximum(den, 1e-4)
    a = C.feather(shine, 0.8)[..., None] * 0.9
    out[y0:y1, x0:x1] = sub * (1 - a) + fillc * a
    return np.clip(np.rint(out), 0, 255).astype(np.uint8), int(shine.sum())


# ------------------------------------------------------------------ shoulder / elbow blush
BODY_BLUSH = {
 # (roi, base-skin sample points). Skin only; tee pixels (and a 3 px margin) are never touched.
 'front': [((612, 545, 730, 652), [(905, 575), (930, 600), (960, 640)]),
           ((945, 545, 1070, 652), [(905, 575), (930, 600), (960, 640)]),
           ((460, 810, 612, 988), [(905, 575), (930, 600), (600, 830)]),
           ((1065, 820, 1216, 982), [(905, 575), (930, 600), (600, 830)])],
 'hisleft': [((825, 530, 972, 667), [(860, 530), (905, 850), (930, 1080)]),
             ((853, 842, 970, 1050), [(860, 530), (905, 850), (930, 1080)])],
}


def body_blush(img, can, view, frac, rg_lo=40, rg_hi=56):
    """Remove `frac` of the smooth redness above the base skin in the shoulder and elbow boxes."""
    out = img.copy()
    f = can.astype(np.int32)
    R, G, B = f[..., 0], f[..., 1], f[..., 2]
    skin = C.skinmask_wide(can)
    import guards
    teeish = ~C.skinmask(can)
    no = C.dilate(teeish & ~skin, 3)
    L = C.lum(can)
    hl = L > 225                                           # white highlight spots stay
    info = []
    for roi, pts in BODY_BLUSH[view]:
        x0, y0, x1, y1 = roi
        region = np.zeros(skin.shape, bool); region[y0:y1, x0:x1] = True
        spots = (L < cv2.GaussianBlur(L, (0, 0), 4) - 9) & region
        apply = region & skin & ~no & ~C.dilate(hl, 2)
        sense = apply & ~C.dilate(spots, 1)
        yy2, xx2 = np.mgrid[y0:y1, x0:x1]
        dist = np.minimum.reduce([xx2 - x0, x1 - 1 - xx2, yy2 - y0, y1 - 1 - yy2]).astype(np.float32)
        ramp = np.zeros(skin.shape, np.float32); ramp[y0:y1, x0:x1] = np.clip(dist / 10.0, 0, 1)
        am = C.feather(apply, 0.7) * ramp * apply
        base = P.sample(can, pts, r=2)
        out, gate = P.reduce_redness(out, roi, am, sense, base, frac, sigma=7, rg_lo=rg_lo, rg_hi=rg_hi)
        info.append(dict(roi=roi, base=[round(float(v), 1) for v in base], px=int((am > 0).sum())))
    return out, info
