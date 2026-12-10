import numpy as np
from util import *
from PIL import Image
rng = np.random.default_rng(7)
BGPATCH = None
def bg_noise(img, h, w):
    global BGPATCH
    if BGPATCH is None:
        BGPATCH = img[800:1000, 1250:1400].reshape(-1, 3).copy()
    idx = rng.integers(0, len(BGPATCH), size=h * w)
    return BGPATCH[idx].reshape(h, w, 3)

def find_run(L, y, c, side, thr=95, win=5):
    """find dark ink run near predicted centre c on row y; return (a, b) inclusive"""
    xs = range(int(round(c)) - win, int(round(c)) + win + 1)
    cand = [x for x in xs if L[y, x] < thr]
    if not cand:
        return None
    x = min(cand, key=lambda v: abs(v - c))
    a = x
    while L[y, a - 1] < thr: a -= 1
    b = x
    while L[y, b + 1] < thr: b += 1
    return a, b

def gap_mask(img, y0, y1, lc, rc, thr=95, lclip=None, rclip=None):
    """mask of pixels strictly between left ink run (centre lc(y)) and right ink run (centre rc(y));
       returns mask, dict y->(lb, ra) where lb = last ink px of left run, ra = first ink px of right run"""
    L = lum(img)
    H, W = L.shape
    m = np.zeros((H, W), bool); info = {}
    for y in range(y0, y1 + 1):
        l = find_run(L, y, lc(y), 'L', thr)
        r = find_run(L, y, rc(y), 'R', thr)
        lb = l[1] if l else int(round(lc(y) + 2))
        ra = r[0] if r else int(round(rc(y) - 2))
        if lclip is not None: lb = min(lb, int(round(lc(y))) + lclip)
        if rclip is not None: ra = max(ra, int(round(rc(y))) - rclip)
        if ra - lb > 1:
            m[y, lb + 1:ra] = True
        info[y] = (lb, ra)
    return m, info

def unmix_edge(img, orig, y, x, xin, bgc):
    """pixel x is an AA edge between ink (dark) and the gap; xin = a gap pixel 2px further in (orig colour)"""
    p = orig[y, x]; h = orig[y, xin]
    lp, lh = lum(p), lum(h)
    li = 20.0
    al = np.clip((lh - lp) / max(lh - li, 1), 0, 1)
    ink = hexc('140B0E')
    return ink * al + bgc * (1 - al)

def interp_fn(ys, xs):
    ys = np.asarray(ys, float); xs = np.asarray(xs, float)
    return lambda y: float(np.interp(y, ys, xs))

def ink_centres(orig, cfun, ys, half=2.5):
    L = lum(orig)
    out = []
    for y in ys:
        c = cfun(y)
        xs = np.arange(int(np.floor(c - half - 1)), int(np.ceil(c + half + 1)) + 1)
        w = np.clip(170 - L[y, xs], 0, None)
        w = w * (np.abs(xs - c) <= half + 0.5)
        out.append((w * xs).sum() / max(w.sum(), 1e-6))
    out = np.array(out)
    k = np.ones(5) / 5
    pad = np.pad(out, 2, mode='edge')
    return np.convolve(pad, k, mode='valid')

def redraw_half(img, orig, cfun, y0, y1, side, width, ink, clear=8, clearmask=None):
    """clear the gap side of a contour (side=+1: gap is to the right; -1: to the left) and redraw that half"""
    ys = np.arange(y0 - 4, y1 + 5)
    cs = ink_centres(orig, cfun, ys)
    cmap = dict(zip(ys, cs))
    for y in range(y0, y1 + 1):
        c = cmap[y]
        if side > 0:
            xr = range(int(np.ceil(c + 1.0)), int(c) + clear)
        else:
            xr = range(int(c) - clear, int(np.floor(c - 1.0)))
        for x in xr:
            if clearmask is None or clearmask[y, x]:
                img[y, x] = bg_noise(img, 1, 1)[0, 0]
    x0 = int(min(cs)) - 8; x1 = int(max(cs)) + 9
    cv = Canvas(x0, y0 - 6, x1, y1 + 7)
    cv.stroke([(c, y) for y, c in zip(ys, cs)][::2], [width] * len(ys[::2]), n=4)
    aa = cv.alpha_box()
    xx = np.arange(cv.x0, cv.x1)[None, :]; yy = np.arange(cv.y0, cv.y1)[:, None]
    cc = np.interp(yy, ys, cs)
    sel = ((xx - cc) * side > 0) & (yy >= y0) & (yy <= y1)
    if clearmask is not None:
        sel &= clearmask[cv.y0:cv.y1, cv.x0:cv.x1] | (np.abs(xx - cc) < width / 2 + 0.6)
    comp(img, cv, ink, alpha=np.where(sel, aa, 0))

def unmix_contour_edges(img, orig, info, acut, cv, y0, y1):
    """re-composite partially-inked edge pixels of the body contours over the new background"""
    ink = hexc('140B0E'); li = lum(ink)
    Lo = lum(orig)
    for y in range(y0, y1 + 1):
        lb, ra = info[y]
        for (x, step) in [(lb, 1), (lb + 1, 1), (ra, -1), (ra - 1, -1)]:
            ax = x - cv.x0; ay = y - cv.y0
            # only where the neighbouring gap pixel was cut to background
            nx = x + step if (x == lb or x == ra) else x
            if not (0 <= ay < acut.shape[0] and 0 <= nx - cv.x0 < acut.shape[1]): continue
            if acut[ay, nx - cv.x0] < 0.5 and acut[ay, ax] < 0.5: continue
            lp = Lo[y, x]
            if lp < 40 or lp > 185: continue
            # hair colour: first gap pixel further in with L>120 in the original
            hx = x + step
            while abs(hx - x) < 6 and Lo[y, hx] < 120: hx += step
            lh = Lo[y, hx]
            al = np.clip((lh - lp) / max(lh - li, 1), 0, 1)
            bgc = np.array([201.3, 201.3, 201.3], np.float32)
            img[y, x] = ink * al + bgc * (1 - al)
