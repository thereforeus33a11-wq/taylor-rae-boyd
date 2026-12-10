"""v14 front helpers: fills, strokes, contour re-lining."""
import numpy as np, cv2
from PIL import Image

INK = np.array((14, 10, 10), np.float32)
BG = np.array((202, 202, 202), np.float32)


def load(p):
    return np.asarray(Image.open(p).convert('RGB')).astype(np.float32)


def save(a, p):
    Image.fromarray(np.clip(np.rint(a), 0, 255).astype(np.uint8)).save(p)


def L(img):
    return img[..., :3].mean(2)


def nc_fill(img, mask, valid=None, scales=(1.5, 3, 5, 8, 12, 18, 26, 40)):
    out = img.copy().astype(np.float32)
    v = (~mask) if valid is None else (valid & ~mask)
    v = v.astype(np.float32)
    filled = ~mask.copy()
    for s in scales:
        num = cv2.GaussianBlur(out * v[..., None], (0, 0), s)
        den = cv2.GaussianBlur(v, (0, 0), s)
        est = num / np.maximum(den, 1e-6)[..., None]
        take = (~filled) & (den > 0.15)
        out[take] = est[take]; filled |= take
        v = np.maximum(v, take.astype(np.float32))   # progressive: filled pixels support the next scale
    if (~filled).any():                               # anything still empty: nearest filled value
        idx = cv2.distanceTransformWithLabels((~filled).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)[1]
        ys, xs = np.nonzero(filled)
        lab = np.zeros(idx.max() + 1, np.int64)
        lab_f = idx[filled]
        lut_y = np.zeros(idx.max() + 1, np.int64); lut_x = np.zeros(idx.max() + 1, np.int64)
        lut_y[lab_f] = ys; lut_x[lab_f] = xs
        q = ~filled
        out[q] = out[lut_y[idx[q]], lut_x[idx[q]]]
    return out


def dil(m, r):
    if r <= 0: return m
    return cv2.dilate(m.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))).astype(bool)


def erase(img, mask, grow=1, valid=None, feather=0.8):
    m = dil(mask, grow)
    f = nc_fill(img, m, valid)
    a = cv2.GaussianBlur(m.astype(np.float32), (0, 0), feather)[..., None] if feather else m[..., None].astype(np.float32)
    a = np.maximum(a, m[..., None])
    return img * (1 - a) + f * a


def catmull(pts, n=40):
    P = np.array(pts, float)
    P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for t in np.linspace(0, 1, n, endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(P[-2])
    return np.array(out)


def stroke_cov(shape, pts, wfun, ss=4, closed=False, n=40):
    """coverage map (H,W) of a variable-width brush stroke along a Catmull-Rom spline.
    wfun(t) -> width at arclength fraction t (array)."""
    C = catmull(pts, n)
    seg = np.diff(C, axis=0); sl = np.hypot(seg[:, 0], seg[:, 1]); cum = np.concatenate([[0], np.cumsum(sl)]); Lt = max(cum[-1], 1e-6)
    w = wfun(cum / Lt)
    H, W = shape
    wm = float(np.max(w))
    x0 = max(int(np.floor(C[:, 0].min() - wm - 2)), 0); x1 = min(int(np.ceil(C[:, 0].max() + wm + 3)), W)
    y0 = max(int(np.floor(C[:, 1].min() - wm - 2)), 0); y1 = min(int(np.ceil(C[:, 1].max() + wm + 3)), H)
    cov = np.zeros((H, W), np.float32)
    if x1 <= x0 or y1 <= y0: return cov
    xs = (np.arange((x1 - x0) * ss) + 0.5) / ss + x0; ys = (np.arange((y1 - y0) * ss) + 0.5) / ss + y0
    X, Y = np.meshgrid(xs, ys)
    best = np.full(X.shape, 1e9, np.float32)
    for i in range(len(C) - 1):
        p, q = C[i], C[i + 1]; d = q - p; L2 = max(d @ d, 1e-9)
        u = np.clip(((X - p[0]) * d[0] + (Y - p[1]) * d[1]) / L2, 0, 1)
        dist = np.hypot(X - (p[0] + u * d[0]), Y - (p[1] + u * d[1]))
        ww = w[i] + (w[i + 1] - w[i]) * u
        best = np.minimum(best, dist - ww / 2)
    a = (best <= 0).astype(np.float32)
    cov[y0:y1, x0:x1] = a.reshape(y1 - y0, ss, x1 - x0, ss).mean((1, 3))
    return cov


def taper(wmax, a=0.3, b=0.3, wmin=0.4, pw=0.8):
    def f(t):
        w = np.ones_like(t)
        if a > 0: w = np.minimum(w, np.clip(t / a, 0, 1) ** pw)
        if b > 0: w = np.minimum(w, np.clip((1 - t) / b, 0, 1) ** pw)
        return wmin + (wmax - wmin) * w
    return f


def paint(img, cov, color, opacity=1.0):
    a = (cov * opacity)[..., None]
    return img * (1 - a) + np.array(color, np.float32) * a


def stroke(img, pts, wmax, color, taper_=(0.35, 0.35), wmin=0.3, opacity=1.0):
    cov = stroke_cov(img.shape[:2], pts, taper(wmax, taper_[0], taper_[1], wmin))
    return paint(img, cov, color, opacity)


def smooth1d(v, s):
    if s <= 0: return v
    r = int(3 * s) + 1
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / s) ** 2); k /= k.sum()
    return np.convolve(np.pad(v, r, mode='edge'), k, 'valid')


def interp_ctrl(ys, ctrl):
    """smooth curve x(y) through control points (y,x) (Catmull-Rom in (x,y), resampled per row)."""
    pts = [(x, y) for y, x in ctrl]
    C = catmull(pts, 60)
    order = np.argsort(C[:, 1])
    return np.interp(ys, C[order, 1], C[order, 0])


def measure_line(img, y0, y1, xa, xb, pick='first', thr=100):
    """per row: sub-pixel centre and width of the first/last dark run in [xa,xb)."""
    g = L(img)
    out = {}
    for y in range(y0, y1):
        row = g[y, xa:xb]
        idx = np.nonzero(row < thr)[0]
        if len(idx) == 0: continue
        sp = np.split(idx, np.nonzero(np.diff(idx) > 1)[0] + 1); sp = [s for s in sp if len(s) >= 2]
        if not sp: continue
        s = sp[0] if pick == 'first' else sp[-1]
        lo, hi = max(s[0] - 2, 0), min(s[-1] + 3, len(row))
        a = np.clip((150 - row[lo:hi]) / 130.0, 0, 1)
        xs = np.arange(lo, hi) + xa
        out[y] = ((xs * a).sum() / max(a.sum(), 1e-6), a.sum())
    return out


def reline(img, y0, y1, xa, xb, pick, ctrl, skin_side, width=None, falloff=22, bg=None, ramp=12,
           rim=None, ink=INK, thr=100, soft=0.45):
    """Move an (almost vertical) outline to the target curve given by ctrl [(y,x),...] and re-ink it crisply.
    skin_side=+1 if the body is at larger x. rim=(w0,w1,cols) re-renders the rim band (optional)."""
    H, W = img.shape[:2]
    bgc = BG if bg is None else np.array(bg, np.float32)
    m = measure_line(img, y0, y1, xa, xb, pick, thr)
    ys = np.arange(y0, y1)
    ky = sorted(m)
    cur = np.interp(ys, ky, [m[k][0] for k in ky])
    wid = np.interp(ys, ky, [m[k][1] for k in ky])
    tgt = interp_ctrl(ys.astype(float), ctrl)
    # blend in/out at the ends
    t = np.ones(len(ys))
    if ramp:
        t[:ramp] = np.linspace(0, 1, ramp + 1)[1:]; t[-ramp:] = np.linspace(1, 0, ramp + 1)[:-1]
    tgt = cur * (1 - t) + tgt * t
    d = tgt - cur
    wdt = smooth1d(wid, 5) if width is None else (np.full(len(ys), width) if np.isscalar(width) else np.asarray(width))
    out = img.copy()
    X = np.arange(W, dtype=np.float32)[None, :].repeat(len(ys), 0)
    rel = (X - tgt[:, None]) * skin_side          # >0 into the body
    wx = np.clip(1 - (rel - wdt[:, None] / 2 - 10) / falloff, 0, 1)
    wx = wx * wx * (3 - 2 * wx)
    wx[rel < 0] = 1
    mapx = (X - d[:, None] * wx).astype(np.float32)
    mapy = np.repeat(ys[:, None].astype(np.float32), W, 1)
    warped = cv2.remap(img, mapx, mapy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    band = (rel > -wdt[:, None] / 2 - 12) & (rel < wdt[:, None] / 2 + 10 + falloff)
    seg = out[y0:y1]
    seg[band] = warped[band]
    # background side beyond the line: flat bg
    bgm = (rel < -wdt[:, None] / 2 - 0.0) & (rel > -wdt[:, None] / 2 - 12)
    seg[bgm] = bgc
    # under-colour inside the line footprint: sample just inside
    for i in range(len(ys)):
        e = tgt[i] + skin_side * (wdt[i] / 2 + 1.5)
        xi = int(round(e))
        col = seg[i, xi].copy()
        if skin_side > 0:
            lo, hi = int(np.floor(tgt[i])), xi
        else:
            lo, hi = xi + 1, int(np.ceil(tgt[i])) + 1
        seg[i, lo:hi] = col
        lo2, hi2 = (int(np.floor(tgt[i] - wdt[i] / 2 - 1)), int(np.ceil(tgt[i]))) if skin_side > 0 else (int(np.floor(tgt[i])), int(np.ceil(tgt[i] + wdt[i] / 2 + 2)))
        seg[i, lo2:hi2][((np.arange(lo2, hi2) - tgt[i]) * skin_side) < 0] = bgc
    if rim is not None:
        w0, w1, cols = rim
        rw = np.linspace(w0, w1, len(ys)) if np.isscalar(w0) else np.asarray(w0)
        l0, mid, l1 = [np.array(c, np.float32) for c in cols]
        ss = 8
        for i in range(len(ys)):
            e = tgt[i] + skin_side * wdt[i] / 2
            rng = range(int(min(e, e + skin_side * rw[i])) - 2, int(max(e, e + skin_side * rw[i])) + 3)
            for x in rng:
                sub = x + (np.arange(ss) + 0.5) / ss
                dd = (sub - e) * skin_side
                inb = (dd >= -0.5) & (dd < rw[i])
                if not inb.any(): continue
                cc = np.where((dd < 1.0)[:, None], l0, np.where((dd > rw[i] - 1.3)[:, None], l1, mid))
                a = inb.mean() * t[i]
                seg[i, x] = seg[i, x] * (1 - a) + cc[inb].mean(0) * a
    # crisp ink: 2-D brush along the target polyline
    out[y0:y1] = seg
    step = 3
    idx = list(range(0, len(ys), step));
    if idx[-1] != len(ys) - 1: idx.append(len(ys) - 1)
    pts = [(tgt[i] + 0.5, y0 + i + 0.5) for i in idx]
    wv = wdt[idx]
    tt = np.linspace(0, 1, len(idx))
    cov = stroke_cov((H, W), pts, lambda u: np.interp(u, tt, wv), n=12)
    cov = cv2.GaussianBlur(cov, (0, 0), soft) if soft else cov
    cov[:y0] = 0; cov[y1:] = 0
    out = out * (1 - cov[..., None]) + ink * cov[..., None]
    # cross-fade with the original over the ramps (centres coincide there)
    for i in range(len(ys)):
        if t[i] < 1:
            tb = t[i] ** 0.7
            out[y0 + i] = img[y0 + i] * (1 - tb) + out[y0 + i] * tb
    return out, cur, tgt, wdt


RIM_COLS = ((190, 209, 220), (175, 184, 197), (196, 214, 225))


def rim_render(img, y0, y1, xa, xb, pick, skin_side, rw, cols=RIM_COLS, wclear=None, ramp=6, thr=100, sm=2.0):
    """re-render the blue-grey rim band inside an outline. rw: width (scalar, (w0,w1) or per-row array)."""
    out = img.copy()
    m = measure_line(img, y0, y1, xa, xb, pick, thr)
    ys = np.arange(y0, y1); ky = sorted(m)
    c = np.interp(ys, ky, [m[k][0] for k in ky]); w = np.interp(ys, ky, [m[k][1] for k in ky])
    e = smooth1d(c, sm) + skin_side * smooth1d(w, 4) / 2 + 0.5   # continuous coord of the ink's inner edge
    if np.isscalar(rw): rw = np.full(len(ys), float(rw))
    elif len(rw) == 2: rw = np.linspace(rw[0], rw[1], len(ys))
    wcl = (rw + 3) if wclear is None else np.full(len(ys), float(wclear))
    l0, mid, l1 = [np.array(q, np.float32) for q in cols]
    t = np.ones(len(ys))
    if ramp: t[:ramp] = np.linspace(0, 1, ramp + 1)[1:]; t[-ramp:] = np.linspace(1, 0, ramp + 1)[:-1]
    ss = 8
    for i, y in enumerate(ys):
        # clear old band: per-row fill with the skin colour a little further in
        xs_all = np.arange(out.shape[1]) + 0.5
        rel = (xs_all - e[i]) * skin_side
        clr = (rel > -0.5) & (rel < wcl[i])
        if not clr.any(): continue
        far = (rel >= wcl[i]) & (rel < wcl[i] + 3)
        skin = img[y, far].mean(0) if far.any() else img[y, clr].mean(0)
        row = out[y].copy()
        row[clr] = skin
        lo = int(min(e[i], e[i] + skin_side * rw[i])) - 1; hi = int(max(e[i], e[i] + skin_side * rw[i])) + 2
        for x in range(lo, hi):
            sub = x + (np.arange(ss) + 0.5) / ss
            dd = (sub - e[i]) * skin_side
            inb = (dd >= 0) & (dd < rw[i])
            if not inb.any(): continue
            cc = np.where((dd < 1.0)[:, None], l0, np.where((dd > rw[i] - 1.2)[:, None], l1, mid))
            a = inb.mean()
            row[x] = row[x] * (1 - a) + cc[inb].mean(0) * a
        # put the ink's own anti-aliased inner edge back on top
        g0 = img[y].mean(1)
        ai = np.clip((150 - g0) / 130.0, 0, 1)
        near = (rel > -1.5) & (rel < 2.5)
        row[near] = row[near] * (1 - ai[near, None]) + INK * ai[near, None]
        out[y] = img[y] * (1 - t[i]) + row * t[i]
    return out


def despeck(img, box, thr=6.0, k=9, protect=None, line_thr=110, line_grow=2, only=None, grow=1):
    """erase small deviations from the local median inside box (not touching protected/ink pixels)."""
    x0, y0, x1, y1 = box
    out = img.copy()
    sub = img[y0:y1, x0:x1]
    med = np.stack([cv2.medianBlur(np.clip(sub[..., c], 0, 255).astype(np.uint8), k).astype(np.float32) for c in range(3)], -1)
    dev = np.abs(sub - med).max(2)
    g = sub.mean(2)
    ink = dil(g < line_thr, line_grow)
    cand = (dev > thr) & ~ink
    if protect is not None: cand &= ~protect[y0:y1, x0:x1]
    if only == 'dark': cand &= (g < med.mean(2))
    if only == 'light': cand &= (g > med.mean(2))
    m = np.zeros(img.shape[:2], bool); m[y0:y1, x0:x1] = cand
    valid = np.ones(img.shape[:2], bool); valid[y0:y1, x0:x1] = ~dil(cand, grow) & ~ink
    out = erase(out, m, grow=grow, valid=valid, feather=0.7)
    return out, m


def curve_field(pts, box, ss=4, n=20):
    """for supersamples in box: signed distance to the open curve (positive on the left of travel direction
    in image coords, i.e. cross(d, p - a) > 0), and the arclength fraction of the nearest point."""
    Cv = catmull(pts, n)
    seg = np.diff(Cv, axis=0); sl = np.hypot(seg[:, 0], seg[:, 1]); cum = np.concatenate([[0], np.cumsum(sl)]); Lt = max(cum[-1], 1e-6)
    x0, y0, x1, y1 = box
    xs = (np.arange((x1 - x0) * ss) + 0.5) / ss + x0; ys = (np.arange((y1 - y0) * ss) + 0.5) / ss + y0
    X, Y = np.meshgrid(xs, ys)
    best = np.full(X.shape, 1e9, np.float32); tpar = np.zeros(X.shape, np.float32); sgn = np.ones(X.shape, np.float32)
    for i in range(len(Cv) - 1):
        p, q = Cv[i], Cv[i + 1]; d = q - p; L2 = max(d @ d, 1e-9)
        u = np.clip(((X - p[0]) * d[0] + (Y - p[1]) * d[1]) / L2, 0, 1)
        px = p[0] + u * d[0]; py = p[1] + u * d[1]
        dist = np.hypot(X - px, Y - py)
        upd = dist < best
        best = np.where(upd, dist, best)
        tpar = np.where(upd, (cum[i] + u * sl[i]) / Lt, tpar)
        cr = d[0] * (Y - p[1]) - d[1] * (X - p[0])
        sgn = np.where(upd, np.where(cr >= 0, 1.0, -1.0), sgn)
    return best * sgn, tpar, Lt


def edge_render(img, pts, skin_sign, wfun, rwfun, box, region, skin_img=None, bg=None, rim_cols=None,
                warm=(198, 168, 158), warm_w=1.2, ss=4, ink=INK, soft=0.0, ink_only=False):
    """repaint pixels of `region` inside box from a vector description of an outline:
    ink stroke along pts (width wfun(t)), a rim band of width rwfun(t) on the skin side (sign skin_sign of the
    signed distance), skin beyond (from skin_img), background on the other side."""
    x0, y0, x1, y1 = box
    sd, tp, Lt = curve_field(pts, box, ss)
    sd = sd * skin_sign
    w = wfun(tp); rw = rwfun(tp)
    hw = w / 2
    bgc = BG if bg is None else np.array(bg, np.float32)
    rc = [np.array(c, np.float32) for c in (rim_cols or RIM_COLS)]
    sk = img if skin_img is None else skin_img
    # per-sample colours
    hh, ww_ = (y1 - y0) * ss, (x1 - x0) * ss
    skin_up = np.repeat(np.repeat(sk[y0:y1, x0:x1], ss, 0), ss, 1)
    base_up = np.repeat(np.repeat(img[y0:y1, x0:x1], ss, 0), ss, 1)
    col = np.empty((hh, ww_, 3), np.float32)
    isink = np.abs(sd) <= hw
    depth = sd - hw
    inrim = (depth > 0) & (depth < rw)
    inwarm = (depth >= rw) & (depth < rw + warm_w)
    beyond = depth >= rw + warm_w
    outside = sd < -hw
    if ink_only:
        col[:] = base_up
    else:
        col[outside] = bgc
        col[beyond] = skin_up[beyond]
        rimcol = np.where((depth < 1.0)[..., None], rc[0], np.where((depth > rw - 1.2)[..., None], rc[2], rc[1]))
        col[inrim] = rimcol[inrim]
        wc = np.array(warm, np.float32)
        col[inwarm] = 0.5 * wc + 0.5 * skin_up[inwarm]
    col[isink] = ink
    pix = col.reshape(y1 - y0, ss, x1 - x0, ss, 3).mean((1, 3))
    if soft:
        pix = cv2.GaussianBlur(pix, (0, 0), soft)
    out = img.copy()
    reg = region[y0:y1, x0:x1].astype(np.float32)
    out[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - reg[..., None]) + pix * reg[..., None]
    return out, sd.reshape(y1 - y0, ss, x1 - x0, ss).mean((1, 3)), tp.reshape(y1 - y0, ss, x1 - x0, ss).mean((1, 3))


def vector_edge(C, mm_box, pick, ctrl, skin_sign_x, wprof, rwprof, y0, y1, box, rim_cols=None, protect=None,
                ramp=14, extra=4.0, outer=7.0, soft=0.35, deep_w=10, skin_ok=None, warm_w=1.2, warm=(198, 168, 158)):
    """Vector redraw of a near-vertical contour segment between y0 and y1.
    ctrl: [(y, x or None)] centres (None = measured). skin_sign_x: +1 if skin at larger x.
    wprof/rwprof: [(y, w)] ink width / rim width profiles."""
    H, W = C.shape[:2]
    xa, xb = mm_box
    mm = measure_line(C, y0 - 6, y1 + 6, xa, xb, pick)
    ctrl = [(y, x if x is not None else np.mean([mm[k][0] for k in mm if abs(k - y) <= 2])) for y, x in ctrl]
    pts = [(x + 0.5, y + 0.5) for y, x in ctrl]
    ys_ = np.array([p[1] for p in pts]); tmin, tmax = ys_.min(), ys_.max()
    yf = lambda f: tmin + f * (tmax - tmin)
    wy, wv = zip(*wprof); ry, rv = zip(*rwprof)
    wfun = lambda f: np.interp(yf(f), wy, wv)
    rwfun = lambda f: np.interp(yf(f), ry, rv)
    # sign: curve goes downward; skin at +x has negative cross -> skin_sign = -skin_sign_x
    ssg = -skin_sign_x
    sd1, tp1, _ = curve_field(pts, box, ss=1)
    sd1 = sd1 * ssg
    SD = np.full((H, W), -99.0, np.float32); SD[box[1]:box[3], box[0]:box[2]] = sd1
    TP = np.zeros((H, W), np.float32); TP[box[1]:box[3], box[0]:box[2]] = tp1
    lim = wfun(TP) / 2 + rwfun(TP) + extra
    zone = (SD > -outer) & (SD < lim)
    zone[:y0] = False; zone[y1:] = False
    g = L(C); R, G, B = C[..., 0], C[..., 1], C[..., 2]
    gr = G / np.maximum(R, 1)
    skin = (R > 140) & (gr > 0.45) & (gr < 0.8) & (R - B > 40) if skin_ok is None else skin_ok
    deep = (SD >= lim) & (SD < lim + deep_w) & skin
    if protect is not None: deep &= ~protect
    skin_img = nc_fill(C, zone | ~deep, valid=deep)
    reg = zone.astype(np.float32)
    if protect is not None: reg *= ~protect
    yy = np.arange(H)[:, None]
    reg *= np.clip(np.minimum(yy - y0, y1 - yy) / float(ramp), 0, 1)
    out, _, _ = edge_render(C, pts, ssg, wfun, rwfun, box, reg, skin_img=skin_img, rim_cols=rim_cols, soft=soft,
                            warm_w=warm_w, warm=warm)
    return out, pts


def remove_hseam(img, yc, x0, x1, half=5, win=48, step=12, ok=None, k=4):
    """remove a faint horizontal seam line/step around row yc between x0 and x1.
    Per-row offset (relative to rows yc±(half+k)) estimated by local medians over smooth pixels and subtracted."""
    out = img.copy()
    g = L(img)
    smooth = np.ones(g.shape, bool) if ok is None else ok.copy()
    smooth &= ~dil(g < 90, 3)
    ya, yb = yc - half, yc + half + 1
    # reference: linear interpolation between the rows just outside the band
    top = img[ya - 1]; bot = img[yb]
    corr = np.zeros((yb - ya, img.shape[1], 3), np.float32); wsum = np.zeros((yb - ya, img.shape[1], 1), np.float32)
    for cx in range(x0, x1, step):
        a, b = max(cx - win // 2, x0), min(cx + win // 2, x1)
        for i, y in enumerate(range(ya, yb)):
            t = (y - (ya - 1)) / float(yb - (ya - 1))
            ref = top[a:b] * (1 - t) + bot[a:b] * t
            sm = smooth[y, a:b] & smooth[ya - 1, a:b] & smooth[yb, a:b]
            if sm.sum() < 8: continue
            d = np.median((img[y, a:b] - ref)[sm], axis=0)
            corr[i, a:b] += d; wsum[i, a:b] += 1
    corr /= np.maximum(wsum, 1)
    # only remove the part of the deviation that is common (the seam); smooth corr horizontally
    corr = cv2.GaussianBlur(corr, (0, 0), sigmaX=8, sigmaY=0.01)
    m = smooth[ya:yb, :, None].astype(np.float32)
    out[ya:yb] = img[ya:yb] - corr * m
    return out


def soften_hseam(img, yc, x0, x1, half=6, sig=2.6, amax=5.0, ok=None):
    """blend rows yc±half toward a vertical blur where the change is small (removes faint horizontal seams only)."""
    out = img.copy()
    ya, yb = yc - half - 8, yc + half + 9
    seg = img[ya:yb, x0:x1]
    bl = cv2.GaussianBlur(seg, (1, 0), sigmaX=0.01, sigmaY=sig) if False else cv2.GaussianBlur(seg, (0, 0), sigmaX=0.01, sigmaY=sig)
    d = bl - seg
    dm = np.abs(d).max(2)
    w = np.clip(1 - dm / amax, 0, 1)
    rows = np.arange(ya, yb)
    rw = np.clip(1 - (np.abs(rows - yc) - half) / 3.0, 0, 1)[:, None]
    w = w * rw
    if ok is not None: w = w * ok[ya:yb, x0:x1]
    g = seg.mean(2)
    w = w * ~dil(g < 90, 2)
    out[ya:yb, x0:x1] = seg + d * w[..., None]
    return out


def soften_vseam(img, xc, y0, y1, half=4, sig=2.6, amax=6.0, ok=None):
    T = np.ascontiguousarray(img.transpose(1, 0, 2))
    okT = None if ok is None else np.ascontiguousarray(ok.T)
    o = soften_hseam(T, xc, y0, y1, half=half, sig=sig, amax=amax, ok=okT)
    return np.ascontiguousarray(o.transpose(1, 0, 2))


def reedge(img, pts, box, r=4.0, soft=0.7, src_w=6.0, protect=None, validA=None, validB=None, ss=4, ramp_t=0.0):
    """Rebuild a colour boundary along curve pts as one clean anti-aliased edge.
    Pixels with |signed distance| < r are repainted: side A (sd>0) from pixels with sd in [r, r+src_w],
    side B from sd in [-r-src_w, -r] (normalized-convolution fill). Returns (out, SD)."""
    H, W = img.shape[:2]
    x0, y0, x1, y1 = box
    sd, tp, _ = curve_field(pts, box, ss=1)
    SD = np.full((H, W), 99.0, np.float32); SD[y0:y1, x0:x1] = sd
    TP = np.full((H, W), -1.0, np.float32); TP[y0:y1, x0:x1] = tp
    inside_t = (TP > ramp_t) & (TP < 1 - ramp_t) if ramp_t > 0 else (TP >= 0)
    zone = (np.abs(SD) < r) & (TP >= 0)
    if protect is not None: zone &= ~protect
    sA = (SD >= r) & (SD < r + src_w)
    sB = (SD <= -r) & (SD > -r - src_w)
    if validA is not None: sA &= validA
    if validB is not None: sB &= validB
    if protect is not None: sA &= ~protect; sB &= ~protect
    fa = nc_fill(img, ~sA, valid=sA)
    fb = nc_fill(img, ~sB, valid=sB)
    # anti-aliased coverage of side A from supersampled signed distance
    sdu, _, _ = curve_field(pts, box, ss=ss)
    covA = np.clip(0.5 + sdu / (2 * soft), 0, 1) if soft > 0 else (sdu > 0).astype(np.float32)
    covA = covA.reshape(y1 - y0, ss, x1 - x0, ss).mean((1, 3))
    CA = np.zeros((H, W), np.float32); CA[y0:y1, x0:x1] = covA
    new = fa * CA[..., None] + fb * (1 - CA[..., None])
    out = img.copy()
    # feather the zone border and the curve ends
    wz = np.clip((r - np.abs(SD)) / 1.5, 0, 1) * zone
    if ramp_t > 0:
        wz *= np.clip(np.minimum(TP, 1 - TP) / ramp_t, 0, 1)
    out = img * (1 - wz[..., None]) + new * wz[..., None]
    return out, SD


def masked_blur(img, mask, sig, feather=1.0):
    """blur img inside mask using only mask pixels (normalized convolution), feathered."""
    m = mask.astype(np.float32)
    num = cv2.GaussianBlur(img * m[..., None], (0, 0), sig)
    den = cv2.GaussianBlur(m, (0, 0), sig)
    bl = num / np.maximum(den, 1e-6)[..., None]
    a = cv2.GaussianBlur(m, (0, 0), feather) * m if feather else m
    return img * (1 - a[..., None]) + bl * a[..., None]
