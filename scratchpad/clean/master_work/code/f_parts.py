"""Method F parts: D's metal step with three fixes, and a crisp re-render of the outline band.
Fixes to the metal step (d_parts.metal):
 1. the halo under each item is inpainted only from pixels OUTSIDE the item (D's inpaint mask left the item's own
    dark interior as a source, which smeared a soft dark ring back around the new crisp edge);
 2. a wider halo on skin (the art's blur reaches ~2.5 px at 1x = 5 px at 2x);
 3. a highlight is never brighter than the art's own brightest pixel in that highlight (buckle corners)."""
import sys, numpy as np, cv2
from scipy import ndimage as ndi
CL = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean'
sys.path.insert(0, CL + '/trial_D/code'); sys.path.insert(0, CL + '/trial_C/code')
from c_base import lum
from c_metal import cover, draw_ellipse, fit_colour, highlights
from c_metal2 import item_alpha
from d_parts import ss, rerender_edges_t
import os
DEBUG = os.environ.get('FDEBUG')


def item_bbox(it):
    """rough 1x bbox of an item (for window filtering)"""
    k = it['kind']
    if k in ('sphere', 'ring'):
        c = it['c']; r = max(it['rx'], it['ry'])
        return c[0] - r, c[1] - r, c[0] + r, c[1] + r
    if k in ('tri', 'spline'):
        p = np.asarray(it['pts']); return p[:, 0].min(), p[:, 1].min(), p[:, 0].max(), p[:, 1].max()
    if k == 'cone':
        p = np.array([it['tip'], it['c']]); r = max(it['rx'], it['ry'])
        return p[:, 0].min() - r, p[:, 1].min() - r, p[:, 0].max() + r, p[:, 1].max() + r
    if k == 'frame':
        return it['outer']
    if k == 'bar':
        return it['rect']


def metal_f(R, ref2, srcs, items, ox, oy):
    H, W = R.shape[:2]
    built = []; infos = []; zone_all = np.zeros((H, W), bool); body_all = np.zeros((H, W), bool)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    for it in items:
        a = item_alpha(it, H, W, ox, oy)
        if a.max() < 0.5: continue
        inside = a > 0.5
        dist = ndi.distance_transform_edt(inside)
        trusted = dist >= it.get('trust', 2.0)
        if trusted.sum() < 6: trusted = dist >= 1
        _, (iy, ix) = ndi.distance_transform_edt(~trusted, return_indices=True)
        src = srcs[it.get('src', 'cugan')]
        col = src[iy, ix]
        col = cv2.GaussianBlur(col, (0, 0), it.get('smooth', 0.6))
        if it.get('neutral'):
            Lc = lum(col)[..., None]; col = Lc * 0.65 + col * 0.35
        cy, cx = ndi.center_of_mass(inside); s = np.sqrt(inside.sum() / np.pi) + 1e-3
        u, v = (xx - cx) / s, (yy - cy) / s; one = np.ones_like(u)
        L = lum(ref2); fm = inside & (dist >= 1)
        excl = fm & (L > np.percentile(L[fm], 90) + 4) if fm.sum() > 10 else np.zeros_like(fm)
        fit, _ = fit_colour(ref2, fm if fm.sum() > 10 else inside, [one, u, v, u * u, v * v, u * v], excl)
        hls = highlights(ref2, inside & (dist >= 0.5), lum(fit), max_n=it.get('n_hl', 1), min_peak=it.get('hl_min', 14))
        Ls = ndi.gaussian_filter(lum(np.where(inside[..., None], src, col)), 0.5)
        fitS, _ = fit_colour(col, fm if fm.sum() > 10 else inside, [one, u, v, u * u, v * v, u * v],
                             fm & (Ls > np.percentile(Ls[fm], 90) + 4) if fm.sum() > 10 else np.zeros_like(fm))
        dl = np.where(inside, Ls - lum(fitS), 0)
        hl_a = np.zeros((H, W), np.float32)
        for (c, axes, ang, hc) in hls:
            near = cover(draw_ellipse(c, (axes[0] / 2 + 4, axes[1] / 2 + 4), ang), H, W) > 0
            lb_, n_ = ndi.label((dl > 0) & near & inside)
            if n_ == 0: continue
            pk = dl[near & inside].max()
            if pk < 8: continue
            m = ss(dl, 0.40 * pk, 0.62 * pk) * near * a
            m = ndi.gaussian_filter(m, 0.3)
            reg = m > 0.5
            if reg.sum() < 1: continue
            zone_h = near & inside & (dl > 0)
            lift = float(dl[zone_h].sum()) / max(float(m.sum()), 1e-3)
            hcol = np.clip(fitS[reg].mean(0) + lift, 0, 255)
            # fix 3: never brighter than the art's own brightest pixel in this highlight
            Lr = lum(ref2); zr = near & inside
            # the art's highlight core (above half its peak over the body fit): its mean brightness is the cap
            ex = Lr - lum(fit); pkx = ex[zr].max()
            core = zr & (ex > 0.5 * pkx)
            capL = float(Lr[core].mean()) if core.any() else float(Lr[zr].max())
            cap = np.array([capL])
            sc = min(1.0, capL / max(float(lum(hcol[None])[0]), 1e-3))
            hcol = np.minimum(hcol * sc, np.percentile(col[reg], 95, axis=0) + 10)
            # and never more total light than the art's highlight (above its smooth body fit)
            ex_o = float(np.clip(Lr - lum(fit), 0, None)[zr].sum())
            ex_n = float((m * np.clip(float(lum(hcol[None])[0]) - lum(col), 0, None)).sum())
            if ex_n > ex_o > 0: m = m * (ex_o / ex_n)
            if DEBUG: print(it['name'], 'core cap', round(capL), 'hcol', np.round(hcol), 'ex_o', round(ex_o), 'ex_n', round(ex_n), flush=True)
            col = col * (1 - m[..., None]) + hcol * m[..., None]
            hl_a = np.maximum(hl_a, m)
        zone = ndi.binary_dilation(a > 0.01, iterations=it.get('halo', 5))
        zone_all |= zone; body_all |= a > 0.01
        built.append((a, col))
        info = {k: v for k, v in it.items()}
        info['highlights_1x'] = [[round(c[0] / 2 + ox, 1), round(c[1] / 2 + oy, 1), round(ax_[0] / 2, 2), round(ax_[1] / 2, 2)] for c, ax_, _, _ in hls]
        infos.append(info)
    if not built: return R, infos, zone_all, np.zeros((H, W), np.float32)
    alpha_all = np.max(np.stack([a for a, _ in built]), 0)
    U8 = np.clip(R, 0, 255).astype(np.uint8)
    # fix 1: inpaint item body + halo together, so only pixels outside the item feed the halo
    mask = ndi.binary_dilation(zone_all | body_all, iterations=1)
    under = cv2.inpaint(U8, mask.astype(np.uint8), 5, cv2.INPAINT_TELEA).astype(np.float32)
    zf = ndi.gaussian_filter((zone_all & (alpha_all < 0.999)).astype(np.float32), 0.7)
    zf = np.maximum(zf, (alpha_all >= 0.999).astype(np.float32))[..., None]
    out = R * (1 - zf) + under * zf
    for a, c in built:
        out = out * (1 - a[..., None]) + c * a[..., None]
    return out, infos, zone_all, alpha_all


def crisp_band(X, ref2, band_zone2, r=4):
    """Outline band: C's two-colour edge re-render (transition pixels only, the 0.5 crossing kept in place),
    applied only in the band and its two edges. Same band, same position, a short ramp instead of a smear."""
    out, g = rerender_edges_t(X, ref2, band_zone2, r, c_lo=40, c_hi=70, ramp=1.0)
    return out, g
