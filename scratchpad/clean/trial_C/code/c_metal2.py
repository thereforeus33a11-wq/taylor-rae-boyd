"""Trial C, part 4 (final version): hard-surface items rebuilt from explicit clean geometry measured
on the art (8-14x gridded zooms, trial_C/look/g_*.png), anti-aliased at 8x supersampling.
Shading comes from the art itself: the item's own pixels well inside the new edge, pushed out to the
edge (so no skin/strap colour bleeds in), median-cleaned, with the art's existing highlight(s) redrawn
as crisp small ellipses. The old smeared halo around each item is inpainted from its surround."""
import numpy as np, cv2
from scipy import ndimage as ndi
from c_base import lum
from c_metal import cover, draw_ellipse, draw_poly, P, SS, fit_colour, highlights

def catmull(pts, n=12):
    pts = np.asarray(pts, float); out = []
    N = len(pts)
    for i in range(N):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % N], pts[(i + 2) % N]
        t = np.linspace(0, 1, n, endpoint=False)[:, None]
        out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t ** 2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    return np.concatenate(out)

def shape_alpha(it, H, W, ox, oy):
    T = lambda p: (np.asarray(p, float) - [ox, oy]) * 2          # final 1x -> window 2x
    k = it['kind']
    if k == 'sphere':
        return cover(draw_ellipse(T(it['c']), (it['rx'] * 2, it['ry'] * 2), it.get('ang', 0)), H, W)
    if k == 'ring':
        a = cover(draw_ellipse(T(it['c']), (it['rx'] * 2, it['ry'] * 2), it.get('ang', 0)), H, W)
        b = cover(draw_ellipse(T(it['ci']), (it['rxi'] * 2, it['ryi'] * 2), it.get('ang', 0)), H, W)
        return np.clip(a - b, 0, 1)
    if k == 'tri':
        return cover(draw_poly(T(it['pts'])), H, W)
    if k == 'spline':
        return cover(draw_poly(T(catmull(it['pts']))), H, W)
    if k == 'cone':
        tip = T(it['tip']); c = T(it['c']); rx, ry = it['rx'] * 2, it['ry'] * 2
        th = np.linspace(0, 2 * np.pi, 720, endpoint=False)
        E = np.stack([c[0] + rx * np.cos(th), c[1] + ry * np.sin(th)], 1)
        ax = c - tip; base_ang = np.arctan2(ax[1], ax[0])
        rel = (np.arctan2(E[:, 1] - tip[1], E[:, 0] - tip[0]) - base_ang + np.pi) % (2 * np.pi) - np.pi
        t1, t2 = E[np.argmin(rel)], E[np.argmax(rel)]
        def f(can):
            draw_ellipse(c, (rx, ry), 0)(can); draw_poly(np.array([tip, t1, t2]))(can)
        return cover(f, H, W)
    if k == 'frame':
        from c_metal import rebuild  # reuse the manual rounded-rectangle frame
        raise RuntimeError

def rrect_alpha(o, rad, H, W, ox, oy):
    (xa, ya, xb, yb) = [(v - (ox if i % 2 == 0 else oy)) * 2 for i, v in enumerate(o)]; rad *= 2
    def f(can):
        t = np.zeros_like(can)
        cv2.rectangle(t, tuple(P((xa + rad, ya)).tolist()), tuple(P((xb - rad, yb)).tolist()), 255, -1, cv2.LINE_8, 4)
        cv2.rectangle(t, tuple(P((xa, ya + rad)).tolist()), tuple(P((xb, yb - rad)).tolist()), 255, -1, cv2.LINE_8, 4)
        for cx_, cy_ in [(xa + rad, ya + rad), (xb - rad, ya + rad), (xa + rad, yb - rad), (xb - rad, yb - rad)]:
            cv2.circle(t, tuple(P((cx_, cy_)).tolist()), int(round(rad * SS * 16)), 255, -1, cv2.LINE_8, 4)
        can |= t
    return cover(f, H, W)

def item_alpha(it, H, W, ox, oy):
    if it['kind'] == 'frame':
        return np.clip(rrect_alpha(it['outer'], it['rad'], H, W, ox, oy) - rrect_alpha(it['inner'], it['rad_in'], H, W, ox, oy), 0, 1)
    if it['kind'] == 'bar':
        return rrect_alpha(it['rect'], it['rad'], H, W, ox, oy)
    return shape_alpha(it, H, W, ox, oy)

def apply_items2(img2, ref2, items, ox, oy):
    H, W = img2.shape[:2]
    built = []; infos = []
    zone_all = np.zeros((H, W), bool)
    for it in items:
        a = item_alpha(it, H, W, ox, oy)
        inside = a > 0.5
        dist = ndi.distance_transform_edt(inside)
        trusted = dist >= it.get('trust', 2.0)
        if trusted.sum() < 6: trusted = dist >= 1
        _, (iy, ix) = ndi.distance_transform_edt(~trusted, return_indices=True)
        col = img2[iy, ix]
        col = cv2.medianBlur(np.clip(col, 0, 255).astype(np.uint8), 3)
        col = cv2.bilateralFilter(col, 5, 18, 2.0).astype(np.float32)
        if it.get('neutral'):
            Lc = lum(col)[..., None]; col = Lc * 0.65 + col * 0.35
        # highlight(s): bright spots of the art above a smooth fit of the item, redrawn crisp
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        cy, cx = ndi.center_of_mass(inside); s = np.sqrt(inside.sum() / np.pi) + 1e-3
        u, v = (xx - cx) / s, (yy - cy) / s; one = np.ones_like(u)
        L = lum(ref2); fm = inside & (dist >= 1)
        excl = fm & (L > np.percentile(L[fm], 90) + 4) if fm.sum() > 10 else np.zeros_like(fm)
        fit, _ = fit_colour(ref2, fm if fm.sum() > 10 else inside, [one, u, v, u * u, v * v, u * v], excl)
        hls = highlights(ref2, inside & (dist >= 0.5), lum(fit), max_n=it.get('n_hl', 1), min_peak=it.get('hl_min', 14))
        for (c, axes, ang, hc) in hls:
            ah = cover(draw_ellipse(c, (max(axes[0] / 2, 0.8), max(axes[1] / 2, 0.6)), ang), H, W)
            ah = ndi.gaussian_filter(ah, 0.35) * a
            col = col * (1 - ah[..., None]) + hc * ah[..., None]
        zone = ndi.binary_dilation(a > 0.01, iterations=it.get('halo', 3))
        zone_all |= zone
        built.append((a, col))
        info = {k: v for k, v in it.items() if k not in ('off',)}
        info['highlights_1x'] = [[round(c[0] / 2 + ox, 1), round(c[1] / 2 + oy, 1), round(ax_[0] / 2, 2), round(ax_[1] / 2, 2)] for c, ax_, _, _ in hls]
        info['area_1x'] = round(float(a.sum()) / 4, 1)
        infos.append(info)
    if not built: return img2, infos, zone_all, np.zeros((H, W), np.float32)
    alpha_all = np.max(np.stack([a for a, _ in built]), 0)
    U8 = np.clip(img2, 0, 255).astype(np.uint8)
    under = cv2.inpaint(U8, ndi.binary_dilation(zone_all & (alpha_all < 0.999), iterations=1).astype(np.uint8), 5, cv2.INPAINT_TELEA).astype(np.float32)
    zf = ndi.gaussian_filter((zone_all & (alpha_all < 0.999)).astype(np.float32), 0.7)[..., None]
    out = img2 * (1 - zf) + under * zf
    for a, c in built:
        out = out * (1 - a[..., None]) + c * a[..., None]
    return out, infos, zone_all, alpha_all
