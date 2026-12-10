"""Step 5 (clothed only): frontal visor and its cast shadow, one face for both.

The head of the clothed image (allowed mask, rows above 300) is rebuilt from
the finished bare head (work/nm_bare.png), so both images have the same face:
  1. Visor: v14's own clothed visor, image-right half (x >= 800, the half
     that shows no side band), plus its exact pixel mirror (i -> 1599 - i).
     The crown peak and the brim are centred on x = 800 and the brim tips
     are level. The visor's outer anti-aliased ring is kept as a true alpha
     edge (unmixed against the bare hair under it), so it sits cleanly on
     the image-left hair as well.
  2. Cast shadow: v14's shadow shape (where clothed and bare v14 differ,
     outside the visor) on the image-right half, mirrored to the left, so
     the shadow edge is symmetric and level. The shadow colour is v14's own:
     a per-channel tone curve measured from v14 bare -> clothed pixel pairs
     inside the shadow (binned medians, monotone).
  3. Hair that the old image-left brim tip covered comes from the bare head
     (v14's own hair pixels there), shaded where the new shadow falls.

Input: work/nm_bare.png, work/nm_clothed.png. Output: work/vis_clothed.png.
"""
import numpy as np
from scipy import ndimage as ndi
from common import *

INK = np.array([16.0, 9.0, 9.0])
ZONE_Y = 300


def visor_masks(vc, vb):
    R, G, B = vc[..., 0], vc[..., 1], vc[..., 2]
    red = (R - G > 85) & (G < 110) & (R - B > 40)    # visor red (not skin)
    zone = np.zeros(red.shape, bool)
    zone[100:250, 620:980] = True
    redf = ndi.binary_fill_holes(ndi.binary_closing(red & zone, iterations=3))
    dv = np.abs(vc - vb).max(-1)
    near = ndi.binary_dilation(redf, iterations=4)
    core = (redf | (near & (dv > 40) & (luma(vc) < 110))) & zone
    core = ndi.binary_fill_holes(ndi.binary_closing(core, iterations=2))
    return core, dv


def unmix_alpha(c, under, ink=INK):
    """alpha of ink over `under` that gives colour c (least squares, RGB)."""
    num = ((under - c) * (under - ink)).sum(-1)
    den = ((under - ink) ** 2).sum(-1)
    return np.clip(num / np.maximum(den, 1e-3), 0, 1)


def tone_curve(vb, vc, m):
    """v14's shadow as a plain per-channel multiply K (median clothed/bare
    over lit hair and skin inside the shadow), with a cap at the shadow's own
    flat colour so white highlights do not glow through the shadow."""
    ok = m & (luma(vb) > 150)
    K = np.median(vc[ok] / np.maximum(vb[ok], 1), 0)
    flat = np.median(vc[ok], 0)
    return np.stack([K, flat * 1.06], 0)


def apply_curve(img, cur):
    K, cap = cur
    return np.minimum(img * K, np.maximum(cap, 0))


def main():
    vc, vb = load(V14['clothed']), load(V14['bare'])
    nb, nc = load(f'{WORK}/nm_bare.png'), load(f'{WORK}/nm_clothed.png')
    mask = load(MASK)[..., 0] > 127
    H, W = mask.shape
    xx = np.arange(W)[None, :] * np.ones((H, 1))
    yy = np.arange(H)[:, None] * np.ones((1, W))
    core, dv = visor_masks(vc, vb)
    # visor layer (R half): solid core + anti-aliased outer ring
    ring = ndi.binary_dilation(core, iterations=2) & ~core & (dv > 6)
    a_v = core.astype(np.float32)
    a_v[ring] = unmix_alpha(vc[ring], vb[ring])
    rgb_v = vc.copy()
    rgb_v[ring] = INK
    a_v[xx < 800] = 0
    a_vL = mirror_x(a_v[..., None])[..., 0]
    rgb_vL = mirror_x(rgb_v)
    a_vis = np.maximum(a_v, a_vL)
    rgb_vis = np.where((xx >= 800)[..., None], rgb_v, rgb_vL)
    # cast shadow: where v14 clothed is clearly darker than v14 bare, outside
    # the visor (the hair drawn differently beside the band is not shadow)
    vis_old = ndi.binary_dilation(core, iterations=3)
    Yc, Yb = luma(vc), luma(vb)
    S = (Yb - Yc > 20) & ~vis_old & (yy < 262) & (yy > 150)
    S = ndi.binary_opening(S, structure=np.ones((2, 2)))
    lab, n = ndi.label(S)
    if n:
        sz = ndi.sum(np.ones_like(Yc), lab, index=np.arange(1, n + 1))
        S = np.isin(lab, 1 + np.nonzero(sz >= 60)[0])
    cur = tone_curve(vb, vc, ndi.binary_erosion(S, iterations=1))
    # continuous shadow amount t (keeps v14's anti-aliased shadow edge):
    # t = how far clothed went from bare toward the shaded bare colour
    Ysh = luma(apply_curve(vb, cur))
    t = np.clip((Yb - Yc) / np.maximum(Yb - Ysh, 8), 0, 1)
    t[~ndi.binary_dilation(S, iterations=2)] = 0
    t[vis_old] = 0
    # ink lines inside the shadow: close the holes they leave
    t = ndi.grey_closing(t, size=(5, 5))
    t = ndi.median_filter(t, size=3)
    t[(yy >= 262) | (yy <= 150)] = 0
    # the band under the brim: per column, from the visor's bottom down to
    # the shadow's lower edge (smoothed over 15 columns), fully shaded, so
    # skin/hair that v14 drew alike in both images gets the same shadow
    vb_bot = np.full(W, -1)
    y_edge = np.full(W, np.nan)
    for x in range(800, 960):
        cv_ = np.nonzero(core[:, x])[0]
        if len(cv_) == 0:
            continue
        y0 = cv_.max() + 1
        vb_bot[x] = y0
        col = t[y0:262, x] > 0.5
        if not col[:6].any():
            continue
        y = 0
        gap = 0
        last = 0
        while y < len(col):
            if col[y]:
                last, gap = y, 0
            else:
                gap += 1
                if gap > 4:
                    break
            y += 1
        y_edge[x] = y0 + last + 1
    ok = ~np.isnan(y_edge)
    ye = y_edge.copy()
    for x in np.nonzero(ok)[0]:
        w_ = ye[max(800, x - 7):x + 8]
        y_edge[x] = np.nanmedian(w_)
    band = np.zeros((H, W), np.float32)
    for x in np.nonzero(ok)[0]:
        y0 = vb_bot[x]
        e = y_edge[x]
        ys_ = np.arange(y0, int(np.ceil(e)) + 1)
        band[ys_, x] = np.clip(e - ys_ + 0.5, 0, 1)
    t = np.maximum(t, band)
    t_R = np.where(xx >= 800, t, 0)
    t_new = np.maximum(t_R, mirror_x(t_R[..., None])[..., 0])
    # the shadow also lies right under the visor's edge
    gap = ndi.binary_dilation(a_vis > 0.5, iterations=3) & (ndi.maximum_filter(t_new, size=9) > 0.5)
    t_new[gap] = np.maximum(t_new[gap], 1.0)
    # clean, anti-aliased shadow edge: smooth the 50 % shape (sigma 1.4 px)
    # and turn it back into a crisp ramp about 1 px wide (like v14's edge)
    sm = cv2.GaussianBlur((t_new > 0.5).astype(np.float32), (0, 0), 1.4)
    t_new = np.clip((sm - 0.5) * 2.2 + 0.5, 0, 1)
    # never on the background (the image-left head outline sits further in)
    mx, mn = nb.max(-1), nb.min(-1)
    bg = (mx - mn < 14) & (luma(nb) > 180) & (luma(nb) < 218)
    bg = ndi.binary_dilation(ndi.binary_opening(bg, iterations=2), iterations=1)
    a_s = t_new * ~bg
    # head zone of the clothed image = the bare head
    Z = mask & (yy < ZONE_Y)
    base = nb.copy()
    shaded = apply_curve(base, cur)
    head = base * (1 - a_s[..., None]) + shaded * a_s[..., None]
    head = head * (1 - a_vis[..., None]) + rgb_vis * a_vis[..., None]
    out = nc.copy()
    zf = feather(Z.astype(np.float32), 0.0)
    out = out * (1 - zf[..., None]) + head * zf[..., None]
    save(out, f'{WORK}/vis_clothed.png')
    np.save(f'{WORK}/visor_shadow_alpha.npy', a_s.astype(np.float32))
    np.save(f'{WORK}/visor_curve.npy', cur)
    # fidelity of the tone curve on v14's own R-half shadow
    m = ndi.binary_erosion(S & (xx >= 800), iterations=1)
    err = np.abs(apply_curve(vb, cur)[m] - vc[m]).mean(0)
    print('tone curve mean abs error (R half, v14):', np.round(err, 2))
    zoom(out, (620, 60, 1000, 300), 3, f'{WORK}/vis_clothed_zoom.png', step=20)


if __name__ == '__main__':
    main()
