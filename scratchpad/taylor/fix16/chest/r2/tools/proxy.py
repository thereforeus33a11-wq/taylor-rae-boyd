#!/usr/bin/env python3
"""proxy.py (fix16 chest final; based on artist B's proxy.py) - side-derived 3D breast proxy.

Final changes against B: the upper arc of the footprint is lowered (R_UP_FINAL, top ~531
instead of 513); the footprint radius is smoothed more over angle on the upper and medial
sides (no radial facet seams); the lateral profile is steep (inked) only below the apex
level and soft above it; the bump is ramped in over the outer RAMP_PX px on the upper and
medial edges; the interior smoothing weight is a smoothstep (C1), not a linear clip.


Builds a height field on the front image grid (left half, image-left breast = her right;
the right half is the mirror about x = 800):
  S(x, y) = W(x, y) + B(x, y)
  W = chest wall: elliptic cylinder across x, plus the side view's ribcage line down y.
  B = breast bump: radial profile from the apex (the nipple, 709,579), the profile taken
      from the her-left side contour minus a smooth ribcage line fitted above and below
      the bust. Footprint = superellipse (lateral 654, medial 786, fold 651).
Then normals, Lambert shading for a high upper-front light, the change in shading the
bump makes (dL = L(S) - L(W)), the fold line and the cast-shadow depth below it.

Writes B/work/proxy.npz and debug images B/work/proxy_*.png.
Usage: python proxy.py
"""
import json
import os

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
BDIR = os.path.abspath(os.path.join(HERE, '..'))
CHEST = os.path.abspath(os.path.join(BDIR, '..'))
ROOT = os.path.abspath(os.path.join(CHEST, '..', '..'))
WORK = os.path.join(BDIR, 'work')
os.makedirs(WORK, exist_ok=True)

SS = 4                       # supersampling of the proxy grid
X0, X1, Y0, Y1 = 600, 801, 490, 700
AX, AY = 709.0, 579.0        # apex = nipple (target.json, kept)
R_LAT, R_MED, R_DN = 55.0, 77.0, 72.0   # lateral edge 654, medial 786, fold 651
N_UP, N_DN = 1.9, 2.3        # superellipse exponents (target.json)
WALL_AX, WALL_BZ = 168.0, 100.0         # ribcage half-width (torso contour 632/968), depth
LIGHT_EL = 62.0              # light elevation above the view axis, from the top-front
SHADOW_EL = 78.0             # steeper light used only for the cast shadow under the fold
R_UP_FINAL = float(os.environ.get('R_UP', '62.0'))   # footprint top = 579 - R_UP
RAMP_PX = 15.0               # ramp-in width on the upper and medial edges (px)


def _sst(a, b, v):
    t = np.clip((np.asarray(v, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def w_soft(ta):
    """1 on the upper half and the medial side (no ink there), 0 along the inked lower and
    lateral outline; smooth over angle (ta = atan2(dy, dx), y down; lateral = +-pi)."""
    d = np.rad2deg(ta)
    return _sst(-180.0, -160.0, d) * (1 - _sst(12.0, 30.0, d))


def w_steep_lat(ta):
    """1 below the apex level (lateral ink), fading to 0 by 25 deg above it."""
    d = np.rad2deg(ta)
    return np.where(d >= 0, 1.0, 1 - _sst(-180.0, -155.0, d))


def side_profile():
    """Her-left side bare contour vs a cubic ribcage line fitted above (488-508) and below
    (652-715) the bust. Returns y_side, contour x, rib x (side px)."""
    s = np.asarray(Image.open(os.path.join(ROOT, 'fix14', 'herleft', 'bare_v14.png')).convert('RGB')).astype(float)
    bg = np.array([201, 201, 201])
    Y = s @ [0.299, 0.587, 0.114]
    ys = np.arange(480, 720)
    cx = []
    for y in ys:
        row = s[y, 560:900]
        d = np.abs(row - bg).max(-1)
        i = np.nonzero(d > 25)[0][0]
        r = Y[y, 560 + i - 2:560 + i + 3]
        xs = np.arange(560 + i - 2, 560 + i + 3)
        k = np.nonzero(r < 110)[0]
        if len(k) and k[0] > 0:
            j = k[0]
            cx.append(xs[j - 1] + (r[j - 1] - 110) / (r[j - 1] - r[j]))
        else:
            cx.append(560 + i)
    cx = np.array(cx)
    sel = ((ys >= 488) & (ys <= 508)) | ((ys >= 652) & (ys <= 715))
    p = np.polyfit(ys[sel], cx[sel], 3)
    return ys.astype(float), cx, np.polyval(p, ys)


def footprint_radius(R_UP):
    """Radius of the footprint outline from the apex per angle (table) and the polygon."""
    import sys as _s
    _s.path.insert(0, HERE)
    from curves import Curves, TARGET
    C = Curves()
    ink = C.ink_path()[:, :2]
    tgt = np.array(TARGET['left']['outline_closed'], float)
    # lateral start: from the apex level down the ink
    lat = np.vstack([[ink[0, 0], AY], ink])
    # medial side from the ink end up to the apex level (target outline points)
    med = tgt[(tgt[:, 0] > ink[-1, 0] - 0.5) & (tgt[:, 1] < ink[-1, 1]) & (tgt[:, 1] >= AY)]
    med = med[np.argsort(-med[:, 1])]
    # upper half: superellipse arc from the lateral ink (vertical tangent at the apex
    # level, as the kept v14 lateral line) over the soft top (y = AY - R_UP) to the target
    # outline's medial point at the apex level
    x_lat = ink[0, 0]
    x_med = float(np.interp(AY, tgt[(tgt[:, 0] > 760)][:, 1][::-1], tgt[(tgt[:, 0] > 760)][:, 0][::-1])) \
        if False else float(tgt[np.argmin(np.abs(tgt[:, 1] - AY) + 100 * (tgt[:, 0] < 760)), 0])
    th = np.linspace(np.pi, 2 * np.pi, 361)[1:-1]      # lateral (pi) -> top (1.5 pi) -> medial
    n_up = 2.2
    cth, sth = np.cos(th), np.sin(th)
    ax_ = np.where(cth < 0, AX - x_lat, x_med - AX)
    ex_ = np.sign(cth) * np.abs(cth) ** (2.0 / n_up)
    ey_ = np.sign(sth) * np.abs(sth) ** (2.0 / n_up)
    upp = np.stack([AX + ax_ * ex_, AY + R_UP * ey_], 1)
    upp = upp[::-1]                                     # medial -> top -> lateral
    med = np.vstack([med, [[x_med, AY]]])
    poly = np.vstack([lat, med, upp])
    # ray casting from the apex against the closed polygon (nearest hit per angle)
    ta = np.linspace(-np.pi, np.pi, 1441)
    P0 = poly
    P1 = np.roll(poly, -1, 0)
    d = np.stack([np.cos(ta), np.sin(ta)], 1)                 # (A, 2)
    e = P1 - P0                                                # (S, 2)
    w0 = P0 - np.array([AX, AY])                               # (S, 2)
    den = d[:, None, 0] * e[None, :, 1] - d[:, None, 1] * e[None, :, 0]
    with np.errstate(divide='ignore', invalid='ignore'):
        t = (w0[None, :, 0] * e[None, :, 1] - w0[None, :, 1] * e[None, :, 0]) / den
        uu = (w0[None, :, 0] * d[:, None, 1] - w0[None, :, 1] * d[:, None, 0]) / den
    hit = (t > 0) & (uu >= 0) & (uu <= 1) & np.isfinite(t)
    tr = np.where(hit, t, np.inf).min(1)
    bad = ~np.isfinite(tr)
    tr[bad] = np.interp(ta[bad], ta[~bad], tr[~bad])
    from scipy.ndimage import uniform_filter1d
    tr_l = uniform_filter1d(uniform_filter1d(tr, 17, mode='wrap'), 17, mode='wrap')
    tr_h = uniform_filter1d(uniform_filter1d(uniform_filter1d(tr, 81, mode='wrap'), 81, mode='wrap'), 81, mode='wrap')
    ws = w_soft(ta)
    tr = (1 - ws) * tr_l + ws * tr_h
    return np.stack([ta, tr], 1), poly


def build():
    ys_s, cx, rib = side_profile()
    d = rib - cx
    # remove the nipple knob (side 565-586): smooth bridge through the dome
    knob = (ys_s >= 565) & (ys_s <= 586)
    fit = ((ys_s >= 552) & (ys_s < 565)) | ((ys_s > 586) & (ys_s <= 598))
    pk = np.polyfit(ys_s[fit], d[fit], 3)
    d_s = d.copy()
    d_s[knob] = np.polyval(pk, ys_s[knob])
    d_s = np.maximum(d_s, 0)
    # apex fixed at the measured side apex (663,572) (MEASURE.md); dome height there
    y_ap_s = 572.0
    i_ap = int(np.nonzero(ys_s == y_ap_s)[0][0])
    d_s[(ys_s > 560) & (ys_s < 586)] = np.maximum(d_s[(ys_s > 560) & (ys_s < 586)], 0)
    H = float(d_s[(ys_s >= 560) & (ys_s <= 586)].max())
    # make the profile monotone away from the apex (dome without the knob)
    d_s[ys_s < 500] = 0.0
    up = ys_s <= y_ap_s
    d_s[up] = np.maximum.accumulate(d_s[up])
    dn = np.nonzero(ys_s >= y_ap_s)[0]
    d_s[dn] = np.maximum.accumulate(d_s[dn][::-1])[::-1]
    d_s[(ys_s >= 560) & (ys_s <= 586)] = np.minimum(d_s[(ys_s >= 560) & (ys_s <= 586)], H)
    # fold: last row where the bump is > 0.5 px below the apex
    below = np.nonzero((ys_s > y_ap_s) & (d_s > 0.5))[0]
    y_fold_s = ys_s[below[-1]] + 1
    above = np.nonzero((ys_s < y_ap_s) & (d_s < 0.5))[0]
    y_top_s = ys_s[above[-1]]
    # side -> front y: apex -> 579, fold -> 651 (front chest transform shifts by ~ +5..7)
    a = (651.0 - AY) / (y_fold_s - y_ap_s)
    b = AY - a * y_ap_s
    y_top_f = a * y_top_s + b
    R_UP_side = AY - y_top_f
    R_UP = R_UP_FINAL
    t_up = np.clip((y_ap_s - ys_s) / (y_ap_s - y_top_s), 0, 1)
    t_dn = np.clip((ys_s - y_ap_s) / (y_fold_s - y_ap_s), 0, 1)
    sel_u = (ys_s <= y_ap_s) & (ys_s >= y_top_s)
    sel_d = (ys_s >= y_ap_s) & (ys_s <= y_fold_s)
    tu, pu = t_up[sel_u][::-1], (d_s[sel_u] / H)[::-1]
    tdn, pdn = t_dn[sel_d], d_s[sel_d] / H
    o = np.argsort(tu)
    tu, pu = tu[o], pu[o]

    def fit_poly(t, pv, end_flat):
        """Smooth profile P(t) = 1 + c2 t^2 + ... + c6 t^6, P(0)=1, P'(0)=0 (round apex),
        P(1)=0, and P'(1)=0 when end_flat (soft top, no crease). Least squares with the
        end conditions as heavily weighted rows."""
        A = np.stack([t ** k for k in range(2, 7)], 1)
        rhs = pv - 1.0
        rows, vals = [A], [rhs]
        wgt = 50.0
        rows.append(wgt * np.array([[1.0] * 5]))
        vals.append(wgt * np.array([-1.0]))
        if end_flat:
            rows.append(wgt * np.array([[float(k) for k in range(2, 7)]]))
            vals.append(wgt * np.array([0.0]))
        c, *_ = np.linalg.lstsq(np.concatenate(rows), np.concatenate(vals), rcond=None)
        return c

    cu = fit_poly(tu, pu, True)
    cd = fit_poly(tdn, pdn, False)
    cm = fit_poly(tdn, pdn, True)          # medial: same fall, soft end (no ink there)

    def poly(c, t):
        t = np.clip(t, 0, 1)
        return np.clip(1.0 + sum(ci * t ** (k + 2) for k, ci in enumerate(c)), 0, 1)

    def P_up(t):
        return np.where(t < 1, poly(cu, t), 0.0)

    def P_dn(t):
        return np.where(t < 1, poly(cd, t), 0.0)

    def P_med(t):
        # medial: the inner slope rises out of the sternum valley like the upper slope
        # (long soft toe, no crease, no ink); average of the two side profiles
        return np.where(t < 1, 0.5 * poly(cm, t) + 0.5 * poly(cu, t), 0.0)

    def P_lat(t):
        # lateral: rounder cross-section, steeper into the lateral outline (inked there)
        t = np.clip(t, 0, 1)
        return np.where(t < 1, (1 - t ** 2) ** 0.6 * (0.55 + 0.45 * poly(cd, t)) / 1.0, 0.0)

    # grid
    gx = X0 + (np.arange((X1 - X0) * SS) + 0.5) / SS
    gy = Y0 + (np.arange((Y1 - Y0) * SS) + 0.5) / SS
    XX, YY = np.meshgrid(gx, gy)
    dx, dy = XX - AX, YY - AY
    # footprint: star-shaped outline seen from the apex. Lower half and lateral side =
    # the lower-contour ink path (curves.py, so the shading fold sits under the ink);
    # medial side and upper half = target outline, the upper half stretched so its top
    # reaches the side profile's start (soft top, no ink).
    R_ang, fp_poly = footprint_radius(R_UP)
    ang = np.arctan2(dy, dx)
    rad = np.hypot(dx, dy)
    Rt = np.interp(ang, R_ang[:, 0], R_ang[:, 1], period=2 * np.pi)
    r = rad / Rt
    cxu, cyu = np.abs(dx) / np.maximum(rad, 1e-9), np.abs(dy) / np.maximum(rad, 1e-9)
    wx, wy = cxu ** 2, cyu ** 2
    # lateral and medial: the lower-pole profile (full, round); up/down: side profiles
    sl = w_steep_lat(ang)
    Px = np.where(dx < 0, sl * P_lat(r) + (1 - sl) * P_up(r), P_med(r))
    Py = np.where(dy > 0, P_dn(r), P_up(r))
    B = H * (wx * Px + wy * Py)
    B[r >= 1] = 0
    # ramp the dome in over the outer RAMP_PX px on the soft (upper, medial) edges
    dist_px = np.clip((1 - r) * Rt, 0, None)
    ramp = 1 - w_soft(ang) * (1 - _sst(0.0, RAMP_PX, dist_px))
    B = B * ramp
    # smooth the interior (round apex dome, no slope seams between the directional
    # profiles); keep the outer rim unblurred so the fold stays under the ink
    from scipy.ndimage import gaussian_filter
    Bb = gaussian_filter(B, 3.5 * SS)
    wsm = _sst(0.97, 0.72, r)
    B = B + (Bb - B) * wsm
    B[r >= 1] = 0
    # wall: cylinder across x, side ribcage line down y (depth = -x_side)
    u = np.clip((XX - 800.0) / WALL_AX, -0.999, 0.999)
    ys_of_f = (YY - b) / a
    ribf = np.interp(ys_of_f, ys_s, rib)
    W = WALL_BZ * np.sqrt(1 - u ** 2) - ribf
    S = W + B
    h = 1.0 / SS

    def normals(Z):
        zy, zx = np.gradient(Z, h)
        nn = np.stack([-zx, -zy, np.ones_like(Z)], -1)
        return nn / np.linalg.norm(nn, axis=-1, keepdims=True)

    el = np.deg2rad(LIGHT_EL)
    L = np.array([0.0, -np.sin(el), np.cos(el)])
    nS, nW = normals(S), normals(W)
    LS = np.clip(nS @ L, 0, 1)
    LW = np.clip(nW @ L, 0, 1)
    # cast shadow under the fold with a steeper light: march up the image from each point
    # below the fold and test whether the bump's surface blocks the ray
    el2 = np.deg2rad(SHADOW_EL)
    dzdy = np.cos(el2) / np.sin(el2)          # z gained per px moved up the image
    shadow = np.zeros_like(S, bool)
    for k in range(1, int(40 * SS)):
        sh = np.zeros_like(S)
        sh[k:, :] = S[:-k, :] - (S[k:, :] + k * h * dzdy)
        shadow |= sh > 0.25
    shadow &= B <= 0.05
    np.savez_compressed(os.path.join(WORK, 'proxy.npz'), B=B.astype(np.float32), S=S.astype(np.float32),
                        W=W.astype(np.float32), LS=LS.astype(np.float32), LW=LW.astype(np.float32),
                        nS=nS.astype(np.float32), r=r.astype(np.float32), shadow=shadow,
                        grid=np.array([X0, X1, Y0, Y1, SS]))
    meta = dict(R_UP_side=float(R_UP_side), ramp_px=RAMP_PX, H=H, y_ap_side=float(y_ap_s), y_fold_side=float(y_fold_s), y_top_side=float(y_top_s),
                side_to_front=[float(a), float(b)], R_UP=float(R_UP), R_LAT=R_LAT, R_MED=R_MED, R_DN=R_DN,
                apex=[AX, AY], footprint='ink path (lower, lateral) + target outline (medial, upper, stretched to R_UP)', light_el=LIGHT_EL, shadow_el=SHADOW_EL, wall=[WALL_AX, WALL_BZ],
                profile_up=[[float(t), float(p)] for t, p in zip(tu[::3], pu[::3])],
                profile_dn=[[float(t), float(p)] for t, p in zip(tdn[::3], pdn[::3])],
                fit_up=[float(v) for v in cu], fit_dn=[float(v) for v in cd],
                fit_check_up=[[float(t), float(P_up(np.array(t)))] for t in np.linspace(0, 1, 11)],
                fit_check_dn=[[float(t), float(P_dn(np.array(t)))] for t in np.linspace(0, 1, 11)],
                fit_check_lat=[[float(t), float(P_lat(np.array(t)))] for t in np.linspace(0, 1, 11)])
    json.dump(meta, open(os.path.join(WORK, 'proxy_meta.json'), 'w'), indent=1)
    # debug renders (downsampled to 1x then 3x nearest)
    def down(a_):
        return a_.reshape(a_.shape[0] // SS, SS, a_.shape[1] // SS, SS, *a_.shape[2:]).mean((1, 3))
    def save(a_, name, lo=None, hi=None):
        a_ = down(a_)
        lo = a_.min() if lo is None else lo
        hi = a_.max() if hi is None else hi
        g = np.clip((a_ - lo) / (hi - lo + 1e-9), 0, 1)
        im = Image.fromarray((g * 255).astype(np.uint8))
        im = im.resize((im.width * 3, im.height * 3), Image.NEAREST)
        im.save(os.path.join(WORK, name))
    save(B, 'proxy_B.png')
    save(LS, 'proxy_LS.png', 0, 1)
    save(LS - LW, 'proxy_dL.png', -0.6, 0.3)
    save(shadow.astype(float), 'proxy_shadow.png', 0, 1)
    nm = down((nS + 1) / 2)
    Image.fromarray((nm * 255).astype(np.uint8)).resize(((X1 - X0) * 3, (Y1 - Y0) * 3), Image.NEAREST).save(
        os.path.join(WORK, 'proxy_normals.png'))
    print(json.dumps({k: v for k, v in meta.items() if not k.startswith('profile')}, indent=1))


if __name__ == '__main__':
    build()
