"""Artist C geometry helpers: target paths, masks, stroke renderer. Front px, v14 frame."""
import json, os
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
CHEST = os.path.abspath(os.path.join(HERE, '..'))
ROOT = os.path.abspath(os.path.join(CHEST, '..', '..'))
F14 = os.path.join(ROOT, 'fix14')
T = json.load(open(os.path.join(CHEST, 'measure', 'target.json')))
W, H = 1696, 2528
AX = 800.0


def load(p):
    return np.asarray(Image.open(p).convert('RGB')).astype(np.float64)


def v14(kind, view='front'):
    return load(os.path.join(F14, view, '%s_v14.png' % kind))


def allowed():
    return np.asarray(Image.open(os.path.join(CHEST, 'measure', 'allowed_mask.png')).convert('L')) > 127


def mirror(pts):
    return [(2 * AX - x, y) for x, y in pts]


def P(key, side='left'):
    d = T[side]
    for k in key.split('.'):
        d = d[k]
    return [tuple(p) for p in d]


def curve_fn(key):
    pts = np.array(T[key[0]][key[1]])
    return lambda x: np.interp(x, pts[:, 0], pts[:, 1])


hem_top = curve_fn(('hem', 'top_edge'))
hem_bot = curve_fn(('hem', 'bottom_edge'))
tan_line = curve_fn(('strip', 'lower_edge'))


def poly_mask(pts, ss=4):
    im = Image.new('L', (W * 1, H * 1), 0)
    ImageDraw.Draw(im).polygon([(x, y) for x, y in pts], fill=255)
    return np.asarray(im) > 127


def poly_cov(pts, box, ss=8):
    """anti-aliased coverage of a polygon inside box (x0,y0,x1,y1)."""
    x0, y0, x1, y1 = box
    im = Image.new('L', ((x1 - x0) * ss, (y1 - y0) * ss), 0)
    ImageDraw.Draw(im).polygon([((x - x0) * ss, (y - y0) * ss) for x, y in pts], fill=255)
    a = np.asarray(im).astype(np.float64) / 255.0
    return a.reshape(y1 - y0, ss, x1 - x0, ss).mean((1, 3))


def resample(pts, step=0.5):
    p = np.array(pts, float)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    s = np.arange(0, d[-1] + 1e-9, step)
    return np.c_[np.interp(s, d, p[:, 0]), np.interp(s, d, p[:, 1])], s, d


def stroke_cov(pts, widths, box, ss=8, smooth=0.0):
    """Variable-width stroke coverage (full width per point) inside box, supersampled.
    Round caps. Returns float coverage in [0,1] of shape (y1-y0, x1-x0)."""
    x0, y0, x1, y1 = box
    p = np.array(pts, float)
    w = np.array(widths, float)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    s = np.arange(0, d[-1] + 1e-9, 0.25)
    q = np.c_[np.interp(s, d, p[:, 0]), np.interp(s, d, p[:, 1])]
    hw = np.interp(s, d, w) / 2.0
    hh, ww = (y1 - y0) * ss, (x1 - x0) * ss
    yy, xx = np.mgrid[0:hh, 0:ww]
    X = x0 + (xx + 0.5) / ss
    Y = y0 + (yy + 0.5) / ss
    best = np.full(X.shape, -1e9)
    # distance field via chunks of disks (union of disks = stroke with round caps)
    for i in range(len(q)):
        r = hw[i]
        cx, cy = q[i]
        jx0 = int(max(0, (cx - r - 1 - x0) * ss)); jx1 = int(min(ww, (cx + r + 1 - x0) * ss) + 1)
        jy0 = int(max(0, (cy - r - 1 - y0) * ss)); jy1 = int(min(hh, (cy + r + 1 - y0) * ss) + 1)
        if jx1 <= jx0 or jy1 <= jy0:
            continue
        sub = r - np.hypot(X[jy0:jy1, jx0:jx1] - cx, Y[jy0:jy1, jx0:jx1] - cy)
        best[jy0:jy1, jx0:jx1] = np.maximum(best[jy0:jy1, jx0:jx1], sub)
    cov = (best >= 0).astype(np.float64)
    cov = cov.reshape(y1 - y0, ss, x1 - x0, ss).mean((1, 3))
    if smooth > 0:
        cov = ndi.gaussian_filter(cov, smooth)
    return cov


def smooth_path(pts, w, sigma=5.0, step=0.5):
    """resample by arc length and gaussian-smooth (endpoints pinned); widths follow."""
    p = np.array(pts, float); w = np.array(w, float)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    s = np.arange(0, d[-1] + 1e-9, step)
    q = np.c_[np.interp(s, d, p[:, 0]), np.interp(s, d, p[:, 1])]
    ws = np.interp(s, d, w)
    k = sigma / step
    qs = np.c_[ndi.gaussian_filter1d(q[:, 0], k, mode='nearest'), ndi.gaussian_filter1d(q[:, 1], k, mode='nearest')]
    # pin the ends: blend back to the raw path over 3 sigma
    n = len(s); r = np.minimum(np.arange(n), np.arange(n)[::-1]) * step
    a = np.clip(r / (3 * sigma), 0, 1)[:, None]
    qs = q * (1 - a) + qs * a
    return [tuple(v) for v in qs], list(ws)


def side_paths(side, smooth=True):
    """lower contour ink points and widths for a side."""
    pts = P('lower_contour_ink.points', 'left')
    w = T['left']['lower_contour_ink']['core_width_px']
    if smooth:
        pts, w = smooth_path(pts, w)
        # start on the tip of the existing junction hook (outside the mask) and follow the old
        # line for its first 20 px, so the stroke continues the hook instead of forking from it
        p = np.array(pts); wa = np.array(w)
        k = int(np.argmin(np.abs(p[:, 1] - 586.0) + (p[:, 0] > 700) * 1e3))
        head = [(647.4, 558.8), (649.2, 561.4), (650.8, 564.6), (652.2, 568.2), (653.3, 572.0),
                (654.0, 576.0), (654.4, 580.0), (654.6, 583.5)]
        hw = list(np.linspace(2.1, wa[k], len(head) + 1)[:-1])
        pts, w = smooth_path(head + [tuple(v) for v in p[k:]], hw + list(wa[k:]), sigma=1.5)
    if side == 'right':
        pts = mirror(pts)
    return pts, w


def mound_poly(side):
    pts = P('outline_closed', 'left')
    return mirror(pts) if side == 'right' else pts


def save(a, p):
    Image.fromarray(np.clip(np.round(a), 0, 255).astype(np.uint8)).save(p)


def hexc(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)
