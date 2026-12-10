"""Step 5: centre the hair crown on the axis (bare image).
v14's skull and hair silhouette are centred near x 820, so the face sat left
inside the head. A smooth horizontal warp moves the crown 20 px left and pulls
the image-right hair edge in by up to 20 px, fading to 0 at the shoulders.
The face (eyes, brows, nose, mouth, jaw, lock below the brows) and the neck do
not move (dx = 0). The field is a harmonic (Laplace) interpolation between the
fixed sets, so it is smooth. Warp = backward map at 4x Lanczos + edge-limited
sharpen, applied only where |dx| > 0.05 px.
In:  work/bare_head.png (bare v14 with the new face)
Out: work/bare_full.png, work/crown_u.npy (full-frame backward field u: dest(x,y) = src(x+u,y))"""
import sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *
import geom
from annot import POLY

SHIFT = float(os.environ.get('CROWN_SHIFT', 20.0))
BUMP = float(os.environ.get('CROWN_BUMP', 6.0))
B14 = load(V14B)
BH = load(os.path.join(WORK, 'bare_head.png'))
H, W = BH.shape[:2]
MK = load_mask(MASK) > 0.5
X0, Y0, X1, Y1 = 590, 0, 1050, 470          # solve box


def silhouette():
    """non-background pixels of the head region (v14 bare), filled."""
    bg = np.array([201.0, 201.0, 202.0])
    d = np.abs(B14 - bg).max(-1) > 12
    d &= MK
    lab, n = ndi.label(d)
    sz = ndi.sum(d, lab, range(1, n + 1))
    big = lab == (1 + int(np.argmax(sz)))
    return big


def right_edge():
    Y = luma(B14)
    re = {}
    for y in range(100, 440):
        dk = np.nonzero(Y[y, 860:1060] < 80)[0]
        if len(dk):
            re[y] = 860 + dk[-1]
    return re


def left_edge():
    Y = luma(B14)
    le = {}
    for y in range(100, 330):
        dk = np.nonzero(Y[y, 600:760] < 80)[0]
        if len(dk):
            le[y] = 600 + dk[0]
    return le


def core_mask():
    """pixels that must not move."""
    m = np.zeros((H, W), bool)
    ch = np.abs(BH - B14).max(-1) > 0
    ch[:, :700] = False; ch[:, 901:] = False
    m |= ndi.binary_dilation(ch, iterations=3)
    yy, xx = np.mgrid[0:H, 0:W]
    # brows + eyes band
    m |= (yy >= 218) & (yy <= 266) & (np.abs(xx - AXIS) <= 100)
    # face polygon (outline ink + rim included)
    for y in range(262, 412):
        hw = float(geom.half(min(y, 405))) + 7
        m[y, int(AXIS - hw):int(AXIS + hw) + 1] = True
    # neck and everything from the shoulder line down
    m |= (yy >= 380) & (np.abs(xx - AXIS) <= 50)
    m |= yy >= 432
    # the hair lock below the brow line
    lk = poly_mask((H, W), POLY['lock']) > 0
    m |= lk & (yy >= 218)
    return m


def solve(fixed, val):
    """Laplace on the box; fixed pixels keep val."""
    sub_f = fixed[Y0:Y1, X0:X1].copy()
    sub_v = val[Y0:Y1, X0:X1].copy()
    # box border fixed at 0
    sub_f[0, :] = sub_f[-1, :] = True; sub_f[:, 0] = sub_f[:, -1] = True
    img = sub_v[..., None]
    out = harmonic_fill(img, ~sub_f)
    full = np.zeros((H, W))
    full[Y0:Y1, X0:X1] = out[..., 0]
    return full


if __name__ == '__main__':
    # The field u is defined on the DESTINATION: dest(x, y) = src(x + u, y).
    # u = +SHIFT on the crown's new place (crown moved SHIFT px left), u =
    # SHIFT*g on the image-right hair edge's new place, u = 0 on the face,
    # the neck, the shoulders and outside the allowed mask; harmonic between.
    # A backward field never folds, and the background gaps it opens are
    # filled with background.
    sil = silhouette()
    core = core_mask()
    fixed = np.zeros((H, W), bool)
    val = np.zeros((H, W))
    out_m = ~ndi.binary_erosion(MK, iterations=2)
    fixed |= out_m
    fixed |= core
    yy, xx = np.mgrid[0:H, 0:W]
    S = int(round(SHIFT))
    crown_src = sil & (yy <= 110)
    crown_dst = np.zeros_like(crown_src)
    crown_dst[:, :-S] = crown_src[:, S:]
    crown_dst &= ~core & ~out_m
    fixed |= crown_dst; val[crown_dst] = SHIFT
    # image-left hair edge: moves SHIFT at y 110, easing to 0 at y 330
    for y, e in left_edge().items():
        if y <= 110:
            continue
        sh = SHIFT * (0.5 + 0.5 * np.cos(np.pi * min(1.0, (y - 110) / 220.0)))
        xs = np.round(np.arange(e - 8, e + 11) - sh).astype(int)
        ok = ~core[y, xs] & ~out_m[y, xs]
        fixed[y, xs[ok]] = True
        val[y, xs[ok]] = sh
    re = right_edge()
    for y, e in re.items():
        if y <= 110:
            continue
        g = 1.0 if y <= 300 else max(0.0, 0.5 + 0.5 * np.cos(np.pi * (y - 300) / 130.0))
        # a little more at the visor's height (y 110-260, most at 185), so the
        # head outline is near-symmetric where the visor ends sit
        bump = 0.5 + 0.5 * np.cos(np.pi * min(1.0, abs(y - 185) / 75.0))
        sh = SHIFT * g + BUMP * bump
        xs = np.round(np.arange(e - 10, e + 9) - sh).astype(int)
        ok = ~core[y, xs] & ~out_m[y, xs]
        fixed[y, xs[ok]] = True
        val[y, xs[ok]] = sh
    u = solve(fixed, val)
    u[out_m] = 0
    u[core] = 0
    np.save(os.path.join(WORK, 'crown_u.npy'), u.astype(np.float32))
    bx0, by0, bx1, by1 = X0, Y0, X1, Y1
    gy, gx = np.mgrid[by0:by1, bx0:bx1].astype(np.float64)
    sx = gx + u[by0:by1, bx0:bx1]
    pad = 24
    py0, px0 = max(by0 - pad, 0), bx0 - pad
    patch = BH[py0:by1 + pad, px0:bx1 + pad]
    w = remap_patch(patch, sx - px0, gy - py0)
    w = els(w, sigma=0.8, amount=0.8)
    out = BH.copy()
    region = BH[by0:by1, bx0:bx1]
    mv = np.abs(u[by0:by1, bx0:bx1]) > 0.05
    region = np.where(mv[..., None], w, region)
    out[by0:by1, bx0:bx1] = region
    out = np.where(MK[..., None], out, B14)
    save(out, os.path.join(WORK, 'bare_full.png'))
    save_mask(np.clip(u / SHIFT, 0, 1), os.path.join(WORK, 'crown_u_vis.png'))
    print('u range', u.min(), u.max(), 'moved px', int(mv.sum()))
