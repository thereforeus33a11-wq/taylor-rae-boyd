"""Shared helpers for artist A (rotate + mirror). Original v14 pixels only.

Coordinates: image pixels, x right, y down. L = image-left, R = image-right.
Mirror axis x = 800.0 (pixel index i <-> 1599 - i, no resampling).
"""
import os
import numpy as np
import cv2
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.abspath(os.path.join(HERE, '..'))
FRONT = os.path.abspath(os.path.join(A, '..'))
TAY = os.path.abspath(os.path.join(FRONT, '..', '..'))
V14 = {'clothed': os.path.join(TAY, 'fix14', 'front', 'clothed_v14.png'),
       'bare': os.path.join(TAY, 'fix14', 'front', 'bare_v14.png')}
V15 = {'clothed': os.path.join(TAY, 'fix15', 'front_face', 'clothed_v15face.png'),
       'bare': os.path.join(TAY, 'fix15', 'front_face', 'bare_v15face.png')}
MASK = os.path.join(FRONT, 'measure', 'allowed_mask.png')
WORK = os.path.join(A, 'work')
os.makedirs(WORK, exist_ok=True)
AX = 800.0


def load(p):
    return np.asarray(Image.open(p).convert('RGB')).astype(np.float32)


def save(a, p):
    Image.fromarray(np.clip(np.round(a), 0, 255).astype(np.uint8)).save(p)


def luma(a):
    return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114


def mirror_x(a):
    """Mirror a full-width image about x = 800 (index i -> 1599 - i).
    Works for 1696-wide arrays: columns outside 0..1599 come back empty."""
    out = np.zeros_like(a)
    W = a.shape[1]
    src = np.arange(W)
    dst = 1599 - src
    ok = (dst >= 0) & (dst < W)
    out[:, dst[ok]] = a[:, src[ok]]
    return out


def poly_mask(shape, pts, val=1.0):
    m = Image.new('L', (shape[1], shape[0]), 0)
    ImageDraw.Draw(m).polygon([tuple(p) for p in pts], fill=255)
    return (np.asarray(m) > 127).astype(np.float32) * val


def feather(m, r):
    """Soft mask: Gaussian blur of a 0/1 mask (r = sigma in px)."""
    if r <= 0:
        return m.astype(np.float32)
    return cv2.GaussianBlur(m.astype(np.float32), (0, 0), r)


def comp(base, top, alpha):
    a = alpha[..., None] if alpha.ndim == 2 else alpha
    return base * (1 - a) + top * a


def els(img, ref=None, sigma=0.8, amount=0.8):
    """Edge-limited sharpening: unsharp mask clamped to each pixel's 3x3
    min/max of the input (never beyond the local input range, no halos)."""
    ref = img if ref is None else ref
    bl = cv2.GaussianBlur(img, (0, 0), sigma)
    sh = img + amount * (img - bl)
    k = np.ones((3, 3), np.uint8)
    lo = np.stack([cv2.erode(ref[..., c], k) for c in range(3)], -1)
    hi = np.stack([cv2.dilate(ref[..., c], k) for c in range(3)], -1)
    return np.clip(sh, lo, hi)


def warp_rgba(rgb, alpha, M, ss=4, out_shape=None):
    """Apply the 2x3 affine M (image px -> image px) to premultiplied RGBA,
    supersampled ss x with Lanczos up/down. Returns rgb, alpha (straight)."""
    H, W = rgb.shape[:2]
    oh, ow = out_shape or (H, W)
    pm = np.concatenate([rgb * alpha[..., None], alpha[..., None] * 255.0], -1)
    up = np.stack([np.asarray(Image.fromarray(pm[..., c].astype(np.float32), 'F').resize(
        (W * ss, H * ss), Image.LANCZOS)) for c in range(4)], -1)
    # M in ss space: x' = M x  ->  (x'+0.5)*ss-0.5 ...
    S = np.array([[ss, 0, (ss - 1) / 2.0], [0, ss, (ss - 1) / 2.0], [0, 0, 1]])
    Si = np.linalg.inv(S)
    M3 = np.vstack([M, [0, 0, 1]])
    Mss = (S @ M3 @ Si)[:2]
    wu = cv2.warpAffine(up.astype(np.float32), Mss.astype(np.float64), (ow * ss, oh * ss),
                        flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    dn = np.stack([np.asarray(Image.fromarray(wu[..., c], 'F').resize((ow, oh), Image.LANCZOS))
                   for c in range(4)], -1)
    # no ringing: clamp to the 3x3 range of a bilinear warp (which cannot
    # overshoot), so Lanczos keeps its sharpness but adds no halo
    safe = cv2.warpAffine(pm.astype(np.float32), M.astype(np.float64), (ow, oh), flags=cv2.INTER_LINEAR,
                          borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    k = np.ones((3, 3), np.uint8)
    lo = np.stack([cv2.erode(safe[..., c], k) for c in range(4)], -1)
    hi = np.stack([cv2.dilate(safe[..., c], k) for c in range(4)], -1)
    dn = np.clip(dn, lo, hi)
    a = np.clip(dn[..., 3] / 255.0, 0, 1)
    rgb_o = np.where(a[..., None] > 1e-4, dn[..., :3] / np.maximum(a[..., None], 1e-4), 0)
    return np.clip(rgb_o, 0, 255), a


def rot_M(deg, cx, cy, tx=0.0, ty=0.0):
    """Affine for rotating by deg (positive = clockwise on screen, y down)
    about (cx, cy), then translating by (tx, ty)."""
    t = np.deg2rad(deg)
    c, s = np.cos(t), np.sin(t)
    # x' = c(x-cx) - s(y-cy) + cx + tx ; y' = s(x-cx) + c(y-cy) + cy + ty
    return np.array([[c, -s, cx - c * cx + s * cy + tx],
                     [s, c, cy - s * cx - c * cy + ty]], np.float64)


def apply_pt(M, p):
    return [M[0, 0] * p[0] + M[0, 1] * p[1] + M[0, 2], M[1, 0] * p[0] + M[1, 1] * p[1] + M[1, 2]]


def zoom(a, box, sc, path, step=10, marks=None):
    x0, y0, x1, y1 = box
    im = Image.fromarray(np.clip(a[y0:y1, x0:x1], 0, 255).astype(np.uint8)).resize(
        ((x1 - x0) * sc, (y1 - y0) * sc), Image.NEAREST)
    P = Image.new('RGB', (im.width + 40, im.height + 20), 'white')
    P.paste(im, (40, 20))
    d = ImageDraw.Draw(P)
    for x in range((x0 // step + 1) * step, x1, step):
        X = 40 + (x - x0) * sc
        d.line([(X, 20), (X, P.height)], fill=(0, 160, 255) if x % 50 else (255, 0, 255), width=1)
        d.text((X + 1, 2), str(x), fill='black')
    for y in range((y0 // step + 1) * step, y1, step):
        Y = 20 + (y - y0) * sc
        d.line([(40, Y), (P.width, Y)], fill=(0, 160, 255) if y % 50 else (255, 0, 255), width=1)
        d.text((2, Y - 5), str(y), fill='black')
    if marks:
        for (mx, my, col) in marks:
            X, Y = 40 + (mx - x0) * sc, 20 + (my - y0) * sc
            d.ellipse([X - 4, Y - 4, X + 4, Y + 4], outline=col, width=2)
    P.save(path)


def harmonic_fill(img, hole, iters=400, known=None):
    """Fill hole pixels with a smooth (harmonic) interpolation of the
    surrounding pixels. hole: bool mask. Used only for plain skin/hair
    colour under removed marks (no features are invented)."""
    out = img.copy()
    h = hole.astype(bool)
    if not h.any():
        return out
    ys, xs = np.nonzero(h)
    y0, y1 = max(ys.min() - 3, 0), min(ys.max() + 4, img.shape[0])
    x0, x1 = max(xs.min() - 3, 0), min(xs.max() + 4, img.shape[1])
    sub = out[y0:y1, x0:x1].copy()
    hh = h[y0:y1, x0:x1]
    kn = ~hh if known is None else (known[y0:y1, x0:x1] & ~hh)
    # init with a normalised blur of known pixels
    w = kn.astype(np.float32)
    for c in range(3):
        num = cv2.GaussianBlur(sub[..., c] * w, (0, 0), 4)
        den = cv2.GaussianBlur(w, (0, 0), 4)
        sub[..., c] = np.where(hh, num / np.maximum(den, 1e-4), sub[..., c])
    k = np.array([[0, .25, 0], [.25, 0, .25], [0, .25, 0]], np.float32)
    for _ in range(iters):
        for c in range(3):
            f = cv2.filter2D(sub[..., c], -1, k, borderType=cv2.BORDER_REPLICATE)
            sub[..., c] = np.where(hh, f, sub[..., c])
    out[y0:y1, x0:x1] = sub
    return out
