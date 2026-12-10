"""Trial C, part 4: rebuild hard-surface items (piercings, spikes, studs, rings, buckle) as clean
anti-aliased geometry. Silhouette: segmented from the art at 2x, then fitted (ellipse / ring / polygon /
smoothed blob / rectangle frame). Shading: a smooth fit of the art's own colours inside the shape
(no new texture), a rim term, and the existing highlight(s) redrawn as crisp small ellipses."""
import numpy as np, cv2
from scipy import ndimage as ndi
from skimage.color import rgb2lab
from c_base import lum

SS = 8  # supersampling for shape coverage

def cover(draw, H, W):
    can = np.zeros((H * SS, W * SS), np.uint8); draw(can)
    return cv2.resize(can.astype(np.float32) / 255., (W, H), interpolation=cv2.INTER_AREA)

def P(xy):  # 2x px (x,y) -> fixed point on the supersampled canvas (shift 4)
    return np.round((np.asarray(xy, float) + 0.5) * SS * 16 - 8).astype(np.int32)  # pixel centres at +0.5

def draw_ellipse(c, axes, ang):
    def f(can):
        cv2.ellipse(can, tuple(P(c).tolist()), tuple(np.round(np.asarray(axes) * SS * 16).astype(int).tolist()),
                    ang, 0, 360, 255, -1, cv2.LINE_8, 4)
    return f

def draw_poly(pts):
    def f(can): cv2.fillPoly(can, [P(pts).reshape(-1, 1, 2)], 255, cv2.LINE_8, 4)
    return f

def segment(img2, box2, seed2, exclude=None, smooth=1.0, mode='auto'):
    """soft two-class split (item vs its surround) inside box2 at 2x. Returns a bool mask (full size)
    of the connected item containing seed2, and the soft score."""
    x0, y0, x1, y1 = box2
    sub = img2[y0:y1, x0:x1]
    lab = rgb2lab(np.clip(sub, 0, 255) / 255.)
    h, w = lab.shape[:2]
    ring = np.zeros((h, w), bool); ring[:2] = ring[-2:] = True; ring[:, :2] = ring[:, -2:] = True
    sy, sx = seed2[1] - y0, seed2[0] - x0
    yy, xx = np.mgrid[0:h, 0:w]
    core = (yy - sy) ** 2 + (xx - sx) ** 2 <= 4
    ex = exclude[y0:y1, x0:x1] if exclude is not None else np.zeros((h, w), bool)
    # 2-class k-means in Lab (chroma weighted up), initialised from the seed and the box border
    X = lab.reshape(-1, 3) * np.array([1.0, 1.6, 1.6])
    m1 = X[core.ravel()].mean(0); m0 = X[(ring & ~ex).ravel()].mean(0) if (ring & ~ex).any() else X[ring.ravel()].mean(0)
    sur_extra = None
    for _ in range(10):
        d1 = np.linalg.norm(X - m1, axis=1); d0 = np.linalg.norm(X - m0, axis=1)
        a = d1 < d0
        if a.sum() < 3: break
        m1 = X[a].mean(0); m0 = X[~a].mean(0)
    score = (d0 / (d0 + d1 + 1e-6)).reshape(h, w)
    score = ndi.gaussian_filter(score, smooth)
    m = (score > 0.5) & ~ex
    lb, n = ndi.label(m)
    sid = lb[int(sy), int(sx)]
    if sid == 0:
        dd = ndi.distance_transform_edt(lb == 0, return_indices=True)[1]
        sid = lb[dd[0][int(sy), int(sx)], dd[1][int(sy), int(sx)]]
    m = ndi.binary_fill_holes(lb == sid) if mode != 'ring' else (lb == sid)
    full = np.zeros(img2.shape[:2], bool); full[y0:y1, x0:x1] = m
    sc = np.zeros(img2.shape[:2], np.float32); sc[y0:y1, x0:x1] = score
    return full, sc

def contour_of(mask):
    cs, _ = cv2.findContours(mask.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    return max(cs, key=cv2.contourArea)[:, 0, :].astype(float)

def fourier_smooth(cnt, keep):
    z = cnt[:, 0] + 1j * cnt[:, 1]
    F = np.fft.fft(z); n = len(F)
    F[keep + 1:n - keep] = 0
    s = np.fft.ifft(F)
    return np.stack([s.real, s.imag], 1)

def fit_colour(img2, inside, basis, excl):
    use = inside & ~excl
    if use.sum() < 8: use = inside
    A = np.stack([b[use] for b in basis], 1)
    Y = img2[use]
    coef = np.linalg.lstsq(A, Y, rcond=None)[0]
    for _ in range(2):
        r = np.abs(A @ coef - Y).sum(1); keep = r < 2.5 * np.median(r) + 6
        coef = np.linalg.lstsq(A[keep], Y[keep], rcond=None)[0]
    Af = np.stack([b.ravel() for b in basis], 1)
    return (Af @ coef).reshape(img2.shape), coef

def highlights(img2, inside, fitL, max_n=1, min_peak=14):
    """bright spots of the art above the smooth fit -> list of (centre, axes, angle, colour)"""
    L = lum(img2); dl = np.where(inside, L - fitL, -1e3)
    dls = ndi.gaussian_filter(np.where(inside, dl, 0), 0.6)
    out = []
    pk = dls.max()
    if pk < min_peak: return out
    reg = inside & (dls > 0.5 * pk)
    lb, n = ndi.label(reg)
    comps = sorted(range(1, n + 1), key=lambda i: -dls[lb == i].max())[:max_n]
    for i in comps:
        m = lb == i
        if dls[m].max() < max(min_peak, 0.45 * pk) or m.sum() < 2: continue
        ys, xs = np.where(m); wts = dls[m] - 0.5 * pk + 1
        cy, cx = np.average(ys, weights=wts), np.average(xs, weights=wts)
        C = np.cov(np.stack([xs - cx, ys - cy]), aweights=wts) + np.eye(2) * 0.25
        ev, evec = np.linalg.eigh(C)
        axes = 1.5 * np.sqrt(np.maximum(ev[::-1], 0.3))   # core of the bright spot
        ang = np.degrees(np.arctan2(evec[1, 1], evec[0, 1]))
        col = np.percentile(img2[m], 85, axis=0)
        out.append(((cx, cy), axes, ang, col))
    return out

def rebuild(img2, ref2, item, exclude=None):
    """img2: current 2x picture (to paint into); ref2: clamped cubic 2x of the original (to measure).
    item: dict(kind, box (final 1x), seed (final 1x), off (window origin 1x)).
    Returns (alpha, colour, zone, info)."""
    H, W = img2.shape[:2]
    ox, oy = item['off']
    bx = [(item['box'][0] - ox) * 2, (item['box'][1] - oy) * 2, (item['box'][2] - ox) * 2, (item['box'][3] - oy) * 2]
    pad = item.get('pad', 4)
    bx = [max(bx[0] - pad, 0), max(bx[1] - pad, 0), min(bx[2] + pad, W), min(bx[3] + pad, H)]
    sd = ((item['seed'][0] - ox) * 2, (item['seed'][1] - oy) * 2)
    kind = item['kind']
    if kind == 'frame' and 'outer' in item:   # manual rectangle frame (black-on-black buckle: no reliable split)
        def R(r): return (np.asarray(r, float).reshape(2, 2) - [ox, oy]) * 2
        o_, i_ = R(item['outer']), R(item['inner'])
        def rrect(r, rad):
            def f(can):
                (xa, ya), (xb, yb) = r
                t = np.zeros_like(can)
                cv2.rectangle(t, tuple(P((xa + rad, ya)).tolist()), tuple(P((xb - rad, yb)).tolist()), 255, -1, cv2.LINE_8, 4)
                cv2.rectangle(t, tuple(P((xa, ya + rad)).tolist()), tuple(P((xb, yb - rad)).tolist()), 255, -1, cv2.LINE_8, 4)
                for cx_, cy_ in [(xa + rad, ya + rad), (xb - rad, ya + rad), (xa + rad, yb - rad), (xb - rad, yb - rad)]:
                    cv2.circle(t, tuple(P((cx_, cy_)).tolist()), int(round(rad * SS * 16)), 255, -1, cv2.LINE_8, 4)
                can |= t
            return f
        ao = cover(rrect(o_, item.get('rad', 3) * 2), H, W); ai = cover(rrect(i_, item.get('rad_in', 1.5) * 2), H, W)
        m = (ao - ai) > 0.5; score = m.astype(np.float32)
    else:
        m, score = segment(ref2, bx, sd, exclude, mode=kind)
    if 'clip' in item:  # restrict to a polygon (final 1x coords) when the item touches look-alike neighbours
        cp = (np.asarray(item['clip'], float) - [ox, oy]) * 2
        m &= cover(draw_poly(cp), H, W) > 0.5
        lb, n = ndi.label(m); 
        if n > 1: m = lb == (np.argmax(ndi.sum(m, lb, range(1, n + 1))) + 1)
    info = dict(kind=kind, name=item['name'], seg_area_2x=int(m.sum()))
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    if kind in ('sphere', 'blob', 'cone', 'bar'):
        cnt = contour_of(m)
        if kind == 'sphere':
            (cx, cy), (a1, a2), ang = cv2.fitEllipse(cnt.astype(np.float32))
            # equal-area correction (fitEllipse on the pixel contour runs ~0.5 px wide)
            k = np.sqrt(m.sum() / (np.pi * a1 * a2 / 4 + 1e-6)); a1 *= k; a2 *= k
            if item.get('round', True):
                r = np.sqrt(a1 * a2) / 2; a1 = a2 = 2 * r
            alpha = cover(draw_ellipse((cx, cy), (a1 / 2, a2 / 2), ang), H, W)
            info.update(centre_1x=[round(cx / 2 + ox, 2), round(cy / 2 + oy, 2)], diam_1x=[round(a1 / 2, 2), round(a2 / 2, 2)])
            u = (xx - cx) / (a1 / 2); v = (yy - cy) / (a2 / 2)
        elif kind == 'blob':
            sm = fourier_smooth(cnt, item.get('harm', 8))
            alpha = cover(draw_poly(sm), H, W)
            cy, cx = ndi.center_of_mass(m); s = np.sqrt(m.sum() / np.pi)
            u = (xx - cx) / s; v = (yy - cy) / s
            info.update(centre_1x=[round(cx / 2 + ox, 2), round(cy / 2 + oy, 2)])
        elif kind in ('cone', 'bar'):
            hull = cv2.convexHull(cnt.astype(np.float32))[:, 0, :]
            eps = item.get('eps', 1.6)
            poly = cv2.approxPolyDP(hull.reshape(-1, 1, 2), eps, True)[:, 0, :].astype(float)
            alpha = cover(draw_poly(poly), H, W)
            cy, cx = ndi.center_of_mass(m); s = np.sqrt(m.sum() / np.pi)
            u = (xx - cx) / s; v = (yy - cy) / s
            info.update(centre_1x=[round(cx / 2 + ox, 2), round(cy / 2 + oy, 2)], n_vertices=len(poly))
            if kind == 'cone':
                tip = np.asarray(item['tip'], float); tip = (tip - [ox, oy]) * 2
                # snap tip to nearest polygon vertex
                vi = np.argmin(np.hypot(*(poly - tip).T)); tip = poly[vi]
                ax = np.array([cx, cy]) - tip; ax /= np.linalg.norm(ax)
                sdist = ((xx - tip[0]) * ax[1] - (yy - tip[1]) * ax[0])   # signed distance from the axis
                info.update(tip_1x=[round(tip[0] / 2 + ox, 2), round(tip[1] / 2 + oy, 2)])
    elif kind in ('ring', 'frame'):
        filled = ndi.binary_fill_holes(m)
        hole = filled & ~m
        hl, hn = ndi.label(hole)
        if hn: hole = hl == (np.argmax(ndi.sum(hole, hl, range(1, hn + 1))) + 1)
        co = contour_of(filled)
        if kind == 'ring':
            (cx, cy), (a1, a2), ang = cv2.fitEllipse(co.astype(np.float32))
            k = np.sqrt(filled.sum() / (np.pi * a1 * a2 / 4)); a1 *= k; a2 *= k
            outer = draw_ellipse((cx, cy), (a1 / 2, a2 / 2), ang)
            info.update(centre_1x=[round(cx / 2 + ox, 2), round(cy / 2 + oy, 2)], outer_1x=[round(a1 / 2, 2), round(a2 / 2, 2)])
            if hole.sum() >= 6:
                ci = contour_of(hole)
                (hx, hy), (b1, b2), bang = cv2.fitEllipse(ci.astype(np.float32)) if len(ci) >= 5 else ((cx, cy), (2, 2), ang)
                k = np.sqrt(hole.sum() / (np.pi * b1 * b2 / 4)); b1 *= k; b2 *= k
                inner = draw_ellipse((hx, hy), (b1 / 2, b2 / 2), bang)
                alpha = np.clip(cover(outer, H, W) - cover(inner, H, W), 0, 1)
                info.update(hole_1x=[round(b1 / 2, 2), round(b2 / 2, 2)])
            else:
                alpha = cover(outer, H, W)
            th = np.radians(ang)
            dx, dy = xx - cx, yy - cy
            u_ = (dx * np.cos(th) + dy * np.sin(th)) / (a1 / 2); v_ = (-dx * np.sin(th) + dy * np.cos(th)) / (a2 / 2)
            rr = np.hypot(u_, v_); phi = np.arctan2(v_, u_)
        elif 'outer' in item:
            alpha = np.clip(ao - ai, 0, 1)
            cx, cy = o_.mean(0); s = (o_[1] - o_[0]).max() / 2
            u = (xx - cx) / s; v = (yy - cy) / s
            info.update(outer_1x=item['outer'], inner_1x=item['inner'])
        else:  # frame
            ro = cv2.minAreaRect(co.astype(np.float32))
            outer = draw_poly(cv2.boxPoints(ro))
            alpha_o = cover(outer, H, W)
            if hole.sum() >= 6:
                ri = cv2.minAreaRect(contour_of(hole).astype(np.float32))
                alpha = np.clip(alpha_o - cover(draw_poly(cv2.boxPoints(ri)), H, W), 0, 1)
                info.update(hole_rect_1x=[round(ri[0][0] / 2 + ox, 1), round(ri[0][1] / 2 + oy, 1), round(ri[1][0] / 2, 1), round(ri[1][1] / 2, 1), round(ri[2], 1)])
            else:
                alpha = alpha_o
            cx, cy = ro[0]; s = max(ro[1]) / 2
            u = (xx - cx) / s; v = (yy - cy) / s
            info.update(outer_rect_1x=[round(cx / 2 + ox, 1), round(cy / 2 + oy, 1), round(ro[1][0] / 2, 1), round(ro[1][1] / 2, 1), round(ro[2], 1)])
    inside = alpha > 0.5
    # distance to the shape edge, for the rim term
    dist = ndi.distance_transform_edt(inside)
    rim = np.exp(-np.maximum(dist - 0.5, 0) / 1.5)
    fitmask = inside & (dist >= 1.0)
    one = np.ones((H, W), np.float32)
    if kind == 'ring':
        basis = [one, np.cos(phi), np.sin(phi), np.cos(2 * phi), np.sin(2 * phi), rr, rr * rr, rr * np.cos(phi), rr * np.sin(phi), rim]
    elif kind == 'cone':
        f = (sdist > 0).astype(np.float32)
        basis = [one, u, v, f, f * u, f * v, rim]
    else:
        basis = [one, u, v, u * u, v * v, u * v, rim]
    L = lum(ref2)
    # exclude current bright spots from the fit (they are redrawn as highlights)
    Lm = np.where(fitmask, L, np.nan)
    excl = fitmask & (L > np.nanpercentile(Lm, 90) + 4) if fitmask.any() else np.zeros_like(fitmask)
    col, coef = fit_colour(ref2, fitmask if fitmask.sum() > 10 else inside, basis, excl)
    if item.get('shade', 'art') == 'art':
        # the art's own shading (sharpened base), extended inward-out from pixels well inside the old item,
        # so no surround colour bleeds into the new clean edge; a 3x3 median removes the mush
        trusted = ndi.binary_erosion(m, iterations=2) & inside
        if trusted.sum() < 6: trusted = m & inside
        _, (iy, ix) = ndi.distance_transform_edt(~trusted, return_indices=True)
        art = img2[iy, ix]
        art = cv2.medianBlur(np.clip(art, 0, 255).astype(np.uint8), 3).astype(np.float32)
        if item.get('neutral', False):
            Lc = lum(art)[..., None]; art = Lc * 0.6 + art * 0.4
        col = art
        hls = highlights(ref2, inside & (dist >= 0.5), lum(fit_colour(ref2, fitmask if fitmask.sum() > 10 else inside, basis, excl)[0]), max_n=item.get('n_hl', 1))
        for (c, axes, ang, hc) in hls:
            a_h = cover(draw_ellipse(c, (max(axes[0] / 2, 0.8), max(axes[1] / 2, 0.6)), ang), H, W)
            a_h = ndi.gaussian_filter(a_h, 0.35) * inside
            col = col * (1 - a_h[..., None]) + hc * a_h[..., None]
        info['highlights'] = [dict(centre_1x=[round(c[0] / 2 + ox, 1), round(c[1] / 2 + oy, 1)], axes_1x=[round(a[0] / 2, 2), round(a[1] / 2, 2)]) for c, a, _, _ in hls]
        old = ndi.binary_dilation(m | (score > 0.35) & ndi.binary_dilation(m, iterations=3), iterations=2)
        zone = old | (alpha > 0.01)
        info['seg_mask_bbox_2x'] = list(map(int, [*np.where(m)[1][[0]], 0])) if False else None
        return alpha.astype(np.float32), np.clip(col, 0, 255).astype(np.float32), zone, info
    if kind == 'cone':
        # crisp facet boundary: recompute both facet colours and blend with a 0.7 px AA ramp
        c1_ = np.stack([b for b in [one, u, v, one, u, v, rim]], -1) @ coef
        c0_ = np.stack([b for b in [one, u, v, 0 * one, 0 * u, 0 * v, rim]], -1) @ coef
        wf = np.clip(0.5 + sdist / 0.7, 0, 1)[..., None]
        col = c0_ * (1 - wf) + c1_ * wf
    if item.get('neutral', False):   # remove a skin-pink cast: keep lightness, take chroma from the item's own grey
        Lc = lum(col)[..., None]; col = Lc * np.ones(3)[None, None] * 0.6 + col * 0.4
    hls = highlights(ref2, inside & (dist >= 0.5), lum(col), max_n=item.get('n_hl', 1))
    for (c, axes, ang, hc) in hls:
        a_h = cover(draw_ellipse(c, (max(axes[0] / 2, 0.8), max(axes[1] / 2, 0.6)), ang), H, W)
        a_h = ndi.gaussian_filter(a_h, 0.35) * inside
        col = col * (1 - a_h[..., None]) + hc * a_h[..., None]
    info['highlights'] = [dict(centre_1x=[round(c[0] / 2 + ox, 1), round(c[1] / 2 + oy, 1)], axes_1x=[round(a[0] / 2, 2), round(a[1] / 2, 2)]) for c, a, _, _ in hls]
    old = ndi.binary_dilation(m | (score > 0.35) & ndi.binary_dilation(m, iterations=3), iterations=2)
    zone = old | (alpha > 0.01)
    return alpha.astype(np.float32), np.clip(col, 0, 255).astype(np.float32), zone, info

def apply_items(img2, ref2, items, exclude=None):
    """rebuild items in order (later items sit on top). Old smeared pixels around each item are
    inpainted from the surround first, so no grey halo is left outside the clean shape."""
    out = img2.copy(); infos = []
    built = []
    zone_all = np.zeros(img2.shape[:2], bool)
    for it in items:
        a, c, z, info = rebuild(out, ref2, it, exclude)
        built.append((a, c)); zone_all |= z; infos.append(info)
    alpha_all = np.zeros(img2.shape[:2], np.float32)
    for a, _ in built: alpha_all = np.maximum(alpha_all, a)
    inp_zone = zone_all & (alpha_all < 0.99)
    U8 = np.clip(out, 0, 255).astype(np.uint8)
    under = cv2.inpaint(U8, ndi.binary_dilation(zone_all, iterations=1).astype(np.uint8), 5, cv2.INPAINT_TELEA).astype(np.float32)
    zf = ndi.gaussian_filter(zone_all.astype(np.float32), 0.7)[..., None]
    out = out * (1 - zf) + under * zf
    for a, c in built:
        out = out * (1 - a[..., None]) + c * a[..., None]
    return out, infos, zone_all, alpha_all
