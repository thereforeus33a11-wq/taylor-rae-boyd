#!/usr/bin/env python3
"""f17lib.py - shared helpers for the face17 toolkit (front head, v15face design at v14 quality).

Coordinates: image pixels of the 1696x2528 front images, x right, y down, pixel centres at integers.
L = image-left (her right), R = image-right (her left).
"""
import json
import math
import os

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))
F17 = os.path.abspath(os.path.join(HERE, '..'))                 # .../fix16/face17
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))    # .../taylor
V14 = {'clothed': os.path.join(ROOT, 'fix14/front/clothed_v14.png'),
       'bare': os.path.join(ROOT, 'fix14/front/bare_v14.png')}
V15 = {('r1', 'clothed'): os.path.join(ROOT, 'fix15/front_face/clothed_v15face.png'),
       ('r1', 'bare'): os.path.join(ROOT, 'fix15/front_face/bare_v15face.png'),
       ('r2', 'clothed'): os.path.join(ROOT, 'fix15/front_face/clothed_v15face_r2.png'),
       ('r2', 'bare'): os.path.join(ROOT, 'fix15/front_face/bare_v15face_r2.png')}
ALLOWED = os.path.join(ROOT, 'fix16/front/measure/allowed_mask.png')
HEAD_BOX = (560, 0, 1042, 490)      # x0, y0, x1, y1 (exclusive): every head pixel of v14, r1, r2
AXIS_X = 800.0
# v14 ink, measured by the outline job (front clothed / bare core RGB)
V14_INK = (6.0, 4.0, 4.0)
LUMA_W = np.array([0.299, 0.587, 0.114])


# ------------------------------------------------------------------ io
def load_rgb(p):
    return np.asarray(Image.open(p).convert('RGB')).astype(np.float64)


def save_rgb(p, a):
    os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)
    Image.fromarray(np.clip(np.rint(a), 0, 255).astype(np.uint8)).save(p)


def load_mask(p, shape=None):
    m = np.asarray(Image.open(p).convert('L')) > 127
    if shape is not None and m.shape != tuple(shape[:2]):
        raise ValueError('mask size %s != %s' % (m.shape, shape[:2]))
    return m


def save_mask(p, m):
    os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)
    Image.fromarray((np.asarray(m) > 0).astype(np.uint8) * 255).save(p)


def save_gray16(p, v, vmax=1.0):
    os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)
    Image.fromarray(np.clip(np.rint(np.asarray(v) / vmax * 65535), 0, 65535).astype(np.uint16)).save(p)


def load_gray16(p, vmax=1.0):
    a = np.asarray(Image.open(p)).astype(np.float64)
    return a / (65535.0 if a.max() > 255 else 255.0) * vmax


def jdump(p, obj):
    os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)

    def conv(o):
        if isinstance(o, np.ndarray):
            return o.tolist()
        if isinstance(o, (np.floating,)):
            return float(o)
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, (np.bool_,)):
            return bool(o)
        raise TypeError(type(o))
    with open(p, 'w') as f:
        json.dump(obj, f, indent=1, default=conv)


def jload(p):
    with open(p) as f:
        return json.load(f)


# ------------------------------------------------------------- colour
def luma(rgb):
    return rgb[..., 0] * 0.299 + rgb[..., 1] * 0.587 + rgb[..., 2] * 0.114


def hsv(rgb):
    """H in degrees 0-360, S and V 0-1 (float, no 8-bit hue quantisation)."""
    r, g, b = rgb[..., 0] / 255.0, rgb[..., 1] / 255.0, rgb[..., 2] / 255.0
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    d = mx - mn
    h = np.zeros_like(mx)
    nz = d > 1e-9
    rr = nz & (mx == r)
    gg = nz & (mx == g) & ~rr
    bb = nz & ~rr & ~gg
    h[rr] = ((g - b)[rr] / d[rr]) % 6
    h[gg] = (b - r)[gg] / d[gg] + 2
    h[bb] = (r - g)[bb] / d[bb] + 4
    h = h * 60.0
    s = np.where(mx > 1e-9, d / np.maximum(mx, 1e-9), 0)
    return h, s, mx


def rgb2lab(rgb):
    from skimage.color import rgb2lab as _r2l
    return _r2l(np.clip(rgb, 0, 255) / 255.0)


def lab2rgb(lab):
    from skimage.color import lab2rgb as _l2r
    return _l2r(lab) * 255.0


# ------------------------------------------------------------- ink
def fill_level(Y, r=4):
    """Local fill luma with dark thin lines removed: grey closing with a disc of radius r."""
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    return cv2.morphologyEx(Y.astype(np.float32), cv2.MORPH_CLOSE, k).astype(np.float64)


def ink_coverage(rgb, r=4, ink_level=12.0):
    """Estimated ink coverage 0..1 per pixel: (fill - Y) / (fill - ink)."""
    Y = luma(rgb)
    F = fill_level(Y, r)
    c = (F - Y) / np.maximum(F - ink_level, 20.0)
    return np.clip(c, 0, 1), Y, F


# ----------------------------------------------------- skeleton tracing
def trace_paths(sk):
    """Split a skeleton into simple paths (n,2 x,y) between end points and junctions
    (adapted from fix16/defs/tools/deflib.py)."""
    sk = sk.astype(bool).copy()
    H, W = sk.shape
    nb = ndi.convolve(sk.astype(np.uint8), np.ones((3, 3), np.uint8), mode='constant') - sk
    deg = np.where(sk, nb, 0)
    node = sk & (deg != 2)
    visited = np.zeros_like(sk)
    offs = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
    paths = []

    def nbrs(y, x):
        for dy, dx in offs:
            yy, xx = y + dy, x + dx
            if 0 <= yy < H and 0 <= xx < W and sk[yy, xx]:
                yield yy, xx
    ys, xs = np.nonzero(node)
    for y0, x0 in zip(ys, xs):
        for y1, x1 in nbrs(y0, x0):
            if visited[y1, x1] and not node[y1, x1]:
                continue
            path = [(x0, y0)]
            py, px = y0, x0
            cy, cx = y1, x1
            while True:
                path.append((cx, cy))
                if node[cy, cx]:
                    break
                visited[cy, cx] = True
                nxt = None
                for yy, xx in nbrs(cy, cx):
                    if (yy, xx) != (py, px) and not (visited[yy, xx] and not node[yy, xx]):
                        if nxt is None or (abs(yy - cy) + abs(xx - cx) == 1):
                            nxt = (yy, xx)
                if nxt is None:
                    break
                py, px = cy, cx
                cy, cx = nxt
            if len(path) >= 2:
                key = (min(path[0], path[-1]), max(path[0], path[-1]), len(path))
                paths.append(dict(path=np.array(path, float), d0=int(deg[path[0][1], path[0][0]]),
                                  d1=int(deg[path[-1][1], path[-1][0]]), key=key))
    rest = sk & ~visited & ~node
    lab, n = ndi.label(rest, np.ones((3, 3)))
    for i in range(1, n + 1):
        yy, xx = np.nonzero(lab == i)
        if len(yy) < 8:
            continue
        comp = set(zip(yy.tolist(), xx.tolist()))
        cy, cx = yy[0], xx[0]
        order = [(cx, cy)]
        seen_l = {(cy, cx)}
        while True:
            nxt = None
            for dy, dx in offs:
                q = (cy + dy, cx + dx)
                if q in comp and q not in seen_l:
                    if nxt is None or abs(dy) + abs(dx) == 1:
                        nxt = q
            if nxt is None:
                break
            seen_l.add(nxt)
            cy, cx = nxt
            order.append((cx, cy))
        paths.append(dict(path=np.array(order, float), d0=2, d1=2, key=None, closed=True))
    seen = set()
    out = []
    for p in paths:
        if p['key'] is not None:
            if p['key'] in seen:
                continue
            seen.add(p['key'])
        out.append(p)
    return out


# ----------------------------------------------------------- geometry
def resample(P, step=1.0, closed=False):
    P = np.asarray(P, float)
    if closed:
        P = np.vstack([P, P[:1]])
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    if s[-1] <= 0:
        return P[:1], np.zeros(1)
    n = max(int(math.ceil(s[-1] / step)) + 1, 2)
    ss = np.linspace(0, s[-1], n)
    Q = np.stack([np.interp(ss, s, P[:, 0]), np.interp(ss, s, P[:, 1])], 1)
    if closed:
        Q, ss = Q[:-1], ss[:-1]
    return Q, ss


def normals(P, closed=False):
    if len(P) < 2:
        return np.array([[0.0, 1.0]] * len(P))
    if closed:
        T = np.roll(P, -1, 0) - np.roll(P, 1, 0)
    else:
        T = np.gradient(P, axis=0)
    T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9)
    return np.stack([-T[:, 1], T[:, 0]], 1)


def bilinear(img, xs, ys):
    xs = np.asarray(xs, float)
    ys = np.asarray(ys, float)
    if img.ndim == 2:
        return ndi.map_coordinates(img, [ys.ravel(), xs.ravel()], order=1, mode='nearest').reshape(xs.shape)
    return np.stack([ndi.map_coordinates(img[..., k], [ys.ravel(), xs.ravel()], order=1, mode='nearest')
                     .reshape(xs.shape) for k in range(img.shape[2])], -1)


# ------------------------------------------------------- stroke render
def stroke_coverage(C, w, shape, ss=4, edge_sigma=0.0, closed=False):
    """AA coverage (H,W float32 0..1) of a variable-width stroke: union of discs of
    diameter w along the dense centreline C (n,2), evaluated at ss x ss sub-pixels and
    box-averaged. edge_sigma (base px) adds a Gaussian edge spread after the box filter,
    to match a measured ink edge profile (0 = pure box filter)."""
    H, W = shape[:2]
    C = np.asarray(C, float)
    r = np.asarray(w, float) / 2.0
    keep = r > 1e-4
    if keep.sum() == 0:
        return np.zeros((H, W), np.float32), None
    rmax = r.max()
    pad = 3 + int(math.ceil(3 * edge_sigma))
    x0 = max(int(math.floor(C[:, 0].min() - rmax)) - pad, 0)
    x1 = min(int(math.ceil(C[:, 0].max() + rmax)) + pad, W - 1)
    y0 = max(int(math.floor(C[:, 1].min() - rmax)) - pad, 0)
    y1 = min(int(math.ceil(C[:, 1].max() + rmax)) + pad, H - 1)
    bw, bh = x1 - x0 + 1, y1 - y0 + 1
    gx = x0 - 0.5 + (np.arange(bw * ss) + 0.5) / ss
    gy = y0 - 0.5 + (np.arange(bh * ss) + 0.5) / ss
    XX, YY = np.meshgrid(gx, gy)
    Q = np.stack([XX.ravel(), YY.ravel()], 1)
    tree = cKDTree(C[keep])
    rk = r[keep]
    k = int(min(8, keep.sum()))
    d, idx = tree.query(Q, k=k, distance_upper_bound=rmax + 2.0 / ss)
    if k == 1:
        d, idx = d[:, None], idx[:, None]
    valid = np.isfinite(d)
    idx = np.where(valid, idx, 0)
    val = np.where(valid, rk[idx] - d, -1e9).max(1)
    hi = np.clip(val * ss + 0.5, 0.0, 1.0).reshape(bh * ss, bw * ss).astype(np.float32)
    cov = hi.reshape(bh, ss, bw, ss).mean((1, 3))
    if edge_sigma > 0:
        cov = cv2.GaussianBlur(cov, (0, 0), edge_sigma)
    out = np.zeros((H, W), np.float32)
    out[y0:y1 + 1, x0:x1 + 1] = cov
    return out, (x0, y0, x1, y1)


def polygon_coverage(poly, shape, ss=4, edge_sigma=0.0):
    H, W = shape[:2]
    P = np.asarray(poly, float)
    pad = 3 + int(math.ceil(3 * edge_sigma))
    x0 = max(int(math.floor(P[:, 0].min())) - pad, 0)
    y0 = max(int(math.floor(P[:, 1].min())) - pad, 0)
    x1 = min(int(math.ceil(P[:, 0].max())) + pad, W - 1)
    y1 = min(int(math.ceil(P[:, 1].max())) + pad, H - 1)
    bw, bh = x1 - x0 + 1, y1 - y0 + 1
    hi = np.zeros((bh * ss, bw * ss), np.uint8)
    shift = 4
    hp = ((P - [x0, y0] + 0.5) * ss - 0.5) * (1 << shift)
    cv2.fillPoly(hi, [np.rint(hp).astype(np.int32)], 255, lineType=cv2.LINE_8, shift=shift)
    cov = (hi.astype(np.float32) / 255.0).reshape(bh, ss, bw, ss).mean((1, 3))
    if edge_sigma > 0:
        cov = cv2.GaussianBlur(cov, (0, 0), edge_sigma)
    out = np.zeros((H, W), np.float32)
    out[y0:y1 + 1, x0:x1 + 1] = cov
    return out


def crop(a, box):
    x0, y0, x1, y1 = box
    return a[y0:y1, x0:x1]
