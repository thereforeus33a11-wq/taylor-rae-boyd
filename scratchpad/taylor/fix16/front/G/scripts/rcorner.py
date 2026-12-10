"""rcorner.py - G fix 2: the hair under the image-right jaw (x 846-890, y 336-440).

F filled this area with a vertical-only stretch of the hair (jaw2.corner_fill). The rows
came out near-identical (a flat striped panel), and v14's diagonal strand edge became a
ruler-straight vertical line at x 881 that runs into the jaw corner like a continuation of
the cheek outline.

New build (runs inside jaw2.rebuild, before the jaw stroke is drawn, so the stroke and its
anti-aliasing sit on the new pixels):
 1. MIRROR. Left of line (1) the pixels are the exact mirror of the image-left side
    (x -> 1600 - x, whole pixels): v14's own shaded hair panel with its faint strands, and
    the lock's lower edge, which becomes line (1). Mirrored, that edge runs from the jaw at
    about (860, 358) to (882, 432), the same place and slope as v14's own strand edge under
    the old wedge (v14: (870, 384) -> (882, 432)). So the strand edge is diagonal again.
 2. LIGHT STRAND. Between line (1) and line (2) the light hair is a smooth fill from the
    light pixels on both sides (the mirrored lock body and F's light strand). It is flat
    cream, like v14's light strands.
 3. LINE (2). v14's line (2) (the light strand's right edge) is in F only below y 398.
    Above that it is extended up to the jaw corner as a fitted stroke: a gentle curve that
    continues the existing line (Hermite, slope 0.02 at the top, 0.13 where it joins), with
    the width and ink colour measured on the existing line. Right of it the shaded hair band
    (F's pixels, x >= 886) is kept; the 0-2 px between the stroke and that band take the
    band's own flat colour from the same row.
Nothing is generated: mirrored pixels, local fills from neighbouring pixels, and one fitted
stroke matched to the line it continues.
"""
import numpy as np
from scipy import ndimage as ndi

from gcommon import luma, AXIS
import jaw2


def lock_edge_L(o):
    """Centre x of the lock's lower edge on the image-left side (the dark run left of the
    shaded panel), rows 356..440. Returns (ys, xs)."""
    Y = luma(o)
    ys, xs = [], []
    for y in range(356, 441):
        row = Y[y]
        x = 750
        # walk left over the panel (and the neck line's lilac rim) to the first dark run
        while x > 712 and row[x] < 110:          # skip the neck line / jaw if we start on it
            x -= 1
        while x > 712 and row[x] >= 110:
            x -= 1
        if x <= 712:
            continue
        lo = x
        while lo > 705 and row[lo - 1] < 110:
            lo -= 1
        xx = np.arange(lo - 2, x + 3)
        w = np.clip((185 - row[xx]) / 170.0, 0, 1)
        cx = float((w * xx).sum() / w.sum())
        if 714 <= cx <= 742:
            ys.append(y); xs.append(cx)
    return np.array(ys, float), np.array(xs, float)


def line2_centres(o, y0=398, y1=424):
    """Existing line (2) (light strand's right edge, x 884-895) centre per row, rows y0..y1."""
    Y = luma(o)
    out = {}
    for y in range(y0, y1 + 1):
        seg = Y[y, 883:897]
        j = int(np.argmin(seg))
        if seg[j] > 60:
            continue
        xx = np.arange(max(j - 2, 0), min(j + 3, len(seg)))
        w = np.clip((170 - seg[xx]) / 160.0, 0, 1)
        out[y] = 883 + float((w * xx).sum() / w.sum())
    return out


def hermite(y, ya, xa, ma, yb, xb, mb):
    h = yb - ya
    t = (y - ya) / h
    return ((2 * t**3 - 3 * t**2 + 1) * xa + (t**3 - 2 * t**2 + t) * h * ma
            + (-2 * t**3 + 3 * t**2) * xb + (t**3 - t**2) * h * mb)


def fill_from(img, known, todo, sigmas=(1.5, 2.5, 4.0, 6.0)):
    out = img.copy()
    w0 = known.astype(np.float64)
    left = todo.copy()
    for s in sigmas:
        den = ndi.gaussian_filter(w0, s)
        ok = left & (den > 0.05)
        if ok.any():
            for k in range(3):
                num = ndi.gaussian_filter(img[..., k] * w0, s)
                out[..., k][ok] = (num / np.maximum(den, 1e-9))[ok]
        left &= ~ok
        if not left.any():
            break
    return out


def build(o, c, info):
    """o: image after jaw2's mirror + corner fill (before the stroke). c: jaw path."""
    res = o.copy()
    H, W = o.shape[:2]
    x0, y0, x1, y1 = 840, 330, 900, 448
    yy, xx = np.mgrid[y0:y1, x0:x1]
    d, s, end, _ = jaw2.curve_field(c, np.stack([xx.ravel(), yy.ravel()], 1).astype(float), +1)
    d = d.reshape(yy.shape)
    wface = np.clip((2.0 - d) / 1.5, 0, 1)            # outside the face (the stroke covers the edge)
    # ---- line (1): mirrored lock edge, smoothed
    ly, lx = lock_edge_L(o)
    ok = (ly >= 362) & (ly <= 440)
    p = np.polyfit(ly[ok], 1600 - lx[ok], 3)
    resid = (1600 - lx[ok]) - np.polyval(p, ly[ok])
    info['line1_fit_rms'] = round(float(np.sqrt(np.mean(resid ** 2))), 2)
    X1 = lambda y: np.polyval(p, y)
    info['line1'] = {int(y): round(float(X1(y)), 1) for y in range(364, 441, 8)}
    # ---- line (2): existing centres below y 398, Hermite above
    L2 = line2_centres(o)
    yj = sorted(L2)
    info['line2_existing'] = {int(y): round(L2[y], 1) for y in yj[::4]}
    YJ = 402
    xj = float(np.median([L2[y] for y in yj if YJ - 2 <= y <= YJ + 2]))
    mj = float(np.polyfit([y for y in yj if YJ <= y <= YJ + 10], [L2[y] for y in yj if YJ <= y <= YJ + 10], 1)[0])
    mj = float(np.clip(mj, 0.08, 0.30))
    YT, XT = 334.0, xj - 2.1
    X2 = lambda y: np.where(y <= YJ, hermite(np.asarray(y, float), YT, XT, 0.02, YJ, xj, min(mj, 0.13)),
                            np.interp(y, yj, [L2[v] for v in yj]))
    info['line2'] = {int(y): round(float(X2(y)), 1) for y in range(336, 425, 8)}
    # line (2) width and ink, measured on the existing line (rows 404-418)
    Yl = luma(o)
    wts, inks = [], []
    for y in range(404, 419):
        cx = L2.get(y)
        if cx is None:
            continue
        xs_ = np.arange(int(cx) - 3, int(cx) + 4)
        bgL = np.median(Yl[y, int(cx) - 6:int(cx) - 3]); bgR = np.median(Yl[y, int(cx) + 4:int(cx) + 7])
        bg = np.where(xs_ < cx, bgL, bgR)
        wts.append(float(np.clip((bg - Yl[y, xs_]) / (bg - 5.0), 0, 1).sum()))
        inks.append(o[y, xs_[np.argmin(Yl[y, xs_])]])
    wline = float(np.median(wts)); ink = np.median(np.array(inks), 0)
    info['line2_weight'] = round(wline, 2); info['line2_ink'] = [round(float(v), 1) for v in ink]
    # ---- regions (in the box)
    X1b = X1(yy.astype(float)); X2b = X2(yy.astype(float))
    hw = np.where(yy <= YJ, 0.5 * (wline - 0.35) + 0.35 * np.clip((yy - YT) / (YJ - YT), 0, 1) * 0.5, 0.5 * wline)
    below = d < 2.0
    mir = below & (xx >= 846) & (xx <= X1b + 2.0) & (yy <= 447)
    light = below & (xx > X1b + 2.0) & (xx < X2b - hw - (0.5 if True else 0)) & (yy <= 428)
    light &= ~((yy > YJ) & (xx >= X2b - hw - 1.0))
    shade = below & (xx >= X2b) & (xx < 886) & (yy < YJ) & (yy >= YT)
    # 1. mirror
    sub = res[y0:y1, x0:x1]
    src = o[y0:y1, 1600 - xx[0]]
    wm = mir * wface
    sub[:] = sub * (1 - wm[..., None]) + src * wm[..., None]
    info['mirror_px'] = int(mir.sum())
    # 2. light fill: known = mirrored lock body just right of line (1) and F's light strand
    Ys = luma(sub)
    known = np.zeros_like(light)
    known |= mir & (xx > X1b + 1.0) & (Ys > 200)
    known |= (~mir) & (~light) & (xx >= X1b + 2.0) & (xx <= 886) & (Ys > 205) & (Ys < 228) & (yy <= 428) & below
    known &= ~light
    filled = fill_from(sub.copy(), known, light)
    wl = light * wface
    sub[:] = sub * (1 - wl[..., None]) + filled * wl[..., None]
    info['light_px'] = int(light.sum())
    # 3. shaded band edge: the band's own flat colour from the same row (x 887-889)
    for j, y in enumerate(range(y0, y1)):
        if YT <= y < YJ:
            col = np.median(o[y, 887:890], 0)
            m = shade[j]
            sub[j, m] = col
    info['shade_px'] = int(shade.sum())
    # 4. line (2) stroke, 4x4 supersampled coverage, fading into the existing line at y 398-406
    ss = 4
    off = (np.arange(ss) + 0.5) / ss - 0.5
    cov = np.zeros(yy.shape)
    for oy in off:
        for ox in off:
            py = yy + oy; px = xx + ox
            cx = X2(py.astype(float))
            h_ = np.where(py <= YJ, 0.5 * (wline - 0.35) + 0.35 * np.clip((py - YT) / (YJ - YT), 0, 1) * 0.5, 0.5 * wline)
            cov += (np.abs(px - cx) <= h_)
    cov /= ss * ss
    fade = np.clip((406.0 - yy) / 8.0, 0, 1) * np.clip((yy - YT + 1.0) / 2.0, 0, 1)
    a2 = cov * fade * wface * below
    sub[:] = sub * (1 - a2[..., None]) + ink[None, None, :] * a2[..., None]
    res[y0:y1, x0:x1] = sub
    info['line2_px'] = int((a2 > 0.5).sum())
    return res
