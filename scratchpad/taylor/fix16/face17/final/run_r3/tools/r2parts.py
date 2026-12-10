"""r2parts.py - fix round 2 parts for the v17face front head (drawn on the head crop by top.py).

Every new pixel is a vector stroke / polygon (4x supersampled, v14's ink edge sigma 0.35), a flat cel fill from the
palette, or a refill of neighbouring pixels (normalised convolution / fitted surface). No image-model pixels.
"""
import numpy as np
from scipy import ndimage as ndi

import a2
from a2 import (OX, OY, CW, CH, SH, AX, XX, YY, INK, luma, catmull, resample, normals, offset, fillc, strokec,
                over, mul, norm_fill, HAIR, HAIR_MID, HAIR_SH, HAIR_HL)


def smooth01(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def skinlike(img):
    Y_ = luma(img)
    return ((img[..., 0] - img[..., 2]) > 50) & ((img[..., 0] - img[..., 1]) > 40) & (Y_ > 95) & (Y_ < 225)


def hairlike(img):
    Y_ = luma(img)
    rb = img[..., 0] - img[..., 2]
    return (Y_ > 120) & (rb > 15) & (rb < 95) & ((img[..., 0] - img[..., 1]) < 42)


def xs_of(C, y):
    """x of a (monotonic in y) polyline at rows y."""
    D, _ = resample(np.asarray(C, float), 0.25)
    o = np.argsort(D[:, 1])
    return np.interp(y, D[o, 1], D[o, 0])


# ===================================================================== R4 / D seams: image-left side hair
def flatten_left_hair(img):
    """R4 + design 'patch seams': r1's soft, mottled light-hair texture in the image-left side hair (x 598..770,
    y 225..446) is flattened to the flat cel hair tone the repainted boxes use, so no box edge (y 338/339,
    x 686/688) is left. Only pixels within a small colour distance of the hair tone change (ink, its
    anti-aliasing, cel shadows and the rim band are far from it); the soft whitish streaks along the lock edges
    (r1's airbrushed sheen) go too and are redrawn later as crisp tapered strokes."""
    reg = (XX >= 598) & (XX <= 770) & (YY >= 225) & (YY <= 446)
    d = np.sqrt(((img - HAIR) ** 2).sum(-1))
    Y_ = luma(img)
    sat = img.max(-1) - img.min(-1)
    near = d < 22.0
    # soft whitish sheen (between the hair tone and the highlight tone), not next to ink
    whit = (Y_ > 222) & (Y_ < 247) & (sat > 12) & (sat < 70) & ((img[..., 0] - img[..., 2]) < 70)
    dark = Y_ < 150
    whit &= ~ndi.binary_dilation(dark, iterations=1)
    m = reg & (near | whit) & hairlike(img) | (reg & whit)
    out = img.copy()
    out[m] = HAIR
    return out


def left_sheen_stroke(img):
    """R4: the white highlight along the lock edge (x ~693 -> 683, y 296..370) as ONE tapered stroke (it used to
    start abruptly at the old box edge y 339)."""
    C = catmull([(693.4, 297.0), (691.0, 310.0), (688.9, 323.0), (686.9, 337.0), (685.1, 351.0), (683.8, 366.0)],
                n_per=12)
    a = strokec(C, [(0, 0.15), (0.12, 1.7), (0.55, 1.9), (0.85, 1.2), (1, 0.1)])
    clip = hairlike(img) | (luma(img) > 200)
    return over(img, HAIR_HL, a * clip)


# ===================================================================== R1 / stray strand: lock tip by the nose
# signature lock beside the nose bridge: the face-side edge RE runs to a clean point, the inner line IL (main
# lock's right edge) continues down the cheek; the pointed prong between them separates from the main lock at B.
RE_PTS = [(818.9, 258.0), (815.8, 264.0), (812.5, 270.0), (809.2, 276.0), (805.9, 282.0), (802.3, 288.0),
          (798.5, 294.0), (794.4, 300.0), (790.5, 305.2), (786.6, 309.6)]
IL_PTS = [(806.0, 262.0), (801.2, 270.0), (794.6, 280.0), (787.0, 290.0), (783.2, 295.0), (779.2, 300.0),
          (774.6, 305.0), (770.0, 310.0), (765.6, 315.0), (761.2, 320.0)]
B_Y = 293.0
LE_PTS = [(784.7, 293.0), (785.3, 299.0), (786.0, 304.5), (786.6, 309.6)]


def lock_prong(img):
    RE = catmull(RE_PTS, n_per=12)
    IL = catmull(IL_PTS, n_per=12)
    LE = catmull(LE_PTS, n_per=12)
    ys = YY[:, 0]
    xre = xs_of(RE, ys)[:, None]
    xil = xs_of(IL, ys)[:, None]
    xle = xs_of(LE, ys)[:, None]
    box = (XX > 755) & (XX < 830) & (YY > 255) & (YY < 324)
    sk = skinlike(img)
    # 1. skin right of RE (old tangled lines, tail): refilled from the skin 6..16 px right of RE
    right = box & (XX > xre + 0.9) & (XX < xre + 9.0) & (YY > 259) & (YY < 322)
    right |= box & (YY >= 309.0) & (XX > xil + 1.6) & (XX < xil + 30) & (YY < 322)
    known = box & sk & (XX > xre + 9.0) & (XX < xre + 22) & (YY > 255)
    known |= box & sk & (YY >= 309.0) & (XX > xre + 4) & (YY < 324)
    img = np.where(right[..., None], norm_fill(img, known & ~right, right, sigmas=(2, 4, 8, 16)), img)
    # 2. the notch between the main lock and the prong (below B): skin
    notch = box & (YY > B_Y) & (YY < 312) & (XX > xil + 1.0) & (XX < xle - 0.5)
    known2 = box & sk & (((XX > xre + 4) & (YY > 296)) | ((YY > 311) & (XX > xil + 3))) & ~notch
    img = np.where(notch[..., None], norm_fill(img, known2, notch, sigmas=(2, 4, 8, 16)), img)
    # 3. the prong: flat hair between IL (above B) / LE (below B) and RE, a cel shade along its inner side and a
    # fine highlight near its lit edge
    Lb = np.vstack([IL[IL[:, 1] <= B_Y], LE[LE[:, 1] > B_Y]])
    poly = np.vstack([RE, Lb[::-1]])
    cov = fillc(poly)
    img = over(img, HAIR, cov)
    inner = np.vstack([Lb, offset(resample(Lb, 0.5)[0], -2.6)[::-1]])
    shw = fillc(inner) * cov * np.clip((ys[:, None] - 262.0) / 6.0, 0, 1)
    img = over(img, HAIR_MID, shw)
    hl = catmull([(811.0, 266.0), (806.6, 274.0), (802.0, 282.0), (797.8, 289.0)], n_per=10)
    img = over(img, HAIR_HL, strokec(hl, [(0, 0.1), (0.3, 1.5), (0.7, 1.2), (1, 0.1)]) * cov)
    # 4. inks: RE (>= 1.5 px, tapering only over the last 4 px), LE into the tip, IL as one continuous line
    #    (a fine interior line above B, the main lock's edge below it)
    Ls = resample(RE, 0.25)[1][-1]
    img = over(img, INK, strokec(RE, [(0, 1.9), (0.6, 1.8), (1 - 4.0 / Ls, 1.55), (1, 0.25)]))
    img = over(img, INK, strokec(LE, [(0, 1.3), (0.5, 1.15), (1, 0.25)]))
    Li = resample(IL, 0.25)[1][-1]
    tb = (B_Y - 262.0) / (320.0 - 262.0)
    img = over(img, INK, strokec(IL, [(0, 0.0), (0.12, 0.6), (tb * 0.9, 1.15), (tb, 1.5), (tb + 0.1, 1.8),
                                      (1, 1.9)]))
    return img


# ===================================================================== R2: dashes at the inner lid crease ends
# per eye: the lid span (x) and the span of the one crease arc that clean_lids draws (t 0.16..0.97)
LIDS = {-1: dict(span=(718, 776), arc=(719, 767)), 1: dict(span=(823, 882), arc=(832, 881))}


def lid_dashes(img, eye_lays):
    """R2: hard 1 px marks on the upper lids are painted out - the diagonal dashes at the inner end of each crease
    and the aliased second crease line under the arc (x 735..761 / 838..864, rows 250..251) that ended square at
    both ends. Per column the first dark run at the arc's height (rows 243..249) is the crease arc (clean_lids' one
    tapered arc) and stays; every other thin dark mark between it and the liner body (a 3x3 opening keeps the thick
    liner) that is not a hair lock's ink is refilled from the lid band around it (only pixels clearly darker than
    the band go, so the band keeps its own edge)."""
    Y_ = luma(img)
    out = img.copy()
    liner = ndi.binary_opening(Y_ < 70, structure=np.ones((3, 3)))
    liner = ndi.binary_dilation(liner, iterations=1)
    hairpx = hairlike(img) & (Y_ > 185)
    nearhair = ndi.binary_dilation(hairpx, iterations=2)
    for side, L in LIDS.items():
        xa, xb = L['span']
        aa, ab = L['arc']
        B = (XX >= xa) & (XX <= xb) & (YY >= 243) & (YY <= 266)
        dark = B & (Y_ < 100) & ~liner & ~nearhair
        keep = np.zeros_like(dark)
        for x in range(xa, xb + 1):
            if not (aa <= x <= ab):
                continue
            c = x - OX
            rows = np.nonzero(dark[:, c])[0]
            if not len(rows) or rows[0] + OY > 249:
                continue
            r = rows[0]
            while r < dark.shape[0] and dark[r, c] and r + OY <= 249:
                keep[r, c] = True
                r += 1
        seed = dark & ~keep
        if not seed.any():
            continue
        cand = B & (Y_ >= 100) & (Y_ < 140) & ~ndi.binary_dilation(keep | liner, iterations=1)
        bandY = float(np.median(Y_[cand])) if cand.any() else 115.0
        grow = ndi.binary_dilation(seed, iterations=1) & B & (Y_ < bandY - 5) & ~liner & ~nearhair
        grow &= ~ndi.binary_dilation(keep, iterations=1)
        dash = seed | grow
        known = B & ~dash & (Y_ > 100) & ~nearhair & ~liner & ~keep
        out = np.where(dash[..., None], norm_fill(img, known, dash, sigmas=(1.0, 2, 4, 8)), out)
    return out


# ===================================================================== R3 / nose glyph: near-front nose
def nose_front(img):
    """R3 + 'nose drawn as a 3/4 glyph': the hooked tip stroke and r1's one-sided shade wedge are removed (refilled
    by a smooth skin surface fitted around the nose); the nose is a small symmetric cel tip shadow centred on the
    axis plus a small highlight dot, as near-front panels draw it (7570699c draws no nose line)."""
    box = (XX >= 776) & (XX <= 823) & (YY >= 298) & (YY <= 344)
    Y_ = luma(img)
    inner = (XX >= 778) & (XX <= 814) & (YY >= 304) & (YY <= 340)
    ring = box & ~inner & skinlike(img) & (Y_ > 140)
    ky, kx = np.nonzero(ring)

    def basis(x, y):
        u, v = (x - AX) / 20.0, (y - 321.0) / 20.0
        return np.stack([np.ones_like(u), u, v, u * u, u * v, v * v], -1)
    A_ = basis(XX[ky, kx], YY[ky, kx])
    ref = np.zeros_like(img)
    Ar = basis(XX, YY)
    for c in range(3):
        coef, *_ = np.linalg.lstsq(A_, img[ky, kx, c], rcond=None)
        ref[..., c] = Ar @ coef
    hair = ndi.binary_dilation(hairlike(img) & (Y_ > 180), iterations=2)
    inkp = ndi.binary_dilation((Y_ < 118) & (YY < 313), iterations=1)
    m = inner & ~hair & ~inkp
    feather = np.clip(np.minimum.reduce([XX - 777, 814 - XX, YY - 304, 340 - YY]) / 2.0, 0, 1) * m
    img = img * (1 - feather[..., None]) + ref * feather[..., None]
    # tip shadow: a short symmetric lens under the tip (6 px wide), cel edge
    t = np.linspace(-1, 1, 41)
    cx, cy, hw, hh = AX, 331.6, 3.0, 1.25
    top = np.stack([cx + hw * t, cy - hh * (1 - t ** 2) ** 0.8 * 0.55], 1)
    bot = np.stack([cx + hw * t[::-1], cy + hh * (1 - t[::-1] ** 2) ** 0.8], 1)
    cov = fillc(np.vstack([top, bot]), sigma=0.45)
    img = mul(img, np.array([0.80, 0.70, 0.68]), cov)
    # highlight dot on the tip (centred)
    hd = fillc(np.stack([AX + 0.9 * np.cos(np.linspace(0, 2 * np.pi, 24)),
                         326.4 + 0.8 * np.sin(np.linspace(0, 2 * np.pi, 24))], 1), sigma=0.45)
    img = over(img, np.array([252.0, 226.0, 210.0]), hd * 0.6)
    return img


def mouth_line(img):
    """Design (mouth too narrow): one thin closed line (N1), 43 px (x 778..821), centred on the axis."""
    xs = np.linspace(778.0, 821.0, 100)
    ys = 362.8 + 0.35 * np.sin(np.pi * (xs - 778.0) / 43.0)
    return over(img, INK, strokec(np.stack([xs, ys], 1), [(0, 0.35), (0.16, 1.5), (0.5, 1.8), (0.84, 1.5),
                                                          (1, 0.35)]))


# ===================================================================== square-on: image-left cheek contour
def _first_run(row, start, step, thr=110):
    """Centre (darkness-weighted) and extent of the first dark run met walking from index start by step."""
    n = len(row)
    i = start
    while 0 <= i < n and row[i] >= thr:
        i += step
    if not (0 <= i < n):
        return None
    lo = hi = i
    while lo > 0 and row[lo - 1] < 100:
        lo -= 1
    while hi < n - 1 and row[hi + 1] < 100:
        hi += 1
    w = np.clip((110 - row[lo:hi + 1]) / 105, 0, 1)
    xs = np.arange(lo, hi + 1)
    return float((w * xs).sum() / max(w.sum(), 1e-6)), lo, hi


def measure_contour(img, x0, x1, ys):
    """Image-right face contour: centre of the first dark run met walking right from the skin (x0) per row."""
    Y_ = luma(img)
    res = []
    for y in ys:
        r = int(y - OY)
        row = Y_[r, x0 - OX:x1 - OX]
        f = _first_run(row, 0, 1)
        if f is not None:
            res.append((float(y), f[0] + x0))
    return res


Y_TOP, Y_FULL0, Y_FULL1, Y_BOT = 280.0, 291.0, 330.0, 346.0


def cheek_left(img, right_c):
    """Square-on (M1): the image-left cheek contour is re-inked as the mirror of the image-right one (measured
    centreline right_c: list of (y, x)) over y 291..330, blending from / back to the old line over 280..291 and
    330..346 (no kink at the eye corner or where the big lock crosses), without the outward corner at y 298..316.
    The side hair between the outer line and the new contour is repainted flat (its two khaki cel tones) and the
    ear line now leaves the new contour at y ~310 (as the image-right one does at y ~312) and merges into the old
    ear line by y ~336."""
    Y_ = luma(img)
    ys_m = np.array([p[0] for p in right_c])
    xm = 2 * AX - np.array([p[1] for p in right_c])
    xm = ndi.gaussian_filter1d(xm, 1.2, mode='nearest')
    rows = np.arange(int(Y_TOP), int(Y_BOT) + 1)
    old = []
    for y in rows:
        r = int(y - OY)
        x_skin = int(round(np.interp(y, ys_m, xm))) + 6 - OX
        f = _first_run(Y_[r], x_skin, -1)
        old.append(np.nan if f is None else f[0] + OX)
    old = np.array(old, float)
    ok = ~np.isnan(old)
    old = np.interp(rows, rows[ok], old[ok])
    old = ndi.gaussian_filter1d(old, 1.0, mode='nearest')
    s = smooth01((rows - Y_TOP) / (Y_FULL0 - Y_TOP)) * (1 - smooth01((rows - Y_FULL1) / (Y_BOT - Y_FULL1)))
    xt = old * (1 - s) + np.interp(rows, ys_m, xm) * s
    C = np.stack([xt, rows.astype(float)], 1)
    xc_at = lambda y: float(np.interp(y, rows, xt))
    # cel tones of the side hair (sampled from the untouched hair)
    def tone(x0, y0, x1, y1):
        b = img[y0 - OY:y1 - OY, x0 - OX:x1 - OX].reshape(-1, 3)
        b = b[luma(b[None])[0] > 120]
        return np.median(b, 0)
    k_in = tone(699, 326, 705, 334)
    k_out = tone(694, 298, 700, 306)
    # outer line (left boundary of the khaki) and the new ear line
    OL = catmull([(xc_at(282.5) - 1.0, 282.5), (703.6, 287.0), (699.6, 292.0), (697.4, 296.5), (696.0, 301.0),
                  (694.8, 307.0), (693.6, 312.0), (692.7, 318.0), (692.5, 323.0)], n_per=8)
    ye0 = 310.0
    EL = catmull([(xc_at(ye0) - 0.3, ye0), (704.2, 315.0), (700.6, 320.5), (697.8, 326.0), (695.9, 331.0),
                  (694.3, 336.0), (693.0, 341.0)], n_per=10)
    ys = YY[:, 0]
    xol = xs_of(OL, ys)[:, None]
    xel = xs_of(EL, ys)[:, None]
    xcc = np.interp(ys, rows, xt)[:, None]
    out = img.copy()
    # A. rows 288..325: everything between the outer line and the new contour -> outer khaki
    A = (YY > 282.5) & (YY < 325) & (XX > xol + 0.6) & (XX < xcc)
    out = np.where(A[..., None], k_out, out)
    # B. between the new ear line and the new contour (y 310..344) -> inner khaki
    Bm = (YY > ye0) & (YY < 344.5) & (XX > xel) & (XX < xcc)
    out = np.where(Bm[..., None], k_in, out)
    # C. rows 325..344 between the old ear line and the new ear line: outer khaki
    Cm = (YY >= 325) & (YY < 344.5) & (XX > xel - 4.5) & (XX <= xel) & (Y_ < 120) & (YY < 337)
    out = np.where(Cm[..., None], k_out, out)
    # D. old contour pieces on the skin side of the new stroke -> skin from further in (only if skin there)
    Yo = luma(out)
    sk = skinlike(out)
    for k, y in enumerate(rows):
        r = int(y - OY)
        c_from = int(np.ceil(xt[k] + 1.5 - OX))
        for c in range(c_from, c_from + 4):
            if Yo[r, c] < 150:
                src = None
                for c2 in range(c + 1, c + 7):
                    if sk[r, c2]:
                        src = out[r, c2]
                        break
                if src is not None:
                    out[r, c] = src
    Cs = catmull(C[::3], n_per=6)
    out = over(out, INK, strokec(Cs, [(0, 2.6), (0.5, 2.7), (1, 2.6)]))
    out = over(out, INK, strokec(EL, [(0, 1.2), (0.25, 1.9), (0.7, 2.2), (1, 2.3)]))
    out = over(out, INK, strokec(OL, [(0, 0.6), (0.25, 1.6), (0.6, 1.9), (1, 1.9)]))
    return out


# ===================================================================== R4: the side-hair edge line (one stroke)
EDGE_PTS = [(707.0, 282.8), (703.6, 287.0), (701.0, 290.0), (697.9, 295.0), (696.5, 300.0), (695.1, 305.0),
            (693.9, 310.0), (692.8, 315.0), (691.7, 320.0), (690.8, 325.0), (690.0, 330.0), (689.2, 335.0),
            (688.6, 340.0), (688.0, 345.0), (687.6, 350.0), (687.2, 355.0), (687.0, 360.0), (686.8, 366.0)]
EL_TAIL = [(695.9, 331.0), (694.3, 336.0), (692.6, 341.0), (690.6, 345.0), (688.4, 348.5)]


def left_edge(img):
    """R4: the edge where the cream side hair meets the khaki side hair (y 283..366) was OL over the old edge (thick
    at y 315..320 and 340..345, a 1-px grey line between): it is cleaned to a +-3 px band (cream on the left, the
    row's own khaki on the right, inks right of the band kept) and re-inked as one even stroke; the ear line's tail
    runs into it; the white highlight is laid again along its cream side."""
    E = catmull(EDGE_PTS, n_per=8)
    ys = YY[:, 0]
    xe = xs_of(E, ys)[:, None]
    Y_ = luma(img)
    out = img.copy()
    rowsok = (YY >= 284.0) & (YY <= 366.0)
    band = rowsok & (np.abs(XX - xe) <= 3.4)
    left = band & (XX < xe - 0.8)
    out[left] = HAIR
    right = band & (XX > xe + 0.8) & ~((Y_ < 110) & (XX > xe + 2.0))
    for y in range(284, 367):
        r = y - OY
        x0 = int(round(float(np.interp(y, E[:, 1], E[:, 0])) + 3.5)) - OX
        xs_ = [c for c in range(x0, x0 + 8) if Y_[r, c] >= 125][:3]
        if not xs_:
            continue
        tone = np.median(img[r, xs_], 0)
        m = right[r]
        out[r, m] = tone
    # the wedge between the edge and the ear line takes one tone (the outer khaki of the rows above), no step at
    # the old region boundary y 325
    EL = catmull([(704.2, 315.0), (700.6, 320.5), (697.8, 326.0)] + EL_TAIL, n_per=10)
    xl = xs_of(EL, ys)[:, None]
    k_out = np.median(img[315 - OY, int(np.interp(315, E[:, 1], E[:, 0]) + 4) - OX:][:3], 0)
    wedge = (YY >= 316.0) & (YY <= 348.0) & (XX > xe + 1.2) & (XX < xl - 0.6) & ((luma(out) >= 125) | (XX < xl - 1.6))
    out[wedge] = k_out
    out = over(out, INK, strokec(E, [(0, 0.9), (0.07, 1.9), (0.85, 1.9), (1, 1.3)]))
    T = catmull(EL_TAIL, n_per=8)
    out = over(out, INK, strokec(T, [(0, 2.2), (0.6, 2.0), (1, 1.4)]))
    return left_sheen_stroke(out)


# ===================================================================== R10: right temple edge into the wing
def temple_right(img, E, skinref):
    """R10: one hair edge from the bang edge into the liner wing (no fork, no cream sliver, no khaki speck): left of
    the edge clean skin (the lid / forehead skin field), right of it flat hair, the edge inked once."""
    ys = YY[:, 0]
    xe = xs_of(E, ys)[:, None]
    box = (XX >= 866) & (XX <= 898) & (YY >= 228) & (YY <= 257.5)
    Y_ = luma(img)
    eye_ink = (Y_ < 60) & (YY >= 248)
    keep = eye_ink                      # (the eye liner / wing ink is never repainted)
    # hair side: flat hair (the khaki speck and grey bits go)
    hs = box & (XX > xe + 0.8) & ~keep & (XX < xe + 12)
    img = np.where(hs[..., None], HAIR, img)
    # skin side: hair-coloured / light sliver pixels within 4 px of the edge become skin (from the skin in)
    sk = skinlike(img)
    ss = box & (XX < xe - 0.6) & (XX > xe - 5) & ~sk & ~keep & (Y_ > 60)
    known = box & sk & (XX < xe - 3) & (XX > xe - 14)
    img = np.where(ss[..., None], norm_fill(img, known, ss, sigmas=(1.5, 3, 6)), img)
    Ec = E[(E[:, 1] > 226) & (E[:, 1] < 259)]
    img = over(img, INK, strokec(Ec, [(0, 1.9), (0.6, 1.9), (0.9, 1.7), (1, 1.4)]))
    return img


# ===================================================================== R8: bare crown junction
def crown_restroke_wide(img, outline_path, half=62.0):
    """R8 (bare): the crown outline is inked again across |x - AX| < half, so the signature lock's edge strokes
    start under one clean black line (clean T-joins), and grey hatch remnants / halo pixels just under it are
    flattened to the crown hair tone first."""
    C = outline_path()
    D, s = resample(C, 0.25)
    sel = np.abs(D[:, 0] - AX) < half
    Dc = D[sel]
    # flatten the band 1.2..5 px under the outline centreline (x 805..856) where it is light-grey / halo
    from scipy.spatial import cKDTree
    tree = cKDTree(Dc)
    q = np.stack([XX.ravel(), YY.ravel()], 1)
    dist, _ = tree.query(q, distance_upper_bound=8)
    dist = dist.reshape(SH)
    yo = np.interp(XX, Dc[:, 0], Dc[:, 1])
    Y_ = luma(img)
    band = (dist > 1.4) & (dist < 5.5) & (YY > yo) & (XX > 805) & (XX < 857)
    grey = band & (np.abs(Y_ - luma(HAIR[None, None, :])[0, 0]) > 4) & (Y_ > 150)
    rimlike = (img[..., 2] > img[..., 0] - 5)
    img = np.where((grey & ~rimlike)[..., None], HAIR, img)
    w = np.interp(np.abs(Dc[:, 0] - AX), [0, 30, 40, half], [2.5, 2.5, 2.5, 2.6])
    a, _ = a2.stroke_coverage(Dc - [OX, OY], w, SH, ss=4, edge_sigma=a2.EDGE_SIGMA)
    fade = np.clip((half - np.abs(XX - AX)) / 6.0, 0, 1)
    return over(img, INK, a * fade)
