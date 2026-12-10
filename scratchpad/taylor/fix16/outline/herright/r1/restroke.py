"""restroke.py: re-ink one line segment from a source image (v14) as a fitted, supersampled stroke.

The line is followed along a hand-placed guide polyline (a rough path along the line). Across the guide, the old
line's centre and width are measured from the source's darkness profile, the centre is smoothed (and pinned to the
old centre at both ends over `ramp` px), the width is made steady (a target, or the smoothed old width, pinned to
the old width at both ends). The new line is rendered 4x supersampled in the old line's ink colour; the pixels
beside it take the source's pixels from just beyond the old line on the same side (the profile is shifted, so the
skin / band / background texture stays as it was and nothing of the old line is left as a ghost). Far from the line
the shift eases back to nothing, so the corridor has no seam.
"""
import sys

import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree

sys.path.insert(0, "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/herright/work")
import paint_hr as pb  # noqa: E402

LUMA = np.array([0.2126, 0.7152, 0.0722])


def bilinear(img, x, y):
    H, W = img.shape[:2]
    x = np.clip(x, 0, W - 1.001)
    y = np.clip(y, 0, H - 1.001)
    x0 = np.floor(x).astype(int)
    y0 = np.floor(y).astype(int)
    fx = (x - x0)[..., None] if img.ndim == 3 else (x - x0)
    fy = (y - y0)[..., None] if img.ndim == 3 else (y - y0)
    a = img[y0, x0]
    b = img[y0, x0 + 1]
    c = img[y0 + 1, x0]
    d = img[y0 + 1, x0 + 1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def smoothstep(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def measure(src, G, n, R=6.0, dark_hi=150.0, dark_lo=25.0, dt=0.2):
    """old line centre offset c (along n) and darkness width w per guide sample"""
    L = src.astype(np.float64) @ LUMA
    ts = np.arange(-R, R + 1e-9, dt)
    X = G[:, 0:1] + n[:, 0:1] * ts[None]
    Y = G[:, 1:2] + n[:, 1:2] * ts[None]
    P = bilinear(L, X, Y)
    d = np.clip((dark_hi - P) / (dark_hi - dark_lo), 0, 1)
    c = np.zeros(len(G))
    w = np.zeros(len(G))
    for i in range(len(G)):
        di = d[i]
        on = di > 0.5
        if not on.any():
            c[i], w[i] = np.nan, np.nan
            continue
        lab, nl = ndi.label(on)
        # the dark run nearest the guide
        best, bd = None, 1e9
        for l in range(1, nl + 1):
            idx = np.nonzero(lab == l)[0]
            dist = np.abs(ts[idx]).min()
            if dist < bd:
                bd, best = dist, idx
        a, b = best.min(), best.max()
        while a > 0 and di[a - 1] > 0.02 and di[a - 1] <= di[a] + 0.05:
            a -= 1
        while b < len(ts) - 1 and di[b + 1] > 0.02 and di[b + 1] <= di[b] + 0.05:
            b += 1
        seg = di[a:b + 1]
        c[i] = (ts[a:b + 1] * seg).sum() / seg.sum()
        w[i] = seg.sum() * dt
    # fill gaps
    ok = np.isfinite(c)
    if not ok.all():
        ii = np.arange(len(c))
        c = np.interp(ii, ii[ok], c[ok])
        w = np.interp(ii, ii[ok], w[ok])
    return c, w


def restroke(cur, src, guide, R=6.0, width=None, smooth=8.0, wsmooth=12.0, ramp=15.0, end_xfade=4.0,
             ink=None, gap=0.8, ss=4, protect=None, c_override=None, ends=(True, True), w_end=None, reach=None,
             dark_hi=150.0, debug=False, path_src=None, band=None):
    """cur: current float image (HxWx3), src: source image to read the old line from (v14).
    guide: list of (x, y). width: None (smoothed old width), a number, or a callable u_frac -> width.
    ends: pin the centre/width to the old line at the (start, end); an unpinned end keeps the smoothed values.
    w_end: optional (w0, w1) widths at the two ends (e.g. a taper to a tip) instead of the old widths.
    Returns (new image, changed mask)."""
    cur = cur.astype(np.float32)
    srcf = src.astype(np.float32)
    H, W = cur.shape[:2]
    G, _ = pb.dense_curve(np.asarray(guide, float), step=0.5)
    t, n = pb._frame(G)
    c, w = measure(srcf, G, n, R=R, dark_hi=dark_hi)
    # the path the new line follows: the source's line, or (path_src) the line of another image (the current one)
    cp = c if path_src is None else measure(path_src.astype(np.float32), G, n, R=R, dark_hi=dark_hi)[0]
    U = len(G)
    u = np.arange(U) * 0.5
    Ulen = u[-1]
    # smoothed centre, pinned at the ends
    cs = ndi.gaussian_filter1d(cp, smooth / 0.5, mode="nearest")
    e0 = 1 - smoothstep(u / ramp) if ends[0] else np.zeros(U)
    e1 = 1 - smoothstep((Ulen - u) / ramp) if ends[1] else np.zeros(U)
    e = np.maximum(e0, e1)
    cn = cs + (cp - cs) * e
    if c_override is not None:
        cn = c_override(u / max(Ulen, 1e-6), cn)
    ws = ndi.gaussian_filter1d(w, wsmooth / 0.5, mode="nearest")
    if width is None:
        wt = ws
    elif callable(width):
        wt = np.asarray(width(u / max(Ulen, 1e-6)), float) * np.ones(U)
    else:
        wt = np.full(U, float(width))
    wo0 = w[: max(1, int(3 / 0.5))].mean()
    wo1 = w[-max(1, int(3 / 0.5)):].mean()
    if w_end is not None:
        if w_end[0] is not None:
            wo0 = w_end[0]
        if w_end[1] is not None:
            wo1 = w_end[1]
    wn = wt * (1 - e0 - e1).clip(0, 1) + wo0 * e0 + wo1 * e1
    if not ends[0] and w_end is not None and w_end[0] is not None:
        wn = wn * (1 - (1 - smoothstep(u / ramp))) + w_end[0] * (1 - smoothstep(u / ramp))
    if not ends[1] and w_end is not None and w_end[1] is not None:
        wn = wn * smoothstep((Ulen - u) / ramp) + w_end[1] * (1 - smoothstep((Ulen - u) / ramp))
    ho = ws / 2.0 + 0.5   # old half width incl. its anti-aliasing (smoothed: row noise of the old edge is not copied)
    ho = np.maximum(ho, w / 2.0 + 0.5) * 0.5 + ho * 0.5
    if ink is None:
        Lsrc = srcf @ LUMA.astype(np.float32)
        xs = np.clip(np.rint(G[:, 0] + n[:, 0] * c).astype(int), 0, W - 1)
        ys = np.clip(np.rint(G[:, 1] + n[:, 1] * c).astype(int), 0, H - 1)
        sel = Lsrc[ys, xs] < 45
        ink = np.median(srcf[ys[sel], xs[sel]], 0) if sel.sum() > 3 else np.array([14.0, 8.0, 9.0])
    ink = np.asarray(ink, np.float32)
    Rw = float(reach) if reach is not None else float(max(ho.max(), wn.max() / 2) + 4.0)
    # pixels of the corridor
    x0 = int(max(0, np.floor(G[:, 0].min() - Rw - 2)))
    x1 = int(min(W, np.ceil(G[:, 0].max() + Rw + 3)))
    y0 = int(max(0, np.floor(G[:, 1].min() - Rw - 2)))
    y1 = int(min(H, np.ceil(G[:, 1].max() + Rw + 3)))
    tree = cKDTree(G)
    yy, xx = np.mgrid[y0:y1, x0:x1]
    Pp = np.column_stack([xx.ravel(), yy.ravel()]).astype(float)
    dist, k = tree.query(Pp)
    rel = Pp - G[k]
    sg = (rel * n[k]).sum(1)
    lat = (rel * t[k]).sum(1)
    inside_u = ~(((k == 0) & (lat < -0.3)) | ((k == U - 1) & (lat > 0.3)))
    s_new = sg - cn[k]
    corr = inside_u & (np.abs(s_new) <= Rw)
    # coverage of the new stroke (ss x ss subsamples)
    cov = np.zeros(len(Pp))
    for a in range(ss):
        for b in range(ss):
            Q = Pp + np.array([(b + 0.5) / ss - 0.5, (a + 0.5) / ss - 0.5])
            dq, kq = tree.query(Q)
            relq = Q - G[kq]
            sq = (relq * n[kq]).sum(1) - cn[kq]
            latq = (relq * t[kq]).sum(1)
            okq = ~(((kq == 0) & (latq < -0.3)) | ((kq == U - 1) & (latq > 0.3)))
            cov += (okq & (np.abs(sq) < wn[kq] / 2.0))
    cov /= ss * ss
    # side colour: the source just beyond the old line on the same side, easing to identity far out
    sgn = np.where(s_new >= 0, 1.0, -1.0)
    a_ = np.maximum(np.abs(s_new) - wn[k] / 2.0, 0.0)
    near = c[k] + sgn * (ho[k] + gap + a_)
    far = cn[k] + s_new
    lam = smoothstep((a_ - 1.0) / max(Rw - 1.0 - wn[k].mean() / 2.0, 1.0))
    s_old = (1 - lam) * near + lam * far
    qx = G[k, 0] + n[k, 0] * s_old
    qy = G[k, 1] + n[k, 1] * s_old
    side = bilinear(srcf, qx, qy)
    if band is not None:
        # rim band on one side (bside: +1 = along n, -1 = against n), width bw(u), 1.5 px inner ramp
        bside, bw, bcol = band
        bwu = np.asarray(bw(u / max(Ulen, 1e-6)), float) * np.ones(U) if callable(bw) else np.full(U, float(bw))
        bcol = np.asarray(bcol, np.float32)
        Rr = 1.5
        on = (s_new * bside) > 0
        dd = np.abs(s_new) - wn[k] / 2.0
        ba = np.where(on & (dd > -0.5), np.clip((bwu[k] + Rr - dd) / Rr, 0, 1), 0.0) * np.clip(bwu[k] / 0.6, 0, 1)
        side = ba[:, None] * bcol[None] + (1 - ba[:, None]) * side
    new = cov[:, None] * ink[None] + (1 - cov[:, None]) * side
    # end crossfade
    uu = k * 0.5
    al = smoothstep(np.minimum(uu, Ulen - uu) / max(end_xfade, 1e-6)) if end_xfade > 0 else np.ones(len(uu))
    # far edge of the corridor: identity anyway (lam -> 1); weight by corridor
    orig = cur[yy.ravel(), xx.ravel()]
    out_px = al[:, None] * new + (1 - al[:, None]) * orig
    out = cur.copy()
    sel = corr
    if protect is not None:
        sel &= ~protect[yy.ravel(), xx.ravel()]
    ys_, xs_ = yy.ravel()[sel], xx.ravel()[sel]
    out[ys_, xs_] = out_px[sel]
    chg = np.zeros((H, W), bool)
    chg[ys_, xs_] = True
    if debug:
        return out, chg, dict(c=c, w=w, cn=cn, wn=wn, G=G, n=n, ink=ink)
    return out, chg
