import numpy as np, cv2
from PIL import Image, ImageDraw

SS = 4

def load(p):
    return np.array(Image.open(p).convert('RGB')).astype(np.float32)

def save(a, p):
    Image.fromarray(np.clip(np.round(a), 0, 255).astype(np.uint8)).save(p)

def hexc(h):
    h = h.lstrip('#'); return np.array([int(h[i:i+2], 16) for i in (0, 2, 4)], np.float32)

def catmull(pts, n=12):
    pts = np.asarray(pts, np.float32)
    if len(pts) < 3:
        t = np.linspace(0, 1, n * 2)[:, None]
        return pts[0] * (1 - t) + pts[1] * t
    P = np.vstack([pts[0] * 2 - pts[1], pts, pts[-1] * 2 - pts[-2]])
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for t in np.linspace(0, 1, n, endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(pts[-1])
    return np.array(out, np.float32)

def stroke_poly(center, widths):
    """center: Nx2 points, widths: N widths -> polygon (list of tuples)"""
    c = np.asarray(center, np.float32); w = np.asarray(widths, np.float32)
    d = np.gradient(c, axis=0)
    nrm = np.stack([-d[:, 1], d[:, 0]], 1)
    nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-6)
    L = c + nrm * (w[:, None] / 2); R = c - nrm * (w[:, None] / 2)
    poly = np.vstack([L, R[::-1]])
    return [tuple(p) for p in poly]

def resample_w(ctrl_w, n):
    ctrl_w = np.asarray(ctrl_w, np.float32)
    return np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(ctrl_w)), ctrl_w)

class Canvas:
    """supersampled alpha canvas over a bbox in image coords"""
    def __init__(self, x0, y0, x1, y1):
        self.x0, self.y0, self.x1, self.y1 = x0, y0, x1, y1
        self.im = Image.new('L', ((x1 - x0) * SS, (y1 - y0) * SS), 0)
        self.d = ImageDraw.Draw(self.im)
    def _t(self, pts):
        # image pixel centers: pixel (x,y) covers [x,x+1); point coords given in pixel-center convention
        return [((p[0] - self.x0 + 0.5) * SS, (p[1] - self.y0 + 0.5) * SS) for p in pts]
    def poly(self, pts, val=255):
        self.d.polygon(self._t(pts), fill=val)
    def stroke(self, ctrl, widths, n=16, val=255):
        c = catmull(ctrl, n)
        w = resample_w(widths, len(c))
        self.poly(stroke_poly(c, w), val)
        return c, w
    def ellipse(self, cx, cy, rx, ry, val=255):
        x, y = (cx - self.x0 + 0.5) * SS, (cy - self.y0 + 0.5) * SS
        self.d.ellipse([x - rx * SS, y - ry * SS, x + rx * SS, y + ry * SS], fill=val)
    def alpha(self):
        small = self.im.resize((self.x1 - self.x0, self.y1 - self.y0), Image.LANCZOS)
        return np.clip(np.array(small).astype(np.float32) / 255.0, 0, 1)
    def alpha_box(self):
        # box filter (area average) – no ringing
        a = np.array(self.im).astype(np.float32) / 255.0
        h, w = a.shape
        return a.reshape(h // SS, SS, w // SS, SS).mean((1, 3))

def comp(img, cv, color, alpha=None, region=None, opacity=1.0):
    a = cv.alpha() if alpha is None else alpha
    a = a * opacity
    if region is not None: a = a * region
    sl = img[cv.y0:cv.y1, cv.x0:cv.x1]
    col = color if np.ndim(color) == 3 else np.asarray(color, np.float32)[None, None, :]
    img[cv.y0:cv.y1, cv.x0:cv.x1] = sl * (1 - a[..., None]) + col * a[..., None]
    return a

def lum(a):
    return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114

def fill_from_neighbors(img, mask, valid, win=9, minn=5):
    """replace masked pixels by median of valid & ~mask pixels within win window"""
    out = img.copy(); r = win // 2
    H, W = mask.shape
    ys, xs = np.where(mask)
    for y, x in zip(ys, xs):
        y0, y1, x0, x1 = max(0, y - r), min(H, y + r + 1), max(0, x - r), min(W, x + r + 1)
        m = valid[y0:y1, x0:x1] & ~mask[y0:y1, x0:x1]
        rr = r
        while m.sum() < minn and rr < 20:
            rr += 2
            y0, y1, x0, x1 = max(0, y - rr), min(H, y + rr + 1), max(0, x - rr), min(W, x + rr + 1)
            m = valid[y0:y1, x0:x1] & ~mask[y0:y1, x0:x1]
        out[y, x] = np.median(img[y0:y1, x0:x1][m], axis=0)
    return out
