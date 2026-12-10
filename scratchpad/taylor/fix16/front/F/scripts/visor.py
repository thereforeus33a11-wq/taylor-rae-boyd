"""visor.py - level, centre and square up the red visor (clothed image only).

The visor is warped together with the hair around it (no cut-out, so nothing has to be
invented behind it). A second thin-plate spline acts in the frame after the main warp:
  - v14's visor curves (band top edge, the line between band and brim, brim bottom edge,
    the inner edges of the two dark side panels, the two brim tips) are traced from the
    clothed image and carried through the main forward field;
  - their targets: rotate so the brim tips are level, centre on x = 800, then make each
    curve symmetric (mean of its left and right halves) with the two side panels made the
    same width (the wide left panel is what made the visor read as turned);
  - anchors with zero motion keep the face (brows and below), the outer hair silhouette
    and the mask edge where the main warp put them.
The two backward maps are composed, so v14 is resampled only once.
"""
import math
import os

import numpy as np
from scipy import ndimage as ndi

from common import *  # noqa
import build_field as BF

VBOX = (640, 85, 945, 262)
PANEL_KNOTS = os.environ.get('PANEL_KNOTS') == '1'
ANCHOR_GAP = float(os.environ.get('ANCHOR_GAP', '12'))


def visor_mask(c):
    x0, y0, x1, y1 = VBOX
    sub = c[y0:y1, x0:x1]
    R, G, B = sub[..., 0], sub[..., 1], sub[..., 2]
    red = (R - G > 45) & (R - B > 35) & (R > 80)
    lab, n = ndi.label(red)
    big = np.argmax(ndi.sum(red, lab, range(1, n + 1))) + 1
    m = ndi.binary_fill_holes(ndi.binary_closing(lab == big, iterations=3))
    full = np.zeros(c.shape[:2], bool)
    full[y0:y1, x0:x1] = m
    return full


def trace(c):
    """Return dict of curves (list of (x, y)) in v14 coordinates."""
    m = visor_mask(c)
    Y = luma(c)
    ys, xs = np.nonzero(m)
    xa, xb = xs.min(), xs.max()
    top, bot, mid = [], [], []
    for x in range(xa + 2, xb - 1):
        col = np.nonzero(m[:, x])[0]
        if len(col) < 6:
            continue
        t, b = col.min(), col.max()
        top.append((x, t - 0.5))
        bot.append((x, b + 0.5))
        # middle line: darkest run strictly inside
        seg = Y[t + 3:b - 2, x]
        if len(seg) > 4 and seg.min() < 90:
            j = int(np.argmin(seg))
            mid.append((x, t + 3 + j))
    # side panels and brim tips: hand-checked on 4x zooms of v14 (look/v14c_visor4.png and the
    # dark-red row map in notes.md). Left panel 21-25 px wide, right panel 5-6 px wide.
    def keep(pts, xa_, xb_):
        pts = [p for p in pts if xa_ <= p[0] <= xb_]
        if len(pts) < 8:
            return pts
        P = np.array(pts, float)
        sm = ndi.median_filter(P[:, 1], size=9, mode='nearest')
        return [tuple(p) for p, m_ in zip(pts, sm) if abs(p[1] - m_) <= 2.0]
    return dict(top=keep(top, 712, 900), bot=keep(bot, 700, 902), mid=keep(mid, 724, 893),
                panelL=PANEL_L, panelR=PANEL_R, tipL=TIP_L, tipR=TIP_R, xa=int(xa), xb=int(xb))


PANEL_L = [(731.0, 156.0), (728.0, 162.0), (726.0, 168.0), (724.5, 174.0), (721.5, 180.0)]
PANEL_R = [(895.0, 156.0), (897.0, 160.0), (899.0, 164.0), (900.5, 168.0), (901.5, 172.0), (903.0, 176.0), (904.5, 180.0)]
TIP_L = (665.0, 231.0)
TIP_R = (911.0, 191.0)


def fwd_pts(F, pts):
    x0, y0 = CROP[0], CROP[1]
    P = np.array(pts, float)
    d = np.stack([ndi.map_coordinates(F[..., k], [P[:, 1] - y0, P[:, 0] - x0], order=1) for k in range(2)], 1)
    return P + d


def smooth_curve(pts, deg=5):
    """The traced edges jitter by a pixel or two (integer rows, strands touching the outline).
    v14's visor edges are smooth arcs, so use a least-squares polynomial y(x) through them."""
    P = np.array(pts, float)
    c = np.polyfit(P[:, 0] - 800, P[:, 1], deg)
    return [(x, float(np.polyval(c, x - 800))) for x in P[:, 0]]


def targets(tr, F):
    """Source points (main-warped frame) and symmetric targets for the visor TPS."""
    tr = dict(tr)
    for k in ('top', 'mid', 'bot'):
        tr[k] = smooth_curve(tr[k])
    P = {k: fwd_pts(F, tr[k]) for k in ('top', 'bot', 'mid', 'panelL', 'panelR')}
    tL, tR = fwd_pts(F, [tr['tipL']])[0], fwd_pts(F, [tr['tipR']])[0]
    ang = math.atan2(tR[1] - tL[1], tR[0] - tL[0])
    c = (tL + tR) / 2

    def derot(Q):
        Q = np.asarray(Q, float) - c
        ca, sa = math.cos(-ang), math.sin(-ang)
        return np.stack([Q[:, 0] * ca - Q[:, 1] * sa, Q[:, 0] * sa + Q[:, 1] * ca], 1)

    D = {k: derot(v) for k, v in P.items()}
    dL, dR = derot([tL])[0], derot([tR])[0]
    pL = np.median(D['panelL'][:, 0]); pR = np.median(D['panelR'][:, 0])
    T = (dR[0] - dL[0]) / 2
    Pn = (pR - pL) / 2
    if PANEL_KNOTS:
        ks = [dL[0], pL, 0.0, pR, dR[0]]
        kt = [-T, -Pn, 0.0, Pn, T]
    else:
        ks = [dL[0], dR[0]]
        kt = [-T, T]
    # vertical: keep the de-rolled height of the brim tips' midpoint at the main-warped
    # height of the original visor centre, so the visor does not move up or down overall
    ybase = c[1]

    def dmap(d):
        return np.interp(d, ks, kt)

    def dinv(d):
        return np.interp(d, kt, ks)

    src, dst = [], []
    curves = {}
    for k in ('top', 'mid', 'bot'):
        Dk = D[k]
        order = np.argsort(Dk[:, 0])
        ds, yv = Dk[order, 0], Dk[order, 1]

        def Yt(dt):
            return np.interp(dinv(dt), ds, yv)
        # symmetric target: even polynomial (d^0, d^2, d^4) through the left/right mean
        dd = np.linspace(-T + 2, T - 2, 81)
        ok = (dinv(dd) >= ds.min()) & (dinv(dd) <= ds.max()) & (dinv(-dd) >= ds.min()) & (dinv(-dd) <= ds.max())
        ym = 0.5 * (Yt(dd[ok]) + Yt(-dd[ok]))
        A = np.stack([np.ones(ok.sum()), dd[ok] ** 2, dd[ok] ** 4], 1)
        coef = np.linalg.lstsq(A, ym, rcond=None)[0]
        tgt = []
        for i in range(0, len(Dk), 4):
            dt = dmap(Dk[i, 0])
            if abs(dt) > T - 1:
                continue
            ysym = coef[0] + coef[1] * dt ** 2 + coef[2] * dt ** 4
            src.append(P[k][i].tolist())
            dst.append([AXIS + dt, ybase + ysym])
            tgt.append([AXIS + dt, ybase + ysym])
        curves[k] = tgt
    for k, sg in ((('panelL', -1), ('panelR', 1)) if PANEL_KNOTS else ()):
        for i in range(0, len(D[k]), 4):
            dt = sg * Pn
            # its height: keep its de-rolled v, symmetrised with the other panel's span
            src.append(P[k][i].tolist())
            dst.append([AXIS + dt, ybase + D[k][i, 1]])
    for tp, sg, dd in ((tL, -1, dL), (tR, 1, dR)):
        src.append(tp.tolist())
        dst.append([AXIS + sg * T, ybase + 0.5 * (dL[1] + dR[1])])
    info = dict(roll_deg=round(math.degrees(ang), 2), centre=[round(float(c[0]), 1), round(float(c[1]), 1)],
                half_span=round(float(T), 1), panel_half=round(float(Pn), 1), panel_src=[round(float(pL), 1), round(float(pR), 1)])
    return np.array(src), np.array(dst), curves, info


def anchors(F):
    """Zero-motion points (main-warped frame): face, brows, hair silhouette, mask edge."""
    pts = []
    # face and brows: everything below the brows' top line in the main-warped frame
    for x in range(690, 912, 8):
        pts.append((x, 222.0 if 705 <= x <= 900 else 236.0))
    for y in range(240, 470, 12):
        for x in range(700, 905, 12):
            pts.append((x, y))
    M = mask()
    E = BF.boundary_pts(M, 8)
    pts += [tuple(p) for p in E]
    sil = BF.silhouette_mask(V14B) & M
    sil = ndi.binary_opening(sil, iterations=2)
    S = BF.boundary_pts(sil, 8)
    S = S[(S[:, 1] < 300)]
    pts += [tuple(p) for p in S]
    return np.array(pts, float)


def compose(B, F, info=None):
    """Return the backward map for the clothed image: main warp then visor warp."""
    c = load(V14C)
    tr = trace(c)
    src, dst, curves, vinfo = targets(tr, F)
    A = anchors(F)
    # drop anchors too close to visor constraints
    keep = np.array([np.min(np.hypot(*(np.vstack([src, dst]) - a).T)) > ANCHOR_GAP for a in A])
    A = A[keep]
    S = np.vstack([src, A]); D = np.vstack([dst, A])
    tps = BF.TPS(D, S - D, 0.0)               # backward, visor stage
    Bv = BF.eval_grid(tps)
    x0, y0, x1, y1 = CROP
    Mc = mask()[y0:y1, x0:x1]
    Bv[~Mc] = 0
    # compose: s = t + Bv(t); then main: s + B(s)
    H, W = Bv.shape[:2]
    gy, gx = np.mgrid[0:H, 0:W].astype(float)
    sx, sy = gx + Bv[..., 0], gy + Bv[..., 1]
    Bm = np.stack([ndi.map_coordinates(B[..., k], [sy, sx], order=1, mode='nearest') for k in range(2)], -1)
    Bt = Bv + Bm
    Bt[~Mc] = 0
    if info is not None:
        info.update(vinfo)
        info['n_constraints'] = int(len(src)); info['n_anchors'] = int(len(A))
        info['curves_target'] = {k: v[::6] for k, v in curves.items()}
    return Bt


def old_footprint(Bt, grow=5):
    """Output pixels whose source (composed backward map) lies on v14's visor (grown by
    `grow` px to take its outline and anti-aliasing)."""
    c = load(V14C)
    vm = ndi.binary_dilation(visor_mask(c), iterations=grow)
    x0, y0, x1, y1 = CROP
    H, W = Bt.shape[:2]
    gy, gx = np.mgrid[0:H, 0:W].astype(float)
    sx = np.round(gx + x0 + Bt[..., 0]).astype(int)
    sy = np.round(gy + y0 + Bt[..., 1]).astype(int)
    fp = np.zeros(c.shape[:2], bool)
    fp[y0:y1, x0:x1] = vm[np.clip(sy, 0, c.shape[0] - 1), np.clip(sx, 0, c.shape[1] - 1)]
    return fp


def mirror_right_half(out, info=None, alt=None, old_fp=None):
    """After the warp the visor's outline is symmetric, but its left end still carries v14's
    wide dark side panel (the turned-head cue). Replace the left half of the visor with the
    mirror of its right half (whole pixels, mirror about x = 800): both ends then show the
    same narrow side panel. Visor pixels on the left that the mirrored half does not cover
    (thin slivers at the old left tip) take the nearest hair pixel just outside."""
    x0, y0, x1, y1 = VBOX[0], VBOX[1] - 10, VBOX[2] + 15, VBOX[3] + 10
    sub = out[y0:y1, x0:x1]
    R, G, B = sub[..., 0], sub[..., 1], sub[..., 2]
    Y = luma(sub)
    redish = (R - G > 45) & (R - B > 30) & (R > 80)
    lav = (R > 140) & (B > G + 8) & (R - G > 30)            # the lavender inner side of the band
    lab, n = ndi.label(redish)
    big = np.argmax(ndi.sum(redish, lab, range(1, n + 1))) + 1
    core = ndi.binary_fill_holes(ndi.binary_closing((lab == big) | (lav & ndi.binary_dilation(lab == big, iterations=6)), iterations=2))
    ring = ndi.binary_dilation(core, iterations=4) & (Y < 120)      # black outline + its dark AA
    vm = core | ring
    vm = vm | (ndi.binary_dilation(vm, iterations=1) & ~core)       # one more AA pixel
    full = np.zeros(out.shape[:2], bool)
    full[y0:y1, x0:x1] = vm
    res = out.copy()
    H, W = full.shape
    xs = np.arange(W)
    right = full & (xs[None, :] > 800)
    ys_, xr = np.nonzero(right)
    xl = 1600 - xr
    res[ys_, xl] = out[ys_, xr]
    covered = np.zeros_like(full)
    covered[ys_, xl] = True
    left_old = full & (xs[None, :] < 800) & ~covered
    new_vis = covered | right
    if alt is not None:
        # Above the new visor (and beside its ends, down to the end's lowest row) the hair
        # should be plain hair. Where the clothed render still differs from the bare render
        # there (v14's clothed-only shading of the old, rolled visor position), take the
        # bare render's hair.
        cols = np.nonzero(new_vis.any(0))[0]
        xa_, xb_ = cols.min(), cols.max()
        above = np.zeros_like(full)
        yy = np.arange(H)[:, None]
        for x in range(xa_, xb_ + 1):
            ys_c = np.nonzero(new_vis[:, x])[0]
            if len(ys_c):
                above[:ys_c.min(), x] = True
        yl = np.nonzero(new_vis[:, xa_:xa_ + 4].any(1))[0].max()
        yr = np.nonzero(new_vis[:, xb_ - 3:xb_ + 1].any(1))[0].max()
        above[:yl + 15, :xa_] = True
        above[:yr + 15, xb_ + 1:] = True
        win = np.zeros_like(full)
        win[55:VBOX[3] + 10, VBOX[0] - 15:VBOX[2] + 20] = True
        d = np.abs(out - alt).max(-1) > 6
        left_old = left_old | (ndi.binary_dilation(d & above & win, iterations=1) & above & ~new_vis)
        if old_fp is not None:
            # pixels that came from v14's visor but now lie above or beside the new visor
            # (not under the brim: there the clothed shadow stays)
            side = np.zeros_like(full)
            side[:, :xa_] = True
            side[:, xb_ + 1:] = True
            left_old = left_old | (old_fp & ~new_vis & (above | side) & win)
        if info is not None:
            info['above_fill_px'] = int((d & above & win).sum())
    ly, lx = np.nonzero(left_old)
    if alt is not None:
        # hair from the bare render at the same place (same main field, so the same
        # hair geometry; v14's own bare pixels), feathered 1 px into the neighbours
        res[ly, lx] = alt[ly, lx]
        edge = ndi.binary_dilation(left_old, iterations=1) & ~left_old & ~new_vis
        ey, ex = np.nonzero(edge)
        res[ey, ex] = 0.5 * res[ey, ex] + 0.5 * alt[ey, ex]
    else:
        # fill slivers from the nearest non-visor pixel (hair) - distance transform indices
        hair = ~full & ~covered
        dist, (iy, ix) = ndi.distance_transform_edt(~hair, return_indices=True)
        res[ly, lx] = out[iy[ly, lx], ix[ly, lx]]
    if info is not None:
        info['mirror_px'] = int(len(ys_)); info['sliver_px'] = int(len(ly))
        info['sliver_fill'] = 'bare render' if alt is not None else 'nearest hair'
    return res
