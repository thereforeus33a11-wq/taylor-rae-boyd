"""v15 skin tokens and the per-pixel retone (RULES_V15.md section 2).

usage:  python3 tokens15.py            prints the token table and the per-view multipliers
import: from tokens15 import retone     retone(img, view, token, mask) -> new RGB float array

Sources: RULES_J J0 colour tokens (TAN, PALE_R, PALM/SOLE), J1.2 shade/lit ratios, J3-A (MED, Q1),
tan-physiology 4.3 (e = 0.4 for a white tee passing about 1/5 of the UV), DECISIONS L3, L4, L5 Q1 and Q6.
"""
import numpy as np

TAN_LIT, TAN_SH = np.array([227., 160., 136.]), np.array([179., 113., 90.])        # J0 TAN
PALE_R_LIT, PALE_R_SH = np.array([248., 197., 181.]), np.array([212., 156., 138.])  # J0 PALE_R (L4, Q6)
E_MED = 0.4                                                                          # J0 MED e; tan-phys 4.3
MED_LIT = PALE_R_LIT * (TAN_LIT / PALE_R_LIT) ** E_MED
MED_SH = PALE_R_SH * (TAN_SH / PALE_R_SH) ** E_MED
PALM = np.array([1.05, 1.24, 1.28])                                                  # J0 PALM / SOLE (comic), superseded by PALM_R
PALE_SHADE_RATIO = np.array([0.855, 0.808, 0.762])                                   # J1.2 pale shade / lit
TAN_SHADE_RATIO = np.array([0.789, 0.706, 0.662])                                    # J1.2 tan shade / lit

# current (v14) anchors, measured on the frozen inputs with tokens.py (p90 of the lit pale / lit tan clusters)
CUR = dict(
    front=dict(pale=(239, 197, 168), tan=(229, 162, 137)),
    back=dict(pale=(246, 209, 182), tan=(228, 163, 138)),
    herleft=dict(pale=(247, 210, 180), tan=(225, 158, 133)),
    herright=dict(pale=(247, 210, 180), tan=(225, 158, 133)),
)
TOKENS = dict(PALE_R=(PALE_R_LIT, PALE_R_SH), MED=(MED_LIT, MED_SH), TAN=(TAN_LIT, TAN_SH))


def lab(rgb):
    c = np.asarray(rgb, float) / 255.0
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = M @ c / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.round([116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])], 1)


def hexc(rgb):
    return '#' + ''.join(f'{int(round(v)):02X}' for v in rgb)


def multipliers(view, token):
    """k_lit, k_shade: what a CURRENT PALE pixel of this view is multiplied by to become `token`."""
    p_lit = np.array(CUR[view]['pale'], float)
    p_sh = p_lit * PALE_SHADE_RATIO
    t_lit, t_sh = TOKENS[token]
    return t_lit / p_lit, t_sh / p_sh, p_lit, p_sh


def retone(img, view, token, mask):
    """Per-pixel retone of CURRENT PALE skin to `token`, keeping every shading step (J0 'pale per pixel',
    J1.1, J1.2). s = where the pixel's luminance sits between the view's current pale lit and pale shade;
    k = k_lit + s (k_shade - k_lit), s clamped to [-0.3, 1.5]. `mask` is a float 0..1 alpha (the base-tone
    map for this token, with its edge profile already in it)."""
    k_lit, k_sh, p_lit, p_sh = multipliers(view, token)
    w = np.array([0.299, 0.587, 0.114])
    Y = img[..., :3] @ w
    s = np.clip((p_lit @ w - Y) / (p_lit @ w - p_sh @ w), -0.3, 1.5)[..., None]
    k = k_lit + s * (k_sh - k_lit)
    out = img[..., :3] * k
    a = np.clip(mask, 0, 1)[..., None]
    return np.clip(img[..., :3] * (1 - a) + out * a, 0, 255)


# ------------------------------------------------------------------------------------------------
# The v15 retone (RULES_V15 2.3): fit each skin pixel as P(t)^(1-e) * T(t)^e (+ residual) with the
# view's CURRENT anchors (the fit of fix15/freckles/freckles15.tan_level), then rebuild it with the new
# base-tone value e_new (TAN 1, MED 0.4, PALE_R 0) and the new pale P_new(t) = P(t) * k_R, where
# k_R = PALE_R lit / the view's current pale lit. t (the shading) and the residual (texture, form
# detail) are kept, so every shading step survives (J1.1, J1.2, DECISIONS C).
# ------------------------------------------------------------------------------------------------
TOOL_ANCHORS = dict(tan_lit=(226, 160, 135), tan_sh=(180, 111, 87), pale_lit=(241, 209, 178),
                    pale_sh=(185, 150, 119))    # freckles15.TAN_ANCHORS (measured shade depth of the art)


def view_anchors(view):
    """Current anchors of a view: its measured lit pale / lit tan, with the art's measured shade depth."""
    A = {k: np.array(v, float) for k, v in TOOL_ANCHORS.items()}
    p, t = np.array(CUR[view]['pale'], float), np.array(CUR[view]['tan'], float)
    return dict(pale_lit=p, pale_sh=A['pale_sh'] * p / A['pale_lit'],
                tan_lit=t, tan_sh=A['tan_sh'] * t / A['tan_lit'])


def fit(img, mask, view):
    """(e, t, residual[3]) per pixel in `mask` (bool), with the view's current anchors."""
    A = view_anchors(view)
    y = np.log(np.maximum(img[mask][:, :3].astype(float), 1))
    p0, ps, q0, qs = (np.log(A[k]) for k in ('pale_lit', 'pale_sh', 'tan_lit', 'tan_sh'))
    best = np.full(len(y), np.inf)
    be, bt = np.zeros(len(y)), np.zeros(len(y))
    for t in np.arange(-1.2, 2.21, 0.02):
        Av = p0 + t * (ps - p0)
        Bv = (q0 - p0) + t * ((qs - q0) - (ps - p0))
        e = ((y - Av) @ Bv) / (Bv @ Bv)
        r = y - Av[None] - e[:, None] * Bv[None]
        err = (r * r).sum(1)
        b = err < best
        best[b], be[b], bt[b] = err[b], e[b], t
    # refine t per pixel (step 0.001), so the rebuilt colour has no contour steps from the t grid
    t0 = bt.copy()
    for dt in np.arange(-0.02, 0.0201, 0.001):
        tt = t0 + dt
        Av = p0[None] + tt[:, None] * (ps - p0)[None]
        Bv = (q0 - p0)[None] + tt[:, None] * ((qs - q0) - (ps - p0))[None]
        e = ((y - Av) * Bv).sum(1) / (Bv * Bv).sum(1)
        r = y - Av - e[:, None] * Bv
        err = (r * r).sum(1)
        b = err < best
        best[b], be[b], bt[b] = err[b], e[b], tt[b]
    Av = p0[None] + bt[:, None] * (ps - p0)[None]
    Bv = (q0 - p0)[None] + bt[:, None] * ((qs - q0) - (ps - p0))[None]
    res = y - Av - be[:, None] * Bv
    return be, bt, res


def retone15(img, mask, view, e_target, palm=None, return_fit=False):
    """Rebuild the skin pixels in `mask` (bool) on the new base-tone map `e_target` (array over the image):
    1 = TAN, 0.4 = MED, 0 = PALE_R, values between = the edge profiles (crisp / s_ramp).
    Per pixel: (e, t, residual) are fitted with the view's current anchors. The OLD class is
    c = 1 where the 2-px blurred e >= 0.5, else 0. Away from old lines the pixel keeps its own small e
    variation: e_new = e_target + (e - c). Within 3 px of an old line (0.1 < blurred e < 0.9):
    e_new = e_target, so no ghost of a moved line remains. The pale anchor becomes P(t) * k_R
    (k_R = PALE_R lit / current pale lit). Pixels that stay TAN and are not near an old line are not
    touched at all. `palm` (0..1) blends in PALM/SOLE = local TAN x PALM_R."""
    import cv2
    A = view_anchors(view)
    kR = PALE_R_LIT / A['pale_lit']
    e, t, res = fit(img, mask, view)
    E = np.zeros(mask.shape, np.float32)
    E[mask] = e
    W = cv2.GaussianBlur(mask.astype(np.float32), (0, 0), 2.0)
    Eb = cv2.GaussianBlur(E, (0, 0), 2.0) / np.maximum(W, 1e-3)
    interior = mask & (W > 0.98)                      # the fit is unreliable on anti-aliased ink edges
    near_old = cv2.dilate(((Eb > 0.1) & (Eb < 0.9) & interior).astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
    near_old &= interior
    c = (Eb >= 0.5).astype(np.float32)
    et = np.broadcast_to(np.asarray(e_target, np.float32), mask.shape)
    en_full = np.where(near_old, et, et + (E - c))
    keep = mask & ~near_old & (et >= 0.999) & (c >= 1)
    if palm is not None:
        keep &= ~(palm > 0)
    p0, ps, q0, qs = (np.log(A[k]) for k in ('pale_lit', 'pale_sh', 'tan_lit', 'tan_sh'))
    P = p0[None] + t[:, None] * (ps - p0)[None] + np.log(kR)[None]
    T = q0[None] + t[:, None] * (qs - q0)[None]
    en = en_full[mask][:, None]
    y = P + en * (T - P) + res
    if palm is not None:
        pa = np.clip(palm[mask], 0, 1)[:, None]
        y = y * (1 - pa) + (T + np.log(PALM_R)[None] + res) * pa
    out = img[..., :3].astype(float).copy()
    out[mask] = np.clip(np.exp(y), 0, 255)
    out[keep] = img[keep][:, :3]
    if return_fit:
        return out, E, Eb
    return out


PALM_R = np.array([1.05, 1.20, 1.28])    # J0 PALM/SOLE ratio with G x 0.97, as PALE -> PALE_R (DECISIONS L4)


def s_ramp(d, w, R):
    """Tan fraction of a SOFT edge: 0.10 at d = w - R/2, 0.5 at d = w, 0.90 at d = w + R/2 (J1.3 R; J4.3)."""
    return 1.0 / (1.0 + np.exp(-(np.asarray(d, float) - w) / (R / 4.4)))


def crisp(d, w):
    """Tan fraction of a CRISP 2 px edge (10-90 % over 2 px), 50 % at d = w (J1.3 mode C)."""
    return 1.0 / (1.0 + np.exp(-(np.asarray(d, float) - w) / (2.0 / 4.4)))


if __name__ == '__main__':
    print('token      lit (hex, RGB, Lab)                         shade (hex, RGB, Lab)')
    for name, (l, s) in TOKENS.items():
        print(f'{name:8s}  {hexc(l)} {tuple(int(round(v)) for v in l)} Lab {lab(l)}   '
              f'{hexc(s)} {tuple(int(round(v)) for v in s)} Lab {lab(s)}')
    print(f'PALM/SOLE {hexc(TAN_LIT * PALM_R)} on TAN lit, {hexc(TAN_SH * PALM_R)} on TAN shade (local tan x {tuple(float(v) for v in PALM_R)})')
    for view in CUR:
        print(f'== {view}: current pale lit {CUR[view]["pale"]} {hexc(CUR[view]["pale"])}, tan lit {CUR[view]["tan"]}')
        for t in ('PALE_R', 'MED'):
            kl, ks, _, _ = multipliers(view, t)
            print(f'   {t:7s} k_lit {np.round(kl, 3)}  k_shade {np.round(ks, 3)}')
        tl = np.array(CUR[view]['tan'], float) / np.array(CUR[view]['pale'], float)
        print(f'   current tan / current pale (lit) {np.round(tl, 3)}')
