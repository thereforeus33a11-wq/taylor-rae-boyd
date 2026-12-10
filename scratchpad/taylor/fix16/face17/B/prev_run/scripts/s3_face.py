#!/usr/bin/env python3
"""s3_face.py - face features on the shared head base (s2: warped r1-bare head, palette to v14, lines re-inked).
1. chin shadow thinned to r2's weight (11 px at the chin, 7 at the neck lines), crisp lower edge;
2. old soft brows and the hair wedges drawn under the brows erased, forehead skin rebuilt (harmonic fill);
3. eyes: v14's own crisp right eye (ECC transform from registration_r1.json, 4x supersampled), its mirror for the
   left eye (square-on: same size and height, gaze straight), old r1 eyes erased; the lock is put back on top;
4. thin arched brows (DECISIONS V3) with the notch in her LEFT (image-right) brow (V2);
5. mouth: one thin crisp closed line (N1); nose: a short crisp tick on the axis over v15's soft nose shading.
"""
import os, sys, json
import numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi
from scipy.sparse import lil_matrix, csr_matrix
from scipy.sparse.linalg import spsolve
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
from f17lib import load_rgb, save_rgb, V14, luma
from draw import spline, taper_w, stroke, fill, comp, INK, arclen

F17 = os.path.abspath(os.path.join(HERE, '..', '..'))
AX = 800.0
BROW_INK = np.array([14., 7., 6.])


def harmonic_fill(img, mask):
    """Replace img inside mask by the harmonic (Laplace) interpolation of the boundary values."""
    out = img.copy()
    ys, xs = np.nonzero(mask)
    if len(ys) == 0:
        return out
    idx = -np.ones(mask.shape, int)
    idx[ys, xs] = np.arange(len(ys))
    n = len(ys)
    A = lil_matrix((n, n))
    B = np.zeros((n, img.shape[2]))
    for k, (y, x) in enumerate(zip(ys, xs)):
        A[k, k] = 4.0
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            yy, xx = y + dy, x + dx
            if mask[yy, xx]:
                A[k, idx[yy, xx]] = -1.0
            else:
                B[k] += img[yy, xx]
    A = csr_matrix(A)
    for c in range(img.shape[2]):
        out[ys, xs, c] = spsolve(A, B[:, c])
    return out


def chin(img):
    Y = luma(img)
    out = img.copy()
    xs = np.arange(756, 845)
    tops, bots = {}, {}
    for x in xs:
        col = Y[372:440, x]
        d = np.nonzero(col < 60)[0]
        if not len(d):
            continue
        s = d[0]; e = s
        while e + 1 < len(col) and col[e + 1] < 60:
            e += 1
        tops[x], bots[x] = 372 + s, 372 + e
    xk = np.array(sorted(tops))
    top = np.array([tops[x] for x in xk], float)
    bot = np.array([bots[x] for x in xk], float)
    # smooth the jaw (upper edge) estimate; the new lower edge is jaw + t(x)
    t = 7.0 + 4.0 * np.clip(1 - np.abs(xk - AX) / 44.0, 0, 1) ** 1.2
    newlow = ndi.gaussian_filter1d(top, 2.0) + t
    # V shape at the chin: keep the lower edge a clean V through the chin point
    core = np.median(img[(Y < 40) & (np.arange(img.shape[0])[:, None] > 380) & (np.arange(img.shape[0])[:, None] < 430)
                         & (np.abs(np.arange(img.shape[1])[None, :] - AX) < 40)], axis=0)
    for x, nl, ob in zip(xk, newlow, bot):
        y0 = int(np.floor(nl))
        sh = ob + 2 - nl          # shift neck content up by this much
        for y in range(y0, int(ob) + 3):
            ys = y + sh
            yi = int(np.floor(ys)); f = ys - yi
            out[y, x] = img[yi, x] * (1 - f) + img[yi + 1, x] * f
    # crisp lower edge: polygon from the jaw line down to the new lower edge
    poly = np.vstack([np.stack([xk, top - 3], 1), np.stack([xk[::-1], newlow[::-1]], 1)])
    cov = fill(img.shape, poly)
    out = comp(out, cov, core)
    return out, dict(core=core.tolist(), center_thick=float(np.interp(AX, xk, newlow - top)))


def brow_curve(sign, notch=False):
    """Brow centreline from the inner end outward; sign -1 = image-left, +1 = image-right (mirror about AX)."""
    pts = [(AX + sign * 31.0, 238.6), (AX + sign * 38.0, 233.0), (AX + sign * 50.0, 228.6), (AX + sign * 64.0, 227.6),
           (AX + sign * 77.0, 230.2), (AX + sign * 89.0, 236.6)]
    C = spline(pts, step=0.1)
    s = arclen(C)
    prof = [(0.0, 1.9), (0.08, 2.85), (0.35, 3.05), (0.62, 2.75), (0.85, 1.9), (1.0, 0.7)]
    w = taper_w(C, 3.0, t0=2.5, t1=9.0, wmin=0.6, prof=prof)
    return C, w


def draw_brows(img, lockmask):
    H, W = img.shape[:2]
    cov = np.zeros((H, W), np.float32)
    info = {}
    for sign in (-1, 1):
        C, w = brow_curve(sign)
        c = stroke((H, W), C, w)
        if sign > 0:
            # V2 notch: a clean slit across the brow at 0.62-0.67 of its length from the inner end,
            # 3 px wide, cut perpendicular to the brow; both pieces keep their full weight up to the slit
            s = arclen(C); L = s[-1]
            sc = 0.645 * L
            k = int(np.argmin(np.abs(s - sc)))
            T = C[min(k + 5, len(C) - 1)] - C[max(k - 5, 0)]
            T /= np.linalg.norm(T); N = np.array([-T[1], T[0]])
            half_gap, half_len = 1.5, 4.0
            # slit slightly slanted (as in 682ff3a1 / 7570699c): 12 degrees off the normal
            ang = np.deg2rad(12)
            N2 = N * np.cos(ang) + T * np.sin(ang)
            T2 = np.array([N2[1], -N2[0]])
            p = C[k]
            slit = np.array([p + T2 * half_gap + N2 * half_len, p - T2 * half_gap + N2 * half_len,
                             p - T2 * half_gap - N2 * half_len, p + T2 * half_gap - N2 * half_len])
            sl = fill((H, W), slit, sigma=0.3)
            c = c * (1 - sl)
            info['notch_centre'] = p.tolist(); info['notch_frac'] = 0.645; info['brow_len'] = float(L)
        cov = np.maximum(cov, c)
    cov = cov * (1 - lockmask)
    return comp(img, cov, BROW_INK), cov, info


def mouth_nose(img):
    H, W = img.shape[:2]
    out = img.copy()
    # mouth: one thin closed line, centred on the axis, 39 px, the middle 0.4 px lower (relaxed, neutral)
    C = spline([(780.5, 363.0), (790.0, 363.5), (800.0, 363.8), (810.0, 363.5), (819.5, 363.0)], step=0.1)
    w = taper_w(C, 1.75, t0=6, t1=6, wmin=0.5, prof=[(0, 1.4), (0.2, 1.75), (0.5, 1.9), (0.8, 1.75), (1, 1.4)])
    cm = stroke((H, W), C, w)
    out = comp(out, cm, np.array([40., 16., 14.]))
    # nose: a short tick under the tip on the axis (the near-front originals draw only a small mark)
    Cn = spline([(796.4, 330.6), (798.6, 333.4), (801.6, 334.3), (804.4, 333.4)], step=0.1)
    wn = taper_w(Cn, 1.5, t0=3.0, t1=2.5, wmin=0.4)
    cn = stroke((H, W), Cn, wn)
    out = comp(out, cn, np.array([70., 34., 28.]))
    return out, np.maximum(cm, cn)


if __name__ == '__main__':
    import sys
    stage = sys.argv[1] if len(sys.argv) > 1 else 'all'
    img = load_rgb(os.path.join(F17, 'B/work/s2_result.png'))
    lab = np.asarray(Image.open(os.path.join(F17, 'B/maps/s1b_labels.png')))
    out, ci = chin(img)
    print('chin', ci)
    save_rgb(os.path.join(F17, 'B/work/s3a_chin.png'), out)


# ------------------------------------------------------------------ forehead
TEMPLE_L = [(726.0, 215.0), (716.5, 231.0), (709.5, 243.0), (705.0, 253.0)]


def hairline():
    """The bangs' lower edge across the forehead (bare: the visible hairline; clothed: hidden under the brim), left
    temple -> right temple, gently scalloped between the locks."""
    pts = [(726.0, 215.0), (738.0, 216.4), (750.0, 214.6), (761.0, 215.8), (772.0, 213.6), (786.0, 215.0), (803.0, 212.5),
           (840.0, 212.5), (848.0, 215.0), (858.0, 213.6), (866.0, 215.4), (874.0, 215.0)]
    return spline(pts, step=0.1)


def temple(sign):
    pts = TEMPLE_L if sign < 0 else [(2 * AX - x, y) for x, y in TEMPLE_L]
    return spline(pts, step=0.1)


def line_pts(J, lid):
    for l in J['lines']:
        if l['id'] == lid:
            return np.array(l['pts'], float), np.array(l['w'], float)
    raise KeyError(lid)


def norm_conv(img, valid, sigma):
    v = valid.astype(np.float64)
    num = np.stack([ndi.gaussian_filter(img[..., c] * v, sigma) for c in range(3)], -1)
    den = ndi.gaussian_filter(v, sigma)[..., None]
    return num / np.maximum(den, 1e-6), den[..., 0]


def lock_mask(shape, J):
    """The big lock between the eyes: the band between line L012 (left) and L009 + L017 (right), with the lines."""
    H, W = shape[:2]
    A, wa = line_pts(J, 'L012')
    B1, wb1 = line_pts(J, 'L009')
    B2, wb2 = line_pts(J, 'L017')
    ka = (A[:, 1] >= 195) & (A[:, 1] <= 300)
    k1 = (B1[:, 1] >= 195) & (B1[:, 1] <= 231)
    k2 = (B2[:, 1] >= 231) & (B2[:, 1] <= 300)
    A, wa = A[ka], wa[ka]

    def topdown(P, w):
        return (P[::-1], w[::-1]) if P[0, 1] > P[-1, 1] else (P, w)
    P1, w1 = topdown(B1[k1], wb1[k1])
    P2, w2 = topdown(B2[k2], wb2[k2])
    B = np.vstack([P1, P2])
    wb = np.concatenate([w1, w2])
    if A[0, 1] > A[-1, 1]:
        A, wa = A[::-1], wa[::-1]
    poly = np.vstack([A, B[::-1]])
    m = np.zeros((H, W), np.uint8)
    cv2.fillPoly(m, [np.rint(poly).astype(np.int32)], 1)
    lines = np.maximum(stroke((H, W), A, wa + 1.0), stroke((H, W), B, wb + 1.0)) > 0.1
    return (m > 0) | lines


def forehead(img, lab, J):
    H, W = img.shape[:2]
    out = img.copy()
    lock = lock_mask(img.shape, J)
    # zone: below the visor brim line, between the new temple edges and above the upper lids
    TL, TR = temple(-1), temple(1)
    HL = hairline()
    zpoly = np.vstack([TL, [(708.0, 247.5), (792.0, 247.5), (808.0, 247.5), (893.0, 247.5)], TR[::-1], HL[::-1]])
    zone = np.zeros((H, W), np.uint8)
    cv2.fillPoly(zone, [np.rint(zpoly).astype(np.int32)], 1)
    zone = zone > 0
    yy, xx = np.mgrid[0:H, 0:W]
    eyes = np.isin(lab, [5, 6, 7])
    eyes_d = ndi.binary_dilation(eyes, iterations=2)
    old_brow = lab == 8
    for f in J['fills'][:2]:
        m = np.zeros((H, W), np.uint8)
        cv2.fillPoly(m, [np.rint(np.array(f['poly'])).astype(np.int32)], 1)
        old_brow |= m > 0
    for lid in ('L014', 'L016', 'L018', 'L019', 'L020'):
        P, w = line_pts(J, lid)
        c = stroke((H, W), P, np.maximum(w, 1.0) + 2.0)
        old_brow |= c > 0.05
    old_brow = ndi.binary_dilation(old_brow, iterations=2) & ~eyes_d & (yy < 252) & (yy > 210)
    nonskin = np.isin(lab, [2, 11, 13, 8, 0, 1]) | old_brow
    # dark ink of strands crossing the zone (re-inked in s2) also goes: luma well below the skin there
    # the whole forehead zone is rebuilt as one smooth skin field (no leftover shading of the old hair wedges)
    R = zone & ~lock & ~eyes_d & (yy < 247)
    # halo just outside the lock lines inside the zone
    ring = ndi.binary_dilation(lock, iterations=2) & ~lock & zone & ~eyes_d
    R |= ring
    # skin field: multi-scale normalised convolution of clean skin, then a harmonic fill of R whose boundary values are
    # the real pixels where they are clean skin and the smooth field elsewhere (no hair colour bleeds in, no seams)
    clean = (lab == 3) & ~ndi.binary_dilation(R | old_brow | (luma(img) < 120), iterations=2) & (yy > 195) & (yy < 300)
    S = np.zeros_like(img); got = np.zeros((H, W), bool)
    for sg, th in ((4.0, 0.15), (8.0, 0.08), (16.0, 0.02), (32.0, 1e-6)):
        Sk, den = norm_conv(img, clean, sg)
        use = (den > th) & ~got
        S[use] = Sk[use]; got |= use
    work = img.copy()
    bnd = ndi.binary_dilation(R, iterations=1) & ~R
    notclean = bnd & ~clean
    work[notclean] = S[notclean]
    out = harmonic_fill(work, R)
    out[~R] = img[~R]
    # soft hand-over to the real lid shading at the zone's bottom (rows 236-247) where the old pixel is clean skin
    a = np.clip((247.0 - yy) / 11.0, 0, 1)[..., None]
    keep_old = R & (lab == 3) & (yy >= 236) & (luma(img) > 120)
    blend = out * a + img * (1 - a)
    out[keep_old] = blend[keep_old]
    # hair remnants of the old wedges below the zone, down to the eyes (between the temple edges)
    zone2 = np.zeros((H, W), np.uint8)
    z2 = np.vstack([TL, [(705.0, 262.0), (895.0, 262.0)], TR[::-1]])
    cv2.fillPoly(zone2, [np.rint(z2).astype(np.int32)], 1)
    rem = (zone2 > 0) & ~zone & ~lock & ~eyes_d & ~((lab == 3) & (luma(img) > 125)) & (yy >= 245)
    rem = ndi.binary_dilation(rem, iterations=1) & (zone2 > 0) & ~zone & ~lock & ~eyes_d
    if rem.any():
        w2 = out.copy()
        b2 = ndi.binary_dilation(rem, iterations=1) & ~rem
        nc = b2 & ~((lab == 3) & (luma(img) > 120))
        w2[nc] = S[nc]
        f2 = harmonic_fill(w2, rem)
        out[rem] = f2[rem]
    R = R | rem
    # old brow tails outside the zone (over hair) -> hair
    tail = old_brow & ~zone & ~lock
    hair_ok = np.isin(lab, [2, 13]) & ~ndi.binary_dilation(old_brow, iterations=2) & (luma(img) > 120)
    Hf, _ = norm_conv(img, hair_ok, 3.0)
    out[tail] = Hf[tail]
    # skin -> hair beyond the new temple edges inside the band right next to them (keeps the hair mass continuous)
    band = np.zeros((H, W), bool)
    for T, sgn in ((TL, -1), (TR, 1)):
        m = np.zeros((H, W), np.uint8)
        side = np.vstack([T, [(T[-1, 0] + sgn * 30, T[-1, 1])], [(T[0, 0] + sgn * 30, T[0, 1])]])
        cv2.fillPoly(m, [np.rint(side).astype(np.int32)], 1)
        band |= m > 0
    toh = band & np.isin(lab, [3, 8]) & ~eyes_d & (yy < 246)
    out[toh] = Hf[toh]
    # the temple edge lines (crisp, heavier at the top, tapering into the tip) and the lock separation above the tip
    ink = np.zeros((H, W), np.float32)
    for T, sgn in ((TL, -1), (TR, 1)):
        ink = np.maximum(ink, stroke((H, W), T, taper_w(T, 2.0, t0=0, t1=9, wmin=0.4)))
        tip = T[-1]
        Ct = spline([tip, (tip[0] + sgn * 5.0, tip[1] - 9.0), (tip[0] + sgn * 8.5, tip[1] - 20.0)], step=0.1)
        ink = np.maximum(ink, stroke((H, W), Ct, taper_w(Ct, 1.5, t0=5, t1=8, wmin=0.4)))
    HLs = HL[(HL[:, 0] < 798) | (HL[:, 0] > 845)]
    # hairline ink only where the bare head has hair above it (left lock x < 770, right side x > 871); over the
    # bare forehead triangles there is skin above, so no line there (clothed: all of it is under the brim)
    for seg, t0, t1 in ((HL[HL[:, 0] < 771], 0, 6), (HL[HL[:, 0] > 870], 4, 0)):
        ink = np.maximum(ink, stroke((H, W), seg, taper_w(seg, 1.7, t0=t0, t1=t1, wmin=0.5)))
    out = comp(out, ink * ~eyes_d, INK)
    return out, dict(R=R, lock=lock, zone=zone, ink=ink)


# ------------------------------------------------------------------ eyes
def fill_split(img, lab, hole, yy):
    """Fill hole pixels with hair or skin, each by the class of the nearest clean pixel outside the hole (so an old
    line over the hair becomes hair and over the face becomes skin), each side by a harmonic fill whose boundary
    values come from its own class only."""
    H, W = hole.shape
    Yl = luma(img)
    known = ~hole & (Yl > 110)
    skin = known & np.isin(lab, [3, 14, 10, 9, 12])
    hair = known & np.isin(lab, [2, 13])
    cls = np.zeros((H, W), np.int8); cls[skin] = 1; cls[hair] = 2
    unk = cls == 0
    _, (iy, ix) = ndi.distance_transform_edt(unk, return_indices=True)
    near = cls[iy, ix]
    out = img.copy()
    for k, valid in ((1, skin), (2, hair)):
        part = hole & (near == k)
        if not part.any():
            continue
        Sfield = np.zeros_like(img); got = np.zeros((H, W), bool)
        for sg, th in ((2.0, 0.15), (4.0, 0.08), (8.0, 0.02), (24.0, 1e-6)):
            Sk, den = norm_conv(img, valid, sg)
            use = (den > th) & ~got
            Sfield[use] = Sk[use]; got |= use
        work = out.copy()
        bnd = ndi.binary_dilation(part, iterations=1) & ~part
        nc = bnd & ~valid
        work[nc] = Sfield[nc]
        f = harmonic_fill(work, part)
        out[part] = f[part]
    return out



def eye_transplant(img, lab, lock, reg_path, v14_path, v14_lab_path):
    """v14's right eye (liner, lashes, white, iris, star, crease) -> r1's right-eye position by the ECC affine of
    registration_r1.json (one Lanczos resample, clamped to the source's local range so there is no ringing), and its
    mirror about the axis -> the left eye. The eye's own pixels only (a crossing contour line below the wing and the
    skin around are not copied). Old r1 eye pixels outside the new eyes are rebuilt as skin. The lock stays on top."""
    H, W = img.shape[:2]
    R = json.load(open(reg_path))['features']['eye_R']
    A = np.array(R['ecc']['A'], float)
    v14 = load_rgb(v14_path)
    l14 = np.asarray(Image.open(v14_lab_path))
    yy, xx = np.mgrid[0:H, 0:W]
    # source mask in v14 coordinates
    wi = np.isin(l14, [5, 6])
    box = (xx >= 812) & (xx <= 905) & (yy >= 238) & (yy <= 290)
    wi &= box
    hull = np.zeros((H, W), np.uint8)
    pts = np.stack(np.nonzero(wi)[::-1], 1).astype(np.int32)
    cv2.fillConvexPoly(hull, cv2.convexHull(pts), 1)
    hull = ndi.binary_dilation(hull > 0, iterations=5)
    wing = np.zeros((H, W), np.uint8)
    cv2.fillPoly(wing, [np.array([(868, 249), (902, 246), (888, 258), (882, 264), (872, 262)], np.int32)], 1)
    Y14 = luma(v14)
    liner = np.isin(l14, [7, 11]) | (Y14 < 90)
    src = (wi | ((hull | (wing > 0)) & liner)) & box
    # crease line above the eye
    cre = np.zeros((H, W), np.uint8)
    cv2.fillPoly(cre, [np.array([(826, 253), (836, 244), (858, 240), (877, 244), (880, 249), (858, 247), (836, 252)], np.int32)], 1)
    src |= (cre > 0) & (Y14 < 150)
    # alpha: white/iris copied as they are; liner, lashes and crease are UN-COMPOSITED from v14's local background
    # (its skin or hair) so they go onto the new background with their own coverage and no pale fringe
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
    Bg = np.stack([cv2.morphologyEx(v14[..., c].astype(np.float32), cv2.MORPH_CLOSE, k) for c in range(3)], -1).astype(np.float64)
    Yb = luma(Bg)
    inkm = (src | ndi.binary_dilation(src, iterations=1)) & ~wi
    c = np.clip((Yb - Y14) / np.maximum(Yb - 8.0, 30.0), 0, 1)
    c[~inkm] = 0
    col = np.clip((v14 - Bg * (1 - c[..., None])) / np.maximum(c[..., None], 1e-3), 0, 255)
    col[c < 0.25] = INK
    lay14 = np.where(wi[..., None], v14, col)
    a14 = np.where(wi, 1.0, c).astype(np.float32)
    # white/iris boundary pixels next to the liner keep alpha 1; outside the eye nothing
    a14[~(wi | inkm)] = 0
    # warp v14 -> target (A maps v14 coords to target coords)
    Ai = cv2.invertAffineTransform(A)
    mapx = (Ai[0, 0] * xx + Ai[0, 1] * yy + Ai[0, 2]).astype(np.float32)
    mapy = (Ai[1, 0] * xx + Ai[1, 1] * yy + Ai[1, 2]).astype(np.float32)
    x0, x1, y0, y1 = 790, 930, 225, 305
    sl = (slice(y0, y1), slice(x0, x1))
    mx, my = mapx[sl], mapy[sl]
    # premultiplied warp (colour * alpha and alpha with the same Lanczos kernel), clamped to the local source range
    pm = lay14 * a14[..., None]
    wpm = np.stack([cv2.remap(pm[..., c].astype(np.float32), mx, my, cv2.INTER_LANCZOS4) for c in range(3)], -1)
    aw = np.clip(cv2.remap(a14, mx, my, cv2.INTER_LANCZOS4), 0, 1)
    lo = np.stack([cv2.remap(ndi.minimum_filter(pm[..., c], 3).astype(np.float32), mx, my, cv2.INTER_NEAREST) for c in range(3)], -1)
    hi = np.stack([cv2.remap(ndi.maximum_filter(pm[..., c], 3).astype(np.float32), mx, my, cv2.INTER_NEAREST) for c in range(3)], -1)
    wpm = np.clip(wpm, lo, hi)
    alo = cv2.remap(ndi.minimum_filter(a14, 3), mx, my, cv2.INTER_NEAREST)
    ahi = cv2.remap(ndi.maximum_filter(a14, 3), mx, my, cv2.INTER_NEAREST)
    aw = np.clip(aw, alo, ahi)
    warped = np.clip(wpm / np.maximum(aw[..., None], 1e-3), 0, 255)
    aw[aw < 0.02] = 0
    layerR = np.zeros((H, W, 3)); alphaR = np.zeros((H, W), np.float32)
    layerR[sl] = warped; alphaR[sl] = aw
    # mirror about x = AX (pixel centres: x -> 2*AX - x)
    layerL = np.zeros_like(layerR); alphaL = np.zeros_like(alphaR)
    xs_src = np.arange(W)
    xm = (2 * AX - xs_src).astype(int)
    ok = (xm >= 0) & (xm < W)
    layerL[:, xs_src[ok]] = layerR[:, xm[ok]]
    alphaL[:, xs_src[ok]] = alphaR[:, xm[ok]]
    # drop tiny isolated bits of the eye layer (stray crease pixels), keep the eye and its lines
    for al in (alphaR, alphaL):
        lb, n = ndi.label(al > 0.05, np.ones((3, 3)))
        if n:
            sz = ndi.sum(np.ones_like(al), lb, np.arange(1, n + 1))
            small = np.isin(lb, np.nonzero(sz < 25)[0] + 1)
            al[small] = 0
    newm = (alphaR > 0.05) | (alphaL > 0.05)
    # erase the old r1 eyes outside the new ones: labels white/iris/liner and the old crease lines, dilated
    old = np.isin(lab, [5, 6, 7]) & (yy > 240) & (yy < 300)
    for lid in ('L021', 'L022', 'L026', 'L030', 'L020'):
        pass
    old = ndi.binary_dilation(old, iterations=2)
    crease_old = np.zeros((H, W), np.uint8)
    for sgn in (-1, 1):
        poly = np.array([(AX + sgn * 25, 256), (AX + sgn * 36, 247), (AX + sgn * 60, 244), (AX + sgn * 82, 248),
                         (AX + sgn * 85, 254), (AX + sgn * 60, 251), (AX + sgn * 36, 256)], np.float32)
        cv2.fillPoly(crease_old, [np.rint(poly).astype(np.int32)], 1)
    old |= (crease_old > 0) & (luma(img) < 175)
    old |= ((crease_old > 0) | old) & np.isin(lab, [2, 13]) & (yy > 244)
    hole = old & ~newm & ~lock
    out = img.copy()
    if hole.any():
        out = fill_split(img, lab, hole, yy)
    # upper-lid band between the temple edges: rebuilt as clean skin (old wedge remnants, blotches), boundary values
    # next to the new eyes and hair replaced by the smooth skin field; a soft lid shadow above the new upper liner
    TL, TR = temple(-1), temple(1)
    ub = np.zeros((H, W), np.uint8)
    up = np.vstack([TL[np.argmin(np.abs(TL[:, 1] - 238.0)):], [(TL[-1, 0] - 4, 268.0), (TR[-1, 0] + 4, 268.0)],
                    TR[np.argmin(np.abs(TR[:, 1] - 238.0)):][::-1]])
    cv2.fillPoly(ub, [np.rint(up).astype(np.int32)], 1)
    newd = ndi.binary_dilation((alphaR > 0.3) | (alphaL > 0.3), iterations=1)
    U = (ub > 0) & ~newd & ~lock & (yy >= 238)
    # keep the temple lines and their hair side: only pixels inside (right of TL, left of TR)
    inside = np.zeros((H, W), np.uint8)
    ip = np.vstack([TL, [(TL[-1, 0], 300.0), (TR[-1, 0], 300.0)], TR[::-1]])
    cv2.fillPoly(inside, [np.rint(ip).astype(np.int32)], 1)
    U &= ndi.binary_erosion(inside > 0, iterations=2)
    # only above the eyes' horizontal extent (below the wings stays as is)
    U &= (yy <= 262)
    if U.any():
        clean = (lab == 3) & ~U & ~ndi.binary_dilation(old | (luma(out) < 120), iterations=2) & (yy > 200) & (yy < 330)
        S = np.zeros_like(out); got = np.zeros((H, W), bool)
        for sg, th in ((3.0, 0.15), (6.0, 0.08), (12.0, 0.02), (24.0, 1e-6)):
            Sk, den = norm_conv(out, clean, sg)
            use = (den > th) & ~got
            S[use] = Sk[use]; got |= use
        work = out.copy()
        bnd = ndi.binary_dilation(U, iterations=1) & ~U
        nc = bnd & ~clean
        work[nc] = S[nc]
        f = harmonic_fill(work, U)
        out[U] = f[U]
        # lid shadow: up to 5 px above the new upper liner
        top_of_eye = ndi.binary_dilation(newm, structure=np.array([[0, 1, 0], [0, 1, 0], [0, 0, 0]], bool), iterations=5) & ~newm
        sh = U & top_of_eye
        d = ndi.distance_transform_edt(~newm)
        k = np.clip(1 - (d - 1) / 5.0, 0, 1) * sh
        out = out * (1 - 0.10 * k[..., None])
    # composite: the eyes, then the lock back on top
    for layer, alpha in ((layerR, alphaR), (layerL, alphaL)):
        a = (alpha * ~lock)[..., None]
        out = out * (1 - a) + layer * a
    # iris centres (for the report): cyan-ish pixels
    hh, ss, vv = None, None, None
    return out, dict(newmask=newm, A=A.tolist())
