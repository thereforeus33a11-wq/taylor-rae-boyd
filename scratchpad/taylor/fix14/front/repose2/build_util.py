import numpy as np, cv2
from PIL import Image
from geom import W, H, C
def sv(a, p): Image.fromarray(np.clip(np.round(a), 0, 255).astype(np.uint8)).save(p)
def dil(m, r):
    if r <= 0: return m.copy()
    return cv2.dilate(m.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*r+1, 2*r+1))) > 0
def ero(m, r):
    if r <= 0: return m.copy()
    return cv2.erode(m.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*r+1, 2*r+1))) > 0
def shift(a, dx):
    o = np.empty_like(a)
    if dx < 0:
        o[:, :W+dx] = a[:, -dx:]; o[:, W+dx:] = a[:, -1:]
    elif dx > 0:
        o[:, dx:] = a[:, :W-dx]; o[:, :dx] = a[:, :1]
    else: o[:] = a
    return o
def mirror(a):
    m = a[:, ::-1]
    return np.roll(m, 2 * C - (W - 1), axis=1)
def zoom(a, x0, y0, x1, y1, s=3, p=None):
    c = np.clip(a[y0:y1, x0:x1], 0, 255).astype(np.uint8)
    c = cv2.resize(c, ((x1-x0)*s, (y1-y0)*s), interpolation=cv2.INTER_NEAREST)
    if p: Image.fromarray(c).save(p)
    return c

def catmull(pts, n=30):
    pts = np.asarray(pts, float)
    P = np.vstack([pts[0], pts, pts[-1]])
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for t in np.linspace(0, 1, n, endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(P[-2])
    return np.array(out)

def stroke_alpha(shape, pts, widths, n=30):
    """anti-aliased stroke coverage; widths = half-widths at the control points (interpolated)"""
    Hh, Ww = shape
    path = catmull(pts, n)
    wv = np.interp(np.linspace(0, 1, len(path)), np.linspace(0, 1, len(widths)), widths)
    acc = np.zeros((Hh, Ww), np.float32)
    # densify
    seg = np.hypot(*np.diff(path, axis=0).T)
    for i in range(len(path) - 1):
        k = max(1, int(np.ceil(seg[i] / 0.3)))
        for t in np.linspace(0, 1, k, endpoint=False):
            px, py = path[i] * (1 - t) + path[i + 1] * t
            w = wv[i] * (1 - t) + wv[i + 1] * t
            x0, x1 = int(px - w - 2), int(px + w + 3); y0, y1 = int(py - w - 2), int(py + w + 3)
            X, Y = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1))
            d = np.hypot(X - px, Y - py)
            acc[y0:y1, x0:x1] = np.maximum(acc[y0:y1, x0:x1], np.clip(w + 0.5 - d, 0, 1))
    return acc

def put(img, alpha, col):
    a3 = alpha[..., None]
    return img * (1 - a3) + np.asarray(col, np.float32) * a3

def inpaint(img, mask, r=4):
    u8 = np.clip(np.round(img), 0, 255).astype(np.uint8)
    return cv2.inpaint(u8, mask.astype(np.uint8), r, cv2.INPAINT_TELEA).astype(np.float32)

def poly_mask(pts, r):
    m = np.zeros((H, W), np.uint8)
    p = catmull(pts, 20).round().astype(np.int32)
    cv2.polylines(m, [p], False, 1, thickness=int(2 * r + 1))
    return m > 0
