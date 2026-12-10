"""metrics.py: line-quality measurements shared by measure_style.py, gate.py and detect.py.

All measurements run on silhouette edge chains (outer edge of the black line, luma iso-line 100, resampled
at 1 px) so the OG, the bases and the results are measured the same way.

Per sample (1 px of contour):
  pos_res   positional residual from a local cubic (Savitzky-Golay 11 px) of the chain, along the normal (px)
  curv_res  curvature minus its sigma-10 smooth (1/px), computed on a sigma-1.5 smooth of the chain
  w         line width (half-rise crossings, px)       b     rim band width inside the line (px)
  halo      band-like pixels OUTSIDE the line (px)      rise  outer edge 10-90 % rise distance (px)
  fringe    max deviation from the background 1.5-3 px outside the edge (levels)
Per window (40 px, step 20): std of pos_res, curv_res, w-residual and b-residual (both from a sigma-4 smooth, so
real tapers / ramps are not penalised); max width jump over 3 px.
"""
import os
import sys

import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import LUMA, bilinear, chroma, curvature, gsmooth1d, luma, resample_polyline

WIN = 40
STEP = 20


def sky_background(img):
    """Background model for the OG af7a4a11 (blue sky and clouds instead of the grey studio backdrop)."""
    L = luma(img)
    r, g, b = img[..., 0], img[..., 1], img[..., 2]
    sky = ((b - r) > 22) & (L > 135) | ((L > 228) & (chroma(img) < 30))
    f = 4
    H, W, _ = img.shape
    hs, ws = (H + f - 1) // f, (W + f - 1) // f
    pad = np.zeros((hs * f, ws * f, 3), np.float32)
    padm = np.zeros((hs * f, ws * f), np.float32)
    pad[:H, :W] = img * sky[..., None]
    padm[:H, :W] = sky
    sm = pad.reshape(hs, f, ws, f, 3).sum((1, 3))
    smm = padm.reshape(hs, f, ws, f).sum((1, 3))
    num = np.stack([ndi.gaussian_filter(sm[..., c], 3, mode="nearest") for c in range(3)], -1)
    den = ndi.gaussian_filter(smm, 3, mode="nearest")[..., None]
    low = num / np.maximum(den, 1e-6)
    bg = np.stack([ndi.zoom(low[..., c], f, order=1, mode="nearest")[:H, :W] for c in range(3)], -1)
    return bg.astype(np.float32), sky


def edge_rise(img, bgm, P, nin):
    T = np.arange(-5.0, 4.01, 0.1)
    X = P[:, 0:1] + nin[:, 0:1] * T[None]
    Y = P[:, 1:2] + nin[:, 1:2] * T[None]
    L = bilinear(img, X, Y) @ LUMA
    out = np.full(len(P), np.nan)
    bgL = np.median(L[:, :20], 1)
    core = L[:, 50:].min(1)
    for k in range(len(P)):
        if bgL[k] - core[k] < 80:
            continue
        l90 = core[k] + 0.9 * (bgL[k] - core[k])
        l10 = core[k] + 0.1 * (bgL[k] - core[k])
        row = L[k]
        j90 = np.argmax(row < l90)
        j10 = np.argmax(row < l10)
        if j10 <= 0 or j90 <= 0 or j10 < j90:
            continue
        # subpixel crossings
        def cross(j, lev):
            a, b_ = row[j - 1], row[j]
            f = (a - lev) / (a - b_) if a != b_ else 0.0
            return T[j - 1] + f * 0.1
        out[k] = cross(j10, l10) - cross(j90, l90)
    return out


def fringe_dev(img, bgm, P, nin):
    """Max deviation from the background 1.5..3 px outside the edge (halo / grey fringe detector)."""
    T = np.array([-1.6, -2.2, -2.8])
    X = P[:, 0:1] + nin[:, 0:1] * T[None]
    Y = P[:, 1:2] + nin[:, 1:2] * T[None]
    C = bilinear(img, X, Y)
    B = bilinear(bgm, X, Y)
    return np.abs(C - B).max(-1).max(-1)


def coverage_width(img, P, nin, t_in, step=0.25):
    """Line width as integrated ink coverage across the line (outer half against the outside colour, inner half
    against the inside colour). Unlike the half-rise crossing it does not depend on where the pixel grid falls
    under an anti-aliased edge, so a perfectly even line reads as even. NaN where the contrast is too low."""
    K = len(P)
    T = np.arange(-4.0, 16.01, step)
    X = P[:, 0:1] + nin[:, 0:1] * T[None]
    Y = P[:, 1:2] + nin[:, 1:2] * T[None]
    L = bilinear(img, X.ravel(), Y.ravel()).reshape(X.shape + (3,)) @ LUMA
    out = np.full(K, np.nan)
    for k in range(K):
        ti = t_in[k]
        if not np.isfinite(ti) or ti > 12.5:
            continue
        lk = L[k]
        lout = np.median(lk[(T >= -3.0) & (T <= -1.75)])
        lin = np.median(lk[(T >= ti + 1.25) & (T <= ti + 2.5)])
        span = (T >= -3.0) & (T <= ti + 1.25)
        lcore = lk[(T >= 0) & (T <= ti)].min() if ti > 0 else lk[span].min()
        if lout - lcore < 30 or lin - lcore < 30:
            continue
        d = np.where(T < 0.5 * ti, (lout - lk) / (lout - lcore), (lin - lk) / (lin - lcore))
        out[k] = float(np.clip(d[span], 0, 1).sum() * step)
    return out


def junction_mask(img, P, nin, w, closed=False, grow=5, dark=110.0):
    """Samples where another stroke joins the line (its width reads as a spike there): a circle around the line
    centre, 3.5 px wider than the line, crosses dark ink 3+ times instead of twice. Grown by `grow` samples."""
    wv = np.isfinite(w)
    wm = float(np.nanmedian(w)) if wv.any() else 3.0
    wl = np.where(wv, np.clip(w, 1.0, 3 * wm), wm)
    wl = ndi.median_filter(wl, size=31, mode="wrap" if closed else "nearest")
    r = 0.5 * wl + 3.5
    C = P + nin * (0.5 * wl)[:, None]
    ang = np.linspace(0, 2 * np.pi, 64, endpoint=False)
    X = C[:, 0:1] + r[:, None] * np.cos(ang)[None]
    Y = C[:, 1:2] + r[:, None] * np.sin(ang)[None]
    v = bilinear(img, X.ravel(), Y.ravel()).reshape(X.shape + (3,)) @ LUMA
    d = v < dark
    runs = (d & ~np.roll(d, 1, axis=1)).sum(1)
    j = runs >= 3
    if grow and j.any():
        j = ndi.binary_dilation(j, structure=np.ones(2 * grow + 1, bool))
    return j


def chain_metrics(img, bgm, pts, nout, closed=False, bg_tol=4.5, bg_chroma=8.0):
    from reink import measure_profiles  # local import (reink imports silhouette)
    P, _ = resample_polyline(pts, 1.0, closed=closed)
    if len(P) < 12:
        return None
    from scipy.spatial import cKDTree
    _, k = cKDTree(pts).query(P)
    G = gsmooth1d(P, 4.0, closed)
    d = (np.roll(G, -1, 0) - np.roll(G, 1, 0)) if closed else np.gradient(G, axis=0)
    t = d / np.maximum(np.hypot(d[:, 0], d[:, 1])[:, None], 1e-9)
    nl = np.column_stack([-t[:, 1], t[:, 0]])
    s = np.sign((nl * nout[k]).sum())
    no = nl * (s if s else 1)
    nin = -no
    # positional residual from a curvature-preserving local cubic (Savitzky-Golay, 11 px): only jaggies remain
    from scipy.signal import savgol_filter
    if len(P) >= 11:
        Gs = savgol_filter(P, 11, 3, axis=0, mode="wrap" if closed else "interp")
    else:
        Gs = G
    pos_res = ((P - Gs) * no).sum(1)
    # curvature residual: curvature of the lightly smoothed edge minus a local cubic fit of it (21 px), so genuine
    # tight turns (heels, knuckles) are kept and only curvature noise (wobble, kinks) remains
    kap = curvature(gsmooth1d(P, 1.5, closed), closed)
    if len(kap) >= 21:
        curv_res = kap - savgol_filter(kap, 21, 3, mode="wrap" if closed else "interp")
    else:
        curv_res = kap - gsmooth1d(kap, 10.0, closed)
    M, T, C = measure_profiles(img, bgm, P, nin, "edge", bg_tol=bg_tol, bg_chroma=bg_chroma)
    junc = junction_mask(img, P, nin, M["w"], closed)
    wcov = coverage_width(img, P, nin, M["t_in"])
    w = np.where(np.isfinite(wcov), wcov, M["w"])
    rise = edge_rise(img, bgm, P, nin)
    fr = fringe_dev(img, bgm, P, nin)
    return dict(P=P, nin=nin, pos_res=pos_res, curv_res=curv_res, curv=gsmooth1d(kap, 10.0, closed), w=w, w_half=M["w"], b=M["b"], junc=junc,
                halo=M["halo"], rise=rise, fringe=fr, fillL=(M["fillB"] @ LUMA) if "fillB" in M else None, M=M)


def window_stats(m, win=WIN, step=STEP):
    """Per-window jitter numbers for one chain's metrics dict."""
    N = len(m["P"])
    out = []
    if N < win:
        idxs = [(0, N)]
    else:
        idxs = [(i, i + win) for i in range(0, N - win + 1, step)]
    w = m["w"]
    junc = m.get("junc")
    if junc is None:
        junc = np.zeros(N, bool)
    wv = np.isfinite(w) & ~junc
    if wv.sum() >= 2:
        idx = np.arange(N)
        wfill = np.interp(idx, idx[wv], w[wv])
    else:
        wfill = np.full(N, np.nanmedian(w) if np.isfinite(w).any() else 0.0)
    wsm = gsmooth1d(wfill, 4.0)
    b = m["b"]
    bsm = gsmooth1d(b, 4.0)
    for a, z in idxs:
        sl = slice(a, z)
        ww = w[sl]
        ok = np.isfinite(ww) & ~junc[sl]
        if ok.sum() > 4:  # junctions with other strokes read as width spikes: leave them out of the jitter
            ok &= ww < 1.6 * np.nanmedian(ww)
        wres = (ww - wsm[sl])[ok]
        jumps = np.abs(np.diff(ww[ok][::3])) if ok.sum() > 6 else np.array([0.0])
        bb = b[sl]
        present = bb >= 1.0
        bres = (bb - bsm[sl])[present] if present.sum() > 8 else np.array([0.0])
        rs = m["rise"][sl]
        out.append(dict(a=a, z=z, cx=float(m["P"][sl, 0].mean()), cy=float(m["P"][sl, 1].mean()),
                        pos=float(np.std(m["pos_res"][sl])), curv=float(np.std(m["curv_res"][sl])),
                        wj=float(np.std(wres)) if len(wres) > 4 else np.nan,
                        wjump=float(jumps.max()) if len(jumps) else 0.0,
                        bj=float(np.std(bres)), band_frac=float(present.mean()),
                        halo=float(np.mean(m["halo"][sl] >= 1.0)),
                        rise=float(np.nanmedian(rs)) if np.isfinite(rs).any() else np.nan,
                        fringe=float(np.percentile(m["fringe"][sl], 90)),
                        w_med=float(np.nanmedian(ww)) if ok.any() else np.nan))
    return out


def summarize(windows, keys=("pos", "curv", "wj", "wjump", "bj", "rise", "fringe", "w_med", "halo", "band_frac")):
    out = {}
    for k in keys:
        v = np.array([w[k] for w in windows], float)
        v = v[np.isfinite(v)]
        if len(v) == 0:
            continue
        out[k] = dict(p10=float(np.percentile(v, 10)), p25=float(np.percentile(v, 25)), p50=float(np.median(v)),
                      p75=float(np.percentile(v, 75)), p90=float(np.percentile(v, 90)), n=int(len(v)))
    return out
