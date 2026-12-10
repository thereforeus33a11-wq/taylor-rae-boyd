"""visor_c.py - candidate C visor: r1's visor fill (palette-matched, its maroon left end, pink-mauve rim and red
band shading) resampled into the new taller, higher band by band coordinates (u across, v down), r1's soft ink
inside removed first; then a darker shade on the right end (the originals darken both ends), a crisp crease line
and a crisp outline (v14 ink profile)."""
import numpy as np
from scipy import ndimage as ndi
import cv2
import cl, geom_c as g

INK = np.array([6.0, 4.0, 4.0])


def old_band(lab):
    v = lab == 4
    v[260:] = False
    lb, n = ndi.label(v)
    sz = ndi.sum(v, lb, range(1, n + 1))
    v = lb == (np.argmax(sz) + 1)
    xs = np.nonzero(v.any(0))[0]
    x0, x1 = xs.min(), xs.max()
    top = np.full(cl.W, np.nan)
    bot = np.full(cl.W, np.nan)
    for x in range(x0, x1 + 1):
        c = np.nonzero(v[:, x])[0]
        # first contiguous run from the top
        br = np.nonzero(np.diff(c) > 1)[0]
        run = c[:br[0] + 1] if len(br) else c
        top[x], bot[x] = run.min(), run.max()
    return v, x0, x1, top, bot


def clean_visor_texture(img, vmask, lab):
    """visor fill with r1's ink (crease, outline AA) replaced from the visor pixels around (Laplace)."""
    Y = cl.luma(img)
    med = ndi.median_filter(np.where(vmask, Y, np.nan_to_num(Y)), size=11)
    known = vmask & (Y > 45) & (Y > med - 10) & ~ndi.binary_dilation((Y < 45), iterations=2)
    span = ndi.binary_closing(vmask, iterations=4) | ndi.binary_dilation(vmask, iterations=3)
    hole = span & ~known
    return cl.fill_from(img, hole, known, iters=500, pad=6), span


def build(img, lab, ss=4, alt=None):
    """returns new image with the visor composited, the visor coverage alpha (incl. outline)."""
    vmask, ox0, ox1, otop, obot = old_band(lab)
    tex, span = clean_visor_texture(img, vmask, lab)
    outline = g.visor_outline()
    A = cl.poly_alpha(outline, ss=ss)
    # old visor (and its outline) left outside the new band becomes hair, filled from the hair around
    oldv = ndi.binary_dilation(span | (vmask), iterations=4)
    newv = ndi.binary_dilation(A > 0.01, iterations=1)
    exposed = oldv & ~newv
    hair = np.isin(lab, [2, 13]) & ~oldv & (cl.luma(img) > 120)
    if exposed.any():
        if alt is not None:
            # the same hair drawn without the visor (r1 bare, same warp, re-inked, palette-matched)
            img = img.copy()
            ok = exposed & (np.abs(cl.luma(alt) - cl.luma(img)) < 400)
            img[ok] = alt[ok]
        else:
            img = cl.fill_from(img, exposed, hair, iters=600, pad=10)
    inside = A > 0.0
    ys, xs = np.nonzero(inside)
    nx0, nx1 = outline[:, 0].min(), outline[:, 0].max()
    # per-column new top/bottom from the polygon
    ntop = np.full(cl.W, np.nan)
    nbot = np.full(cl.W, np.nan)
    for x in range(int(np.floor(nx0)), int(np.ceil(nx1)) + 1):
        c = np.nonzero(A[:, x] > 0.5)[0]
        if len(c):
            ntop[x], nbot[x] = c.min() - 0.5, c.max() + 0.5
    # clean cel fill in r1's (palette-matched = v14's) visor tones: red band, maroon left end with a pink-mauve
    # underside rim, a darker red-maroon right end (the originals shade both ends)
    yy, xx = np.mgrid[0:cl.H, 0:cl.W].astype(np.float64)
    RED_T, RED_B = np.array([206.0, 55.0, 51.0]), np.array([197.0, 48.0, 46.0])
    MAROON = np.array([120.0, 27.0, 48.0])
    RIM = np.array([170.0, 86.0, 108.0])
    RSHADE = np.array([150.0, 33.0, 46.0])
    tv = np.clip((yy - g.VTOP) / (g.VBOT - g.VTOP), 0, 1)[..., None]
    F = RED_T * (1 - tv) + RED_B * tv
    xl = g.AX - g.VHW
    xr = g.AX + g.VHW
    bL = xl + 38.0 - 6.0 * ((yy - 150.0) / 70.0) - 4.0 * ((yy - 185.0) / 40.0) ** 2      # maroon boundary
    mL = np.clip(bL - xx + 0.5, 0, 1)
    F = F * (1 - mL[..., None]) + MAROON * mL[..., None]
    rimx = xl + 7.0 + 2.0 * ((yy - 200.0) / 25.0) ** 2
    mR = np.clip(rimx - xx + 0.5, 0, 1) * np.clip((yy - 182.0) / 4.0, 0, 1)
    F = F * (1 - mR[..., None]) + RIM * mR[..., None]
    bR = xr - 20.0 + 3.0 * ((yy - 190.0) / 30.0) ** 2
    mS = np.clip(xx - bR + 0.5, 0, 1)
    F = F * (1 - mS[..., None]) + RSHADE * mS[..., None]
    bR2 = xr - 6.0 + 2.0 * ((yy - 195.0) / 25.0) ** 2
    mS2 = np.clip(xx - bR2 + 0.5, 0, 1)
    F = F * (1 - mS2[..., None]) + MAROON * mS2[..., None]
    # top-left sheen (light band along the top edge in 682ff3a1 / 7570699c): subtle
    out = img * (1 - A[..., None]) + F * A[..., None]
    # crease
    C = g.crease()
    w = cl.taper_profile(C, 1.9, t0=0.18, t1=0.18, wmin=0.3)
    ac = cl.stroke_alpha(C, w)
    out = cl.over(out, ac * (A > 0.5), INK)
    # outline: heavier at the bottom edge
    O = outline
    wO = np.where(O[:, 1] > np.interp(O[:, 0], [g.AX - 200, g.AX + 200], [0, 0]) + g.vis_bot(O[:, 0]) - 12, 3.4, 2.8)
    wO = ndi.gaussian_filter1d(wO.astype(float), 20, mode='wrap')
    ao = cl.stroke_alpha(np.vstack([O, O[:1]]), np.r_[wO, wO[:1]])
    out = cl.over(out, ao, INK)
    Atot = np.maximum(A, ao)
    return out, Atot, A, exposed
