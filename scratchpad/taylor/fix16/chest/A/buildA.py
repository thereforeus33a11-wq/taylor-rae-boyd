"""Artist A (WARP + REDRAW) - fix16 front chest, clothed and bare.

python buildA.py [--debug]
Reads fix14/front/{bare,clothed}_v14.png (read only) and fix16/chest/measure/allowed_mask.png.
Writes A/bare_v16chest.png, A/clothed_v16chest.png, A/mask*.png.

Steps (left breast; the bare result is mirrored about x = 800, the clothed shirt is done per side):
 1  remove the old lower-contour ink below y CUT_Y (inpaint), v14 lateral ink above it is kept
 2  warp the pale (tee-covered) skin: dome top up 10 px (545 -> 535), lower pale stretched down to
    the new tan line; areola rows 572-596 identity. Bilinear on smooth skin only.
 3  one continuous form-shadow field S (core shadow crescent along the lower contour, thin
    reflected light next to the ink) applied to pale and tan alike (only the base tone changes at
    the tan line); tan underside base from v14 palette samples
 4  crisp tan line (4x coverage) at the new strip edge; cast shadow under the fold
 5  new fold ink: variable-width tapered stroke rendered at 4x, v14 ink colour, joined on the v14
    lateral line
 6  clothed: skin below the hem = bare result; hem band re-drawn as a 4x vector model fitted to
    v14 (rim, top ink, red, light stripe, bottom ink) at the new position; vacated shirt filled with
    v14 shirt pixels from just above (mirror column under the logo)
"""
import json
import os
import sys

import cv2
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
from scipy import ndimage as ndi

import geomA as G

HERE = G.HERE
ROOT = G.ROOT
F14 = os.path.join(ROOT, 'fix14', 'front')
MASK = np.asarray(Image.open(os.path.join(ROOT, 'fix16', 'chest', 'measure', 'allowed_mask.png')).convert('L')) > 127
MASK_DIST = ndi.distance_transform_edt(MASK)
DEBUG = '--debug' in sys.argv
SS = 4                      # supersampling factor for every hard edge
AA_SIGMA = 0.30             # px; final AA softness (v14 ink edges 10-90 ~1.4-1.5 px)

V14B = np.asarray(Image.open(os.path.join(F14, 'bare_v14.png')).convert('RGB')).astype(np.float64)
V14C = np.asarray(Image.open(os.path.join(F14, 'clothed_v14.png')).convert('RGB')).astype(np.float64)
H, W = V14B.shape[:2]
Y0, Y1, X0, X1 = 495, 690, 630, 971          # work box (contains the mask)
yy, xx = np.mgrid[Y0:Y1, X0:X1].astype(np.float64)
lum = lambda a: a[..., 0] * .299 + a[..., 1] * .587 + a[..., 2] * .114


def hexc(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)


# palette (v14 samples / target / side view)
INK = hexc('#120B09')          # v14 bare fold ink core
TAN_LIT = hexc('#E9A28B')      # v14 lit underside / rib tan
TAN_CORE = hexc('#C47A5F')     # target #C67A60, side #C6785E / #C2775C
TAN_CAST = hexc('#BA7256')     # target cast shadow at the ink (side #B97055)
PALE_LIT_REF = hexc('#F0C9AC')
PALE_SHADE = hexc('#DCB194')   # between v14 lateral edge #E0B89B and spec shade #E2B394 / #D7B093
RIB_TAN = hexc('#E3A086')


# ------------------------------------------------------------------------------------------
# 4x coverage helpers
# ------------------------------------------------------------------------------------------
def aa_down(cov_ss, sigma=AA_SIGMA):
    """box-average SSxSS blocks then a small gaussian (sigma in output px)."""
    h, w = cov_ss.shape[0] // SS, cov_ss.shape[1] // SS
    c = cov_ss[:h * SS, :w * SS].reshape(h, SS, w, SS).mean((1, 3))
    if sigma > 0:
        c = ndi.gaussian_filter(c, sigma, mode='nearest')
    return c


def ss_grid():
    ys = Y0 + (np.arange((Y1 - Y0) * SS) + 0.5) / SS - 0.5
    xs = X0 + (np.arange((X1 - X0) * SS) + 0.5) / SS - 0.5
    return np.meshgrid(xs, ys)


XS, YS = ss_grid()


def cov_below(curve_fn, x_lo, x_hi):
    """coverage of y > curve(x) for x in [x_lo, x_hi] (else 0)."""
    c = (YS > curve_fn(XS)) & (XS >= x_lo) & (XS <= x_hi)
    return aa_down(c.astype(float))


def stroke_polygon(P, Wd):
    d = np.gradient(P, axis=0)
    d /= np.maximum(np.hypot(d[:, 0], d[:, 1]), 1e-9)[:, None]
    n = np.stack([-d[:, 1], d[:, 0]], 1)
    left = P + n * (Wd[:, None] / 2)
    right = P - n * (Wd[:, None] / 2)
    return np.concatenate([left, right[::-1]], 0)


def cov_stroke(P, Wd, sigma=AA_SIGMA):
    poly = stroke_polygon(P, Wd)
    shift = 4
    pts = np.round(((poly - [X0 - 0.5, Y0 - 0.5]) * SS - 0.5) * (1 << shift)).astype(np.int32)
    canvas = np.zeros(((Y1 - Y0) * SS, (X1 - X0) * SS), np.uint8)
    cv2.fillPoly(canvas, [pts], 255, lineType=cv2.LINE_8, shift=shift)
    return aa_down(canvas / 255.0, sigma)


def mirror_box(a):
    """mirror an array on the work box about x = 800 (column c <-> 1600 - x)."""
    out = a.copy()
    cols = np.arange(X0, X1)
    src = 1600 - cols
    ok = (src >= X0) & (src < X1)
    out[:, ok] = a[:, src[ok] - X0]
    return out


def left_then_mirror(a, ref):
    """mirror the left half's CHANGES (vs ref) to the right half; right-half pixels whose mirror
    did not change keep ref (v14 is not bit-symmetric everywhere)."""
    m = mirror_box(a)
    mref = mirror_box(ref)
    changed_m = np.abs(m - mref).max(-1) > 0
    right = (np.arange(X0, X1) > 800)[None, :]
    out = a.copy()
    sel = right & changed_m
    out[sel] = m[sel]
    sel2 = right & ~changed_m
    out[sel2] = ref[sel2]
    return out


# ------------------------------------------------------------------------------------------
# Geometry fields on the work box (left breast; mirrored later)
# ------------------------------------------------------------------------------------------
def fields():
    F = {}
    # nearest point on the shading contour
    tree = cKDTree(G.SHADE_PATH)
    pts = np.stack([xx.ravel(), yy.ravel()], 1)
    dist, idx = tree.query(pts)
    F['dist'] = dist.reshape(xx.shape)
    # psi: angle of the nearest contour point around the mound centre, 0 = lateral (180 deg),
    # 0.6 = bottom (90 deg), ~1.0 = medial end (~30 deg). Stable when the path is edited.
    P0 = G.SHADE_PATH[idx]
    th = np.degrees(np.arctan2(P0[:, 1] - G.MOUND_C[1], P0[:, 0] - G.MOUND_C[0]))
    F['phi'] = ((180.0 - th) / 150.0).reshape(xx.shape)
    # signed side: inside the breast = left of the path direction (path runs down then medially)
    P = G.SHADE_PATH
    d = np.gradient(P, axis=0)
    rel = pts - P[idx]
    cross = d[idx, 0] * rel[:, 1] - d[idx, 1] * rel[:, 0]
    inside = (cross < 0).reshape(xx.shape)
    # restrict to the breast's own neighbourhood
    near = (xx >= 640) & (xx <= 800) & (yy >= 560)
    beyond_end = (xx > G.INK_PATH[-1, 0] + 0.5) & (yy < 640)
    F['inside'] = inside & near & ~beyond_end
    F['outside'] = (~inside) & near
    return F


def phi_interp(phi, keys):
    k = np.array(keys, float)
    return np.interp(phi, k[:, 0], k[:, 1])


# ------------------------------------------------------------------------------------------
# BARE
# ------------------------------------------------------------------------------------------
def old_ink_mask():
    """v14 fold ink below CUT_Y, as a stroke polygon around the measured centreline (+1.4 px each
    side, so the anti-aliased fringe goes too)."""
    lat = np.array(G.G14['lateral_ink_bare'], float)        # y, x, w
    bot = np.array(G.G14['bottom_ink_bare'], float)         # x, y, w
    pts, ws = [], []
    for y, x, w in lat:
        if G.CUT_Y - 2 <= y <= 628:
            pts.append((x, y)); ws.append(w)
    for x, y, w in bot:
        if x >= 668 and y > 629:
            pts.append((x, y)); ws.append(max(w, 0.8))
    P = np.array(pts); Wd = ndi.gaussian_filter1d(np.array(ws), 1.5) + 2.8
    poly = stroke_polygon(ndi.gaussian_filter1d(P, 1.0, axis=0), Wd)
    m = np.zeros((H, W), np.uint8)
    cv2.fillPoly(m, [np.round(poly * 16).astype(np.int32)], 1, lineType=cv2.LINE_8, shift=4)
    m = m.astype(bool)
    # medial tail (x 760-783): thin, also catch any leftover dark pixels there
    L = lum(V14B)
    tail = np.zeros_like(m); tail[612:640, 755:786] = L[612:640, 755:786] < 185
    m |= ndi.binary_dilation(tail, iterations=1)
    m &= (np.arange(H)[:, None] >= G.CUT_Y)
    return m


def grain_field():
    """v14's own skin grain (high-pass of flat tan abdomen, read-only, outside the mask), tiled."""
    donor = V14B[700:780, 690:770]
    hp = donor - ndi.gaussian_filter(donor, (1.0, 1.0, 0))
    hp = np.clip(hp, -4, 4)
    reps = (int(np.ceil((Y1 - Y0) / hp.shape[0])) + 1, int(np.ceil((X1 - X0) / hp.shape[1])) + 1, 1)
    return np.tile(hp, reps)[:Y1 - Y0, :X1 - X0]


def build_bare(F):
    v14box = V14B[Y0:Y1, X0:X1]
    # 1. remove old fold ink below CUT_Y (left half) --------------------------------------
    inkm = old_ink_mask()
    inkm[:, 801:] = False
    src = np.clip(V14B, 0, 255).astype(np.uint8)
    noink = cv2.inpaint(src, (inkm * 255).astype(np.uint8), 5, cv2.INPAINT_TELEA).astype(np.float64)

    # 2. pale warp (inverse map y_old = g(x, y_new)); low-pass bilinear + v14 grain nearest --
    xl = xx.copy()
    t16 = G.t16(xl)
    t14 = np.where(xl < 660, t16, G.t14(np.maximum(xl, 660)))
    yo = yy.copy()
    # dome top up: A(x) * d(y), d peaks 10 px at y 535, 0 at 505 and at 572 (areola from 570)
    A = G.smoothstep(662, 692, xl) * (1 - G.smoothstep(752, 786, xl))
    d = np.where(yy <= 535, 10 * G.smoothstep(505, 535, yy), 10 * (1 - G.smoothstep(535, 572, yy)))
    yo = yo + A * d
    # lower pale stretch [596, t16] <- [596, t14]; below the new tan line edge-extend the pale
    scale = (t14 - 596) / np.maximum(t16 - 596, 1e-3)
    ylow = np.minimum(596 + (yy - 596) * scale, t14 - 1.6)
    yo = np.where(yy > 596, ylow, yo)
    act = (xl >= 640) & (xl <= 800)
    yo = np.where(act, yo, yy)
    ident = np.abs(yo - yy) < 1e-6
    sub = noink[Y0 - 30:Y1 + 10, X0:X1]
    lp = ndi.gaussian_filter(sub, (1.0, 1.0, 0))
    hp = sub - lp
    cy = yo - (Y0 - 30)
    cx = xx - X0
    pale_lp = np.stack([ndi.map_coordinates(lp[..., c], [cy, cx], order=1, mode='nearest') for c in range(3)], -1)
    pale_hp = np.stack([ndi.map_coordinates(hp[..., c], [np.round(cy), cx], order=0, mode='nearest') for c in range(3)], -1)
    pale = pale_lp + pale_hp
    noinkbox = noink[Y0:Y1, X0:X1]
    pale = np.where(ident[..., None], noinkbox, pale)            # exact v14 where the warp is identity

    # 3. form shadow S (lower pole crescent; never right beside the lateral rim) ------------
    phi, dist = F['phi'], F['dist']
    D = phi_interp(phi, [(0.0, 12.0), (0.36, 12.0), (0.42, 16.0), (0.50, 23.0), (0.56, 27.0), (0.68, 27.0),
                          (0.78, 21.0), (0.90, 14.0), (1.05, 12.0)])
    strength = phi_interp(phi, [(0.0, 0.0), (0.22, 0.0), (0.36, 1.0), (0.88, 1.0), (1.03, 0.0), (1.2, 0.0)])
    soft = 4.5
    S = (1 - G.smoothstep(D - soft, D + soft, dist)) * strength
    refl = 1 - G.smoothstep(1.8, 4.6, dist)                  # reflected light right above the ink
    S = S * (1 - 0.34 * refl)
    S = np.where(F['inside'], S, 0.0)
    S = ndi.gaussian_filter(S, 0.6)

    cov_tan = cov_below(lambda x: G.t16(x), 640, 960)
    grain = grain_field()

    ratio_p = PALE_SHADE / PALE_LIT_REF
    pale_s = pale * ratio_p[None, None, :] ** S[..., None]
    ratio_t = TAN_CORE / TAN_LIT
    tan_s = np.broadcast_to(TAN_LIT, pale.shape) * ratio_t[None, None, :] ** S[..., None]
    lighten = (1 - G.smoothstep(0, 6.5, yy - t16)) * 0.22 * G.smoothstep(0.2, 0.5, S)
    tan_s = tan_s + (TAN_LIT - tan_s) * lighten[..., None]
    tan_s = tan_s + grain * 0.9

    skin_in = pale_s * (1 - cov_tan[..., None]) + tan_s * cov_tan[..., None]
    skin_out = pale * (1 - cov_tan[..., None]) + noinkbox * cov_tan[..., None]
    lat = (xx < G.X_KEEP)
    skin_out = np.where(lat[..., None], noinkbox, skin_out)

    # 4. cast shadow below the fold: flat cel band (>= 7 px past the ink edge), crisp-soft edge
    E = phi_interp(phi, [(0.0, 8.0), (0.36, 8.0), (0.50, 10.5), (0.70, 10.5), (0.82, 9.0), (1.05, 8.0)])
    cstr = phi_interp(phi, [(0.0, 0.0), (0.30, 0.0), (0.42, 1.0), (0.86, 1.0), (1.01, 0.0), (1.2, 0.0)])
    C = (1 - G.smoothstep(E - 1.2, E + 1.2, dist)) * cstr
    C = np.where(F['outside'] & (yy > 600), C, 0.0)
    q = (skin_out[..., 0] - skin_out[..., 2]) / np.maximum(skin_out[..., 0], 1)
    tanw = G.smoothstep(0.33, 0.39, q)
    ratio_cast = TAN_CAST / RIB_TAN
    ratio_cast_p = hexc('#CFA080') / PALE_LIT_REF
    rc = ratio_cast_p[None, None, :] * (1 - tanw[..., None]) + ratio_cast[None, None, :] * tanw[..., None]
    skin_out_c = skin_out * rc ** C[..., None]

    skin = np.where(F['inside'][..., None], skin_in, skin_out_c)
    neigh = F['inside'] | F['outside']
    skin = np.where(neigh[..., None], skin, pale)

    # 5. ink -------------------------------------------------------------------------------
    cov_ink = cov_stroke(G.INK_PATH, G.INK_W)
    out = skin * (1 - cov_ink[..., None]) + INK[None, None, :] * cov_ink[..., None]
    # rows of the kept v14 lateral line above CUT_Y: never lighter than v14 (seamless join)
    keepz = (yy < G.CUT_Y) & (xx < 680)
    darker = (lum(out) < lum(v14box))
    out = np.where((keepz & ~darker)[..., None], v14box, out)
    out = np.where((keepz & darker & (cov_ink < 0.02))[..., None], v14box, out)

    out = left_then_mirror(out, v14box)
    dbg = dict(S=S, C=C, cov_tan=cov_tan, cov_ink=cov_ink, inside=F['inside'], pale=pale, noink=noinkbox)
    return out, dbg


# ------------------------------------------------------------------------------------------
# CLOTHED
# ------------------------------------------------------------------------------------------
def lanczos_shift_col(col, y_out, shift, a=3):
    """sample col (indexed by absolute row) at y_out - shift with a Lanczos-a kernel."""
    s = y_out - shift
    i0 = np.floor(s).astype(int)
    f = s - i0
    acc = np.zeros(y_out.shape + (3,))
    wsum = np.zeros(y_out.shape)
    for k in range(-a + 1, a + 1):
        t = f - k
        w = np.sinc(t) * np.sinc(t / a)
        w = np.where(np.abs(t) < a, w, 0.0)
        acc += w[:, None] * col[np.clip(i0 + k, 0, len(col) - 1)]
        wsum += w
    v = acc / wsum[:, None]
    # anti-ringing: stay within the two nearest source samples (keeps the edge, drops overshoot)
    a0 = col[np.clip(i0, 0, len(col) - 1)]
    a1 = col[np.clip(i0 + 1, 0, len(col) - 1)]
    return np.clip(v, np.minimum(a0, a1), np.maximum(a0, a1))


_donor = V14C[552:584, 690:782]
SHIRT_HP = np.clip(_donor - ndi.gaussian_filter(_donor, (1.5, 1.5, 0)), -5, 5)   # v14 shirt grain


def build_clothed(bare_out, bare_changed):
    box = V14C[Y0:Y1, X0:X1].copy()
    out = box.copy()
    v14b_box = V14B[Y0:Y1, X0:X1]
    L_INK = 12.0
    for i, x in enumerate(range(X0, X1)):
        if x < 641 or x > 959:
            continue
        xl = float(G.mirror_x(x))
        e14t, e14b, t14 = float(G.e14t(xl)), float(G.e14b(xl)), float(G.t14(max(xl, 660)))
        e16t, e16b = float(G.e16t(xl)), float(G.e16b(xl))
        dyv = e16t - e14t
        col = V14C[:, x]
        if dyv <= 1e-6:
            # hem unchanged: skin below the band = the bare result (clothed and bare agree on skin).
            # Row e14b+1 (bottom-ink anti-aliasing) takes the bare only where the bare changed.
            # Within 2.5-5.5 px of the mask edge it blends from v14 (the torso contour's own anti-aliasing).
            y_aa = int(np.ceil(e14b + 1.0))
            for y in range(y_aa, Y1):
                if bare_changed[y - Y0, i]:
                    out[y - Y0, i] = bare_out[y - Y0, i]
                elif y >= e14b + 2.0 and MASK[y, x]:
                    w = float(G.smoothstep(2.5, 5.5, MASK_DIST[y, x]))
                    out[y - Y0, i] = (1 - w) * box[y - Y0, i] + w * bare_out[y - Y0, i]
            continue
        # shirt fill for the rows the band vacates: local clean-shirt median + v14 shirt grain
        r1 = int(np.floor(e14t - 3.0))
        r0 = max(r1 - 5, 588 if 836 <= x <= 922 else 0)      # never sample logo rows (bbox y <= 587)
        base = np.median(V14C[r0:r1 + 1, x], 0)
        g_lo = int(np.floor(e14t - 3.0))
        g_hi = int(np.ceil(e14t - 2.5 + dyv)) - 1
        for y in range(g_lo, g_hi + 1):
            out[y - Y0, i] = base + SHIRT_HP[(y - 500) % SHIRT_HP.shape[0], (x - X0) % SHIRT_HP.shape[1]]
        # the band segment (1.5 rows of shirt above the rim .. 3 rows of strip) shifted by dy, Lanczos-3
        ya = e14t - 2.5
        yb = e14b + 3.0
        y_lo = g_hi + 1
        y_hi = int(np.floor(yb + dyv))
        yo = np.arange(y_lo, y_hi + 1).astype(float)
        sh = lanczos_shift_col(col, yo, dyv)
        # strip colour that v14's bottom-ink anti-aliasing was mixed with
        strip_old = np.median(V14C[int(np.ceil(e14b + 1.5)):int(np.ceil(e14b + 4.5)), x], 0)
        for j, y in enumerate(range(y_lo, y_hi + 1)):
            v = sh[j]
            if y >= e16b - 2.0:
                # un-mix the old strip and re-mix the new skin under the bottom ink edge
                Ls, Lv = lum(strip_old), lum(v)
                a = np.clip((Ls - Lv) / max(Ls - L_INK, 1.0), 0, 1)
                v = v + (1 - a) * (bare_out[y - Y0, i] - strip_old)
                if a < 0.04:
                    v = bare_out[y - Y0, i]
            out[y - Y0, i] = v
        # below the shifted segment: the bare result (strip, tan line, underside, ink)
        for y in range(y_hi + 1, Y1):
            out[y - Y0, i] = bare_out[y - Y0, i]
    out = shirt_valley(out)
    return np.clip(out, 0, 255), {}


VALLEY = dict(half_w=36.0, height=11.0, strength=0.0, gap=1.8)   # tried; reads as a grey bump, off


def shirt_valley(out):
    """subtle cel shadow on the shirt between the breasts, sitting on the hem (fabric bridging the
    two apexes; cf. the user's own front af7a4a11). Tone = v14's shirt fold tone at partial strength."""
    if VALLEY['strength'] <= 0:
        return out
    hw, h = VALLEY['half_w'], VALLEY['height']
    u = (XS - 800.0) / hw
    top_hem = G.e16t(XS) - VALLEY['gap']
    upper = top_hem - h * np.clip(1 - u ** 2, 0, 1) ** 1.3
    m = (np.abs(u) < 1) & (YS >= upper) & (YS < top_hem)
    cov = aa_down(m.astype(float))
    fold = hexc('#A6A3B3') / hexc('#EEEAEB')
    k = cov[..., None] * VALLEY['strength']
    return out * (1 - k) + out * fold[None, None, :] * k


def paste(full, box, maskfull):
    res = full.copy()
    sub = res[Y0:Y1, X0:X1]
    m = maskfull[Y0:Y1, X0:X1]
    sub[m] = np.clip(np.round(box[m]), 0, 255)
    res[Y0:Y1, X0:X1] = sub
    return res


def areola_keep_weight():
    """1 on the v14 areola discs + 2 px, falling to 0 at 5 px (the dome warp tail reached row 570)."""
    Lb = lum(V14B)
    ar = (V14B[..., 0] - V14B[..., 1] > 40) & (Lb < 200) & (Lb > 90)
    disc = np.zeros(ar.shape, bool)
    for x0, x1 in ((690, 728), (872, 910)):
        box = np.zeros_like(ar)
        box[560:600, x0:x1] = True
        lab, n = ndi.label(ar & box)
        big = max(range(1, n + 1), key=lambda i: (lab == i).sum())
        disc |= ndi.binary_fill_holes(lab == big)
    d = ndi.distance_transform_edt(~disc)
    return 1.0 - G.smoothstep(2.0, 5.0, d)


def keep_areolae(bare):
    w = areola_keep_weight()[..., None]
    out = w * V14B + (1 - w) * bare
    return np.where(w >= 0.999, V14B, np.round(out))


def main():
    F = fields()
    bare_box, dbg = build_bare(F)
    bare = paste(V14B, bare_box, MASK)
    bare = keep_areolae(bare)
    bare_changed = np.abs(bare[Y0:Y1, X0:X1] - V14B[Y0:Y1, X0:X1]).max(-1) > 0
    cl_box, cdbg = build_clothed(bare[Y0:Y1, X0:X1], bare_changed)
    clothed = paste(V14C, cl_box, MASK)
    bare_u8 = np.clip(bare, 0, 255).astype(np.uint8)
    cl_u8 = np.clip(clothed, 0, 255).astype(np.uint8)
    Image.fromarray(bare_u8).save(os.path.join(HERE, 'bare_v16chest.png'))
    Image.fromarray(cl_u8).save(os.path.join(HERE, 'clothed_v16chest.png'))
    mb = (bare_u8 != V14B.astype(np.uint8)).any(-1)
    mc = (cl_u8 != V14C.astype(np.uint8)).any(-1)
    Image.fromarray((mb * 255).astype(np.uint8)).save(os.path.join(HERE, 'mask_bare.png'))
    Image.fromarray((mc * 255).astype(np.uint8)).save(os.path.join(HERE, 'mask_clothed.png'))
    Image.fromarray(((mb | mc) * 255).astype(np.uint8)).save(os.path.join(HERE, 'mask.png'))
    print('changed bare %d clothed %d union %d; outside allowed: %d %d' % (
        mb.sum(), mc.sum(), (mb | mc).sum(), (mb & ~MASK).sum(), (mc & ~MASK).sum()))
    if DEBUG:
        os.makedirs(os.path.join(HERE, 'work'), exist_ok=True)
        for k in ('S', 'C', 'cov_tan', 'cov_ink'):
            Image.fromarray((np.clip(dbg[k], 0, 1) * 255).astype(np.uint8)).resize(
                ((X1 - X0) * 2, (Y1 - Y0) * 2), Image.NEAREST).save(os.path.join(HERE, 'work', 'dbg_%s.png' % k))


if __name__ == '__main__':
    main()
