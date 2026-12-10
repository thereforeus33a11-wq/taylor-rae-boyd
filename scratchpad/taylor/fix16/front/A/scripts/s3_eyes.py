"""Step 3: eyes and brows. ROTATE + MIRROR with original pixels only.

1. The cleaner image-right (R) eye: its iris is moved 3 px left (exact pixel
   copy) so it sits in the middle of its opening (she looks at the viewer).
2. The R eye + R brow (+ the eyelid skin between) are cut out and de-rolled:
   rigid rotation +4.99 deg about the iris midpoint (801.0, 270.6), 4x
   supersampled Lanczos, then edge-limited sharpening. Shift +1.9 px in x so
   the irises keep v14's spacing (103.4 px) around the axis x = 800.
3. The L eye + brow = exact pixel mirror (x -> 1599 - x) of the new R ones.
4. The old eyes and brows are removed first: skin by an exact harmonic
   (Laplace) fill from the surrounding skin; hair only where old ink sat, by
   a strand-direction fill from the surrounding hair.
Two layers are carried: CONTENT (the eye, eyelid skin and crease, only inside
the forehead/eye skin region, feathered in plain skin) and INK (the brow and
the liner wing, black with alpha from ink darkness, so they sit over skin or
hair alike). The central bang and the lock are laid back on top from v14.

Input: work/jaw_<v>.png. Output: work/eyes_<v>.png and zooms.
"""
import sys
import numpy as np
import cv2
from scipy import ndimage as ndi
from common import *
from fill import dirfill, laplace, orientation_field

ROT = 4.99
PIV = (801.0, 270.6)
SHIFT_X = 1.9
IRIS_SHIFT = -3
IRIS_C = (852.5, 266.5)
IRIS_R = 15.2
INK = np.array([16.0, 9.0, 9.0], np.float32)

# Measured skin edges (v14, per-row scan of skin pixels). Top to bottom.
# R forehead triangle right edge, continuing as the R face outline.
R_EDGE = [(849, 196), (853, 204), (857, 212), (861, 220), (866, 224), (871, 228), (873, 236),
          (875, 244), (877, 256), (879, 264), (882, 270), (884, 276), (885.5, 284), (887, 292)]
# central bang, right edge (skin to its right)
B_EDGE = [(825, 196), (821, 212), (819, 224), (818, 232), (814, 236), (812, 240), (810, 248),
          (806, 256), (803, 264), (800, 268), (798, 272), (796, 276), (794, 280), (791, 284),
          (789, 288), (786, 292)]
# L forehead triangle left edge, continuing as the L face outline
L_EDGE = [(772, 196), (766, 204), (760, 212), (753, 220), (745, 228), (742, 232), (739, 236),
          (736, 240), (734, 244), (732, 248), (730, 252), (727, 256), (724, 262), (721, 268),
          (718, 276), (716, 282), (714, 288), (713.5, 292)]
# central bang / lock, left edge (skin to its left)
BL_EDGE = [(787, 196), (786, 208), (785, 220), (784, 228), (783, 232), (782, 240), (780, 248),
           (778, 256), (777, 260), (775, 264), (774, 268), (772, 272), (770, 276), (768, 280),
           (766, 284), (764, 288), (763, 292)]

# sticker region (R): eye + crease + eyelid skin + brow
R_STICK = [(816, 236), (812, 230), (820, 222), (834, 218), (858, 216), (880, 218), (895, 224),
           (896, 232), (884, 238), (900, 244), (905, 249), (902, 254), (892, 262), (884, 270),
           (878, 278), (866, 282), (846, 284), (828, 283), (818, 279), (814, 268), (813, 252)]
# brow only (R), for the ink layer
R_BROW = [(812, 236), (818, 228), (830, 222), (850, 219), (872, 219), (886, 222), (894, 226),
          (893, 231), (880, 232), (860, 234), (840, 236), (826, 238), (816, 239)]
# wing (R), the part of the liner over hair
R_WING = [(872, 240), (884, 244), (903, 245), (905, 250), (896, 258), (884, 268), (880, 272), (874, 262)]
# old features to clear (v14 coordinates)
OLD_R = R_STICK
OLD_L = [(688, 254), (697, 246), (700, 238), (712, 229), (740, 225), (764, 227), (776, 233),
         (776, 244), (783, 256), (786, 266), (786, 282), (776, 292), (752, 294), (728, 293),
         (716, 285), (706, 272), (692, 266)]


def side_mask(shape, line, side):
    """Soft 1 where a pixel is on `side` ('left'/'right') of a top-to-bottom polyline."""
    H, W = shape
    ys = np.arange(H) + 0.0
    ly = np.array([p[1] for p in line], float)
    lx = np.array([p[0] for p in line], float)
    xl = np.interp(ys, ly, lx)
    s0 = (lx[1] - lx[0]) / (ly[1] - ly[0])
    s1 = (lx[-1] - lx[-2]) / (ly[-1] - ly[-2])
    xl = np.where(ys < ly[0], lx[0] + (ys - ly[0]) * s0, xl)
    xl = np.where(ys > ly[-1], lx[-1] + (ys - ly[-1]) * s1, xl)
    t = np.arange(W)[None, :] - xl[:, None]
    m = np.clip(0.5 - t, 0, 1) if side == 'left' else np.clip(0.5 + t, 0, 1)
    return m.astype(np.float32)


def shift_line(line, dx):
    return [(x + dx, y) for x, y in line]


def skin_zones(shape, inset=0.0):
    """Forehead/eye skin regions, R and L, each `inset` px inside its edges."""
    zr = side_mask(shape, shift_line(R_EDGE, -inset), 'left') * side_mask(shape, shift_line(B_EDGE, inset), 'right')
    zl = side_mask(shape, shift_line(L_EDGE, inset), 'right') * side_mask(shape, shift_line(BL_EDGE, -inset), 'left')
    zr[:, :800] = 0
    zl[:, 800:] = 0
    return zr, zl


def move_iris(a):
    """Move the R iris IRIS_SHIFT (= -3) px in x inside its opening, with exact
    pixel copies. Per row of the opening: the run from 3 px left of the iris's
    left edge to 5 px before the outer lid is replaced by the original run
    3 px to its right (iris, its glow and the white beside it all move
    together); the last 5 px at the lid keep their original pixels."""
    out = a.copy()
    u = np.clip(a, 0, 255).astype(np.uint8)
    hsv = cv2.cvtColor(u, cv2.COLOR_RGB2HSV_FULL).astype(np.float32)
    Hh, S, V = hsv[..., 0] * 360 / 256, hsv[..., 1] / 255, hsv[..., 2] / 255
    x0, y0, x1, y1 = 816, 250, 884, 282
    sh = -IRIS_SHIFT
    teal = (Hh >= 140) & (Hh <= 215) & (S > 0.2)
    lid = (V < 0.33) & ~teal
    disc_x0 = IRIS_C[0] - IRIS_R
    for y in range(y0, y1):
        # opening span in this row that overlaps the iris disc
        row_open = ~lid[y, x0:x1]
        dy = y + 0.5 - IRIS_C[1]
        if abs(dy) >= IRIS_R:
            continue
        half = np.sqrt(IRIS_R ** 2 - dy ** 2)
        il = int(np.floor(IRIS_C[0] - half))          # iris left edge in this row
        cxi = int(IRIS_C[0]) - x0
        if not row_open[cxi]:
            continue
        r = cxi
        while r + 1 < x1 - x0 and row_open[r + 1]:
            r += 1
        l = cxi
        while l - 1 >= 0 and row_open[l - 1]:
            l -= 1
        xa, xb = l + x0, r + x0                       # inclusive opening span
        start = max(il - sh, xa)
        stop = xb - sh - 2                            # last x that takes a shifted pixel (lid AA stays)
        if stop < start:
            continue
        out[y, start:stop + 1] = a[y, start + sh:stop + sh + 1]
        # the kept tail must not repeat the iris ring: iris pixels there take
        # the nearest non-iris pixel to their right (white, or the lid edge)
        for x in range(stop + 1, xb + 1):
            if teal[y, x]:
                xr = x
                while xr <= xb + 1 and teal[y, xr]:
                    xr += 1
                out[y, x] = a[y, xr]
    return out


def eye_mask(a, zr):
    """R eye: white + iris + the dark liner and lid lines connected to them,
    inside the sticker polygon (the wing over hair is in the INK layer)."""
    H, W = a.shape[:2]
    u = np.clip(a, 0, 255).astype(np.uint8)
    hsv = cv2.cvtColor(u, cv2.COLOR_RGB2HSV_FULL).astype(np.float32)
    Hh, S, V = hsv[..., 0] * 360 / 256, hsv[..., 1] / 255, hsv[..., 2] / 255
    box = np.zeros((H, W), bool)
    box[248:284, 815:900] = True
    stick = poly_mask((H, W), R_STICK) > 0
    white = (S < 0.25) & (V > 0.62)
    irisc = (Hh >= 140) & (Hh <= 210) & (S >= 0.25) & (V > 0.2)
    Y = luma(a)
    op = (white | irisc) & box & stick
    lab, n = ndi.label(op)
    k = lab[267, 852]
    op = ndi.binary_fill_holes(ndi.binary_closing(lab == k, iterations=2))
    ink = (Y < 110) & box & stick & (zr > 0.5)
    near = ndi.binary_dilation(op, iterations=5)
    # the face outline below the liner corner is not part of the eye
    outl = side_mask((H, W), shift_line(R_EDGE, -3.5), 'right') > 0.5
    outl[:262] = False
    near &= ~outl
    lab2, n2 = ndi.label(ink | op)
    keep = np.unique(lab2[op])
    liner = np.isin(lab2, keep[keep > 0]) & near
    m = ndi.binary_dilation(op | liner, iterations=1) & stick
    return feather(m.astype(np.float32), 0.5) * (zr > 0.05) + 0 * m


def ink_alpha(a, mask):
    """Alpha of black ink over its own local background: the mean luma of the
    non-ink neighbours (Y > 100) in a 9x9 window (25x25 inside thick ink).
    So a skin pixel next to the brow gets alpha 0, not a share of ink."""
    Y = luma(a)
    ni = (Y > 100).astype(np.float32)
    bg = None
    for k in (9, 25, 61):
        s_ = cv2.boxFilter(Y * ni, -1, (k, k), normalize=False)
        n_ = cv2.boxFilter(ni, -1, (k, k), normalize=False)
        b_ = np.where(n_ >= 3, s_ / np.maximum(n_, 1), np.nan)
        bg = b_ if bg is None else np.where(np.isnan(bg), b_, bg)
    bg = np.where(np.isnan(bg), 200.0, bg)
    al = np.clip((bg - Y) / np.maximum(bg - 14.0, 30.0), 0, 1)
    al[Y > bg - 8] = 0
    return al * mask


def translate_M(M, x0, y0):
    T = np.array([[1, 0, x0], [0, 1, y0], [0, 0, 1]], float)
    Ti = np.array([[1, 0, -x0], [0, 1, -y0], [0, 0, 1]], float)
    return (Ti @ np.vstack([M, [0, 0, 1]]) @ T)[:2]


def warp_layer(rgb, alpha, M, box):
    x0, y0, x1, y1 = box
    r_rgb, r_a = warp_rgba(rgb[y0:y1, x0:x1], alpha[y0:y1, x0:x1], translate_M(M, x0, y0), ss=4)
    r_rgb = els(r_rgb, sigma=0.8, amount=0.8)
    H, W = rgb.shape[:2]
    o = np.zeros_like(rgb)
    oa = np.zeros((H, W), np.float32)
    o[y0:y1, x0:x1] = r_rgb
    oa[y0:y1, x0:x1] = r_a
    return o, oa


def edge_core(img, line, y0, y1, skip):
    """Core (darkest pixel) of an ink line near a measured edge polyline, for
    visible rows only (skip: bool mask of covered pixels). Returns a smooth
    spline x(y) fitted to those cores, and the rows used."""
    from scipy.interpolate import UnivariateSpline
    Y = luma(img)
    ly = np.array([p[1] for p in line], float)
    lx = np.array([p[0] for p in line], float)
    pts = []
    for y in range(y0, y1):
        xe = np.interp(y, ly, lx)
        xs = np.arange(int(xe) - 6, int(xe) + 7)
        if skip[y, xs].any():
            continue
        v = Y[y, xs]
        if v.min() > 90:
            continue
        # sub-pixel core: weighted centre of the darkest run
        k = np.argmin(v)
        w = np.clip(90 - v, 0, None)
        sel = slice(max(k - 2, 0), k + 3)
        pts.append((y, float((xs[sel] * w[sel]).sum() / w[sel].sum())))
    pts = np.array(pts)
    spl = UnivariateSpline(pts[:, 0], pts[:, 1], k=3, s=len(pts) * 0.35)
    return spl, pts


def edge_spline(line, y0, y1, offset=0.0):
    """Smoothing spline x(y) through a measured edge polyline, shifted by
    offset px (to sit on the ink core)."""
    from scipy.interpolate import UnivariateSpline
    ly = np.array([p[1] for p in line], float)
    lx = np.array([p[0] for p in line], float) + offset
    return UnivariateSpline(ly, lx, k=3, s=len(ly) * 0.6)


def redraw_edge(img, ref, line, y0, y1, cover, ya, yb, face_sign, from_line=False):
    """Redraw the skin/hair edge line from y0 to y1 as a fitted stroke along
    the spline of its visible core (or, with from_line, along the measured
    skin-edge polyline moved onto the core), with the profile measured from
    the visible line above (ya) and below (yb) the covered part."""
    from stroke import field
    spl, pts = edge_core(ref, line, y0, y1, cover)
    if from_line:
        ly = np.array([p[1] for p in line], float)
        lx = np.array([p[0] for p in line], float)
        dv = pts[:, 1] - np.interp(pts[:, 0], ly, lx)
        off = float(np.median(dv[np.abs(dv) <= 4])) if (np.abs(dv) <= 4).sum() >= 5 else 0.0
        print('edge offset', round(off, 2), 'from', int((np.abs(dv) <= 4).sum()), 'rows')
        spl = edge_spline(line, y0, y1, off)
    yy = np.arange(y0, y1 + 0.01, 0.5)
    curve = np.stack([spl(yy), yy], 1)
    H, W = img.shape[:2]
    xs_ = curve[:, 0]
    box = (int(xs_.min()) - 8, y0, int(xs_.max()) + 9, y1 + 1)
    d, sarc, end, L = field(curve, box, face_sign)
    x0, b0, x1, b1 = box
    sub_ref = ref[b0:b1, x0:x1]
    vis = ~cover[b0:b1, x0:x1] & ~end & (np.abs(d) <= 6)
    rows = np.arange(b0, b1)[:, None] * np.ones((1, x1 - x0))
    bins = np.arange(-6, 6.01, 0.5)
    cen = (bins[:-1] + bins[1:]) / 2

    def prof(sel):
        out = np.zeros((len(cen), 3))
        ok = np.zeros(len(cen), bool)
        k = np.digitize(d[sel], bins) - 1
        col = sub_ref[sel]
        for i in range(len(cen)):
            m = k == i
            if m.sum() >= 2:
                Yc = col[m] @ np.array([0.299, 0.587, 0.114])
                o = np.argsort(Yc)
                mid = o[max(0, len(o) // 2 - 1):len(o) // 2 + 2]
                out[i] = col[m][mid].mean(0)
                ok[i] = True
        for c in range(3):
            out[:, c] = np.interp(cen, cen[ok], out[ok, c])
        return out
    pa = prof(vis & (rows <= ya))
    pb = prof(vis & (rows >= yb))
    t = np.clip((rows - ya) / max(yb - ya, 1), 0, 1)[..., None]
    ca = np.stack([np.interp(d, cen, pa[:, c]) for c in range(3)], -1)
    cb = np.stack([np.interp(d, cen, pb[:, c]) for c in range(3)], -1)
    col = ca * (1 - t) + cb * t
    al = np.clip(np.minimum((d + 4.0) / 1.2 + 1, (4.0 - d) / 1.2 + 1), 0, 1)
    al[end] = 0
    al *= cover[b0:b1, x0:x1]          # only where the old features were
    out = img.copy()
    out[b0:b1, x0:x1] = img[b0:b1, x0:x1] * (1 - al[..., None]) + col * al[..., None]
    return out


def remove_old(base):
    """Clear the old eyes and brows. Skin: exact harmonic fill from skin.
    Hair: only where thick old ink sat (dilated 2 px), by a fill along the
    local strand orientation. The two skin/hair edge lines are then redrawn
    through the cleared area as fitted strokes (profile from their visible
    parts)."""
    H, W = base.shape[:2]
    cy0, cy1, cx0, cx1 = 150, 350, 640, 960      # work crop (memory)
    out = base.copy()
    poly = (poly_mask((H, W), OLD_R) > 0) | (poly_mask((H, W), OLD_L) > 0)
    zr0, zl0 = skin_zones((H, W), inset=0.0)
    zall = (zr0 + zl0) > 0.5
    R, G = base[..., 0], base[..., 1]
    Y = luma(base)
    skinish = (R - G >= 34) & (Y > 60)
    # 1) skin, right up to the skin edge
    h_skin = poly & zall
    known = ~poly & skinish & zall
    out = laplace(out, h_skin, known)
    # 2) hair: thick old ink only (brow tails, liner wings), +2 px
    dk = (Y < 140) & poly & ~zall
    thick = ndi.binary_opening(dk, structure=np.ones((3, 3)))
    h_hair = ndi.binary_dilation(thick, iterations=2) & poly & ~zall
    # thin old wing tips (fade out past the thick part)
    tips = np.zeros((H, W), bool)
    tips[242:254, 884:908] = True
    tips[256:268, 686:707] = True
    h_hair |= ndi.binary_dilation((Y < 190) & tips, iterations=1) & ~zall
    # thin old brow tips over hair: near-horizontal dark runs only (the
    # steep strand lines that cross them are kept)
    btips = np.zeros((H, W), bool)
    btips[221:232, 866:894] = True
    btips[231:244, 700:732] = True
    hr = ndi.binary_opening((Y < 175) & btips, structure=np.ones((1, 4)))
    h_hair |= ndi.binary_dilation(hr, iterations=1) & ~zall
    # small dark specks left of the old marks (not strand lines)
    med = np.full((H, W), 255.0, np.float32)
    med[cy0:cy1, cx0:cx1] = ndi.median_filter(Y[cy0:cy1, cx0:cx1], 7)
    spk, n = ndi.label((Y < med - 25) & poly & ~zall & ~h_hair)
    if n:
        area = ndi.sum(np.ones_like(Y), spk, index=np.arange(1, n + 1))
        sl = ndi.find_objects(spk)
        for i, a_ in enumerate(area):
            hh_ = sl[i][0].stop - sl[i][0].start
            ww_ = sl[i][1].stop - sl[i][1].start
            if a_ <= 6 and max(hh_, ww_) <= 4:
                h_hair |= ndi.binary_dilation(spk == i + 1, iterations=1) & ~zall
    ori = np.zeros((H, W), np.float32)
    ori[cy0:cy1, cx0:cx1] = orientation_field(base[cy0:cy1, cx0:cx1],
                                              (~(h_hair | h_skin) & (Y > 60))[cy0:cy1, cx0:cx1], 2.0, 6.0)
    out = dirfill(out, h_hair, pref_deg=lambda x, y: ori[y, x], spread=10, step_deg=5, rmax=30)
    # second pass: small grey specks the fill picked up from anti-aliased
    # ink edges are filled again from their (now clean) surroundings
    Yo = luma(out)
    medo = np.full((H, W), 255.0, np.float32)
    medo[cy0:cy1, cx0:cx1] = ndi.median_filter(Yo[cy0:cy1, cx0:cx1], 7)
    spk, n = ndi.label((Yo < medo - 25) & ndi.binary_dilation(h_hair, iterations=1) & ~zall)
    h2 = np.zeros((H, W), bool)
    for i, sl_ in enumerate(ndi.find_objects(spk)):
        if sl_ is None:
            continue
        m_ = spk[sl_] == i + 1
        if m_.sum() <= 8 and max(m_.shape) <= 5 and Yo[sl_][m_].min() > 130:
            h2[sl_] |= m_
    h2 = ndi.binary_dilation(h2, iterations=1) & ~zall
    if h2.any():
        out = dirfill(out, h2, pref_deg=lambda x, y: ori[y, x], spread=10, step_deg=5, rmax=30)
    # 3) the edge lines, redrawn where the old features covered them
    cover = poly.astype(np.float32)
    cov_b = poly
    out = redraw_edge(out, base, R_EDGE, 200, 300, cov_b, 214, 286, face_sign=+1, from_line=True)
    out = redraw_edge(out, base, L_EDGE, 200, 300, cov_b, 224, 292, face_sign=-1, from_line=True)
    return out


def front_hair_mask(shape):
    """The central bang and the top of the lock (between B_EDGE and BL_EDGE),
    1.5 px outward to keep their edge lines, from y 196 to 300."""
    H, W = shape
    m = side_mask(shape, shift_line(BL_EDGE, -1.5), 'right') * side_mask(shape, shift_line(B_EDGE, 1.5), 'left')
    yy = np.arange(H)[:, None]
    m = m * ((yy >= 190) & (yy <= 300))
    return m


def main(v):
    base = load(f'{WORK}/jaw_{v}.png')
    v14 = load(V14[v])
    H, W = base.shape[:2]
    nof = load(f'{WORK}/nofreck_{v}.png')
    src = base.copy()
    fz = poly_mask((H, W), [(812, 276), (905, 276), (905, 290), (812, 290)]) > 0
    src[fz] = nof[fz]
    src = move_iris(src)
    stick = poly_mask((H, W), R_STICK) > 0
    zr, zl = skin_zones((H, W), inset=3.0)
    # CONTENT layer (R): inside the sticker and the R skin zone, feathered
    a_con = feather(ndi.binary_erosion(stick, iterations=2).astype(np.float32), 0.9) * zr
    # EYE layer (R): opening + the liner/lid ink joined to it (never clipped)
    eye = eye_mask(src, zr)
    # INK layer (R): brow everywhere, wing over hair
    Ys = luma(src)
    bdark = (Ys < 120) & (poly_mask((H, W), R_BROW) > 0)
    bbody = ndi.binary_opening(bdark, structure=np.ones((1, 6)))
    brow = ndi.binary_dilation(bbody, iterations=1).astype(np.float32)
    wdark = (Ys < 120) & (poly_mask((H, W), R_WING) > 0) & (zr < 0.5)
    wbody = ndi.binary_opening(wdark, structure=np.ones((3, 3)))
    wing = ndi.binary_dilation(ndi.binary_propagation(wbody, mask=wdark & ~ndi.binary_opening(wdark, structure=np.ones((5, 1)))) | wbody, iterations=1)
    # leave R's own skin/hair edge line out of the wing (outside the wing body
    # rows): on the mirrored side it would double the L edge line
    spl_r = edge_spline(R_EDGE, 200, 300)
    eband = np.zeros((H, W), bool)
    yy, xx = np.mgrid[190:310, 840:920]
    eband[190:310, 840:920] = (np.abs(xx - spl_r(np.clip(yy, 196, 300))) < 2.6) & ((yy < 247) | (yy > 259))
    wing = (wing & ~eband).astype(np.float32)
    a_ink = np.maximum(ink_alpha(src, brow), ink_alpha(src, wing))
    ink_rgb = np.broadcast_to(INK, src.shape).copy()
    M = rot_M(ROT, PIV[0], PIV[1], tx=SHIFT_X)
    box = (780, 180, 940, 320)
    conR, aconR = warp_layer(src, a_con, M, box)
    eyeR, aeyeR = warp_layer(src, eye, M, box)
    inkR, ainkR = warp_layer(ink_rgb, a_ink, M, box)
    inkR[:] = INK            # pure ink colour (the warp only shapes alpha)
    # L = mirror of R; the content is kept inside the L skin zone
    conL = mirror_x(conR)
    aconL = mirror_x(aconR[..., None])[..., 0] * skin_zones((H, W), inset=3.0)[1]
    aconR = aconR * zr
    ainkL = mirror_x(ainkR[..., None])[..., 0]
    eyeL = mirror_x(eyeR)
    aeyeL = mirror_x(aeyeR[..., None])[..., 0]
    plate = remove_old(base)
    out = plate
    for c_, a_ in ((conR, aconR), (conL, aconL), (eyeR, aeyeR), (eyeL, aeyeL)):
        out = out * (1 - a_[..., None]) + c_ * a_[..., None]
    for a_ in (ainkR, ainkL):
        out = out * (1 - a_[..., None]) + INK * a_[..., None]
    # the central bang and lock back on top (v14 pixels)
    fh = front_hair_mask((H, W))
    out = out * (1 - fh[..., None]) + v14 * fh[..., None]
    np.savez_compressed(f'{WORK}/eyes_layers_{v}.npz', aconR=aconR, aconL=aconL, ainkR=ainkR, aeyeR=aeyeR, aeyeL=aeyeL,
                        ainkL=ainkL, fh=fh)
    save(plate, f'{WORK}/plate_{v}.png')
    save(out, f'{WORK}/eyes_{v}.png')
    zoom(out, (690, 200, 910, 300), 4, f'{WORK}/eyes_{v}_zoom.png')
    zoom(plate, (690, 200, 910, 300), 4, f'{WORK}/plate_{v}_zoom.png')
    for nm, p in (('iris', (IRIS_C[0] + IRIS_SHIFT, IRIS_C[1])), ('eye_in', (821.5, 273.5)),
                  ('eye_out', (877.5, 256.5)), ('wing', (898.5, 249.5)), ('brow_in', (814, 233)),
                  ('brow_out', (888, 228)), ('top', (852.5, 255.5)), ('bot', (852.5, 277.5))):
        q = apply_pt(M, p)
        print(v, nm, 'R', [round(q[0], 1), round(q[1], 1)], 'L', [round(1600 - q[0], 1), round(q[1], 1)])


if __name__ == '__main__':
    for v in (sys.argv[1:] or ['clothed', 'bare']):
        main(v)
