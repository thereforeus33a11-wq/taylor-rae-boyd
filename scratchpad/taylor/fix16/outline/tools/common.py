"""Shared helpers for the fix16 outline tools (silhouette, reink, clean, gate, detect).

Conventions
- Images are handled as float32 RGB arrays in 0..255 (sRGB values, like the art itself).
- All anti-aliasing / compositing is done in sRGB space (the bases were painted that way).
- Coordinates are (x, y) pixel centres; arrays are indexed [y, x].
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi
from scipy import sparse
from scipy.sparse.linalg import spsolve

SCRATCH = "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor"
FIX14 = os.path.join(SCRATCH, "fix14")
FIX16 = os.path.join(SCRATCH, "fix16")
OUTLINE = os.path.join(FIX16, "outline")
TOOLS = os.path.join(OUTLINE, "tools")
UPLOADS = "/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7"

VIEWS = ("front", "back", "herleft", "herright")
KINDS = ("clothed", "bare")


def base_path(view, kind):
    return os.path.join(FIX14, view, f"{kind}_v14.png")


OG = {
    "af7a": os.path.join(UPLOADS, "af7a4a11-image.png"),  # the user's corrected front (best line ref)
    "p1": os.path.join(UPLOADS, "33a7fbe2-image.jpg"),
    "p2": os.path.join(UPLOADS, "f0e82b9e-image.png"),
    "p3": os.path.join(UPLOADS, "9a2d88df-image.jpg"),
    "back_page": os.path.join(UPLOADS, "05b4bed0-image.png"),
}

# Protected regions (other jobs own them). Paths are built by protect.py into tools/masks/.
MASK_DIR = os.path.join(TOOLS, "masks")

LUMA = np.array([0.2126, 0.7152, 0.0722], np.float32)


# ----------------------------------------------------------------------------- I/O
def load_rgb(path):
    im = Image.open(path)
    if im.mode == "RGBA":
        bg = Image.new("RGB", im.size, (255, 255, 255))
        bg.paste(im, mask=im.split()[3])
        im = bg
    return np.asarray(im.convert("RGB"), dtype=np.float32)


def save_rgb(path, arr):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    Image.fromarray(np.clip(np.rint(arr), 0, 255).astype(np.uint8), "RGB").save(path)


def to_u8(arr):
    return np.clip(np.rint(arr), 0, 255).astype(np.uint8)


def load_mask(path, shape=None):
    m = np.asarray(Image.open(path).convert("L")) > 127
    if shape is not None and m.shape != tuple(shape[:2]):
        raise ValueError(f"mask {path} has shape {m.shape}, expected {shape[:2]}")
    return m


def save_mask(path, m):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    if m.dtype == bool:
        Image.fromarray((m.astype(np.uint8) * 255), "L").save(path)
    else:
        Image.fromarray(np.clip(np.rint(m * 255.0), 0, 255).astype(np.uint8), "L").save(path)


def save_json(path, obj):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)

    def conv(o):
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, (np.floating,)):
            return float(o)
        if isinstance(o, np.ndarray):
            return o.tolist()
        if isinstance(o, (np.bool_,)):
            return bool(o)
        raise TypeError(type(o))

    with open(path, "w") as f:
        json.dump(obj, f, indent=1, default=conv)


def load_json(path):
    with open(path) as f:
        return json.load(f)


# ----------------------------------------------------------------------------- colour
def luma(img):
    return img[..., :3] @ LUMA


def chroma(img):
    return img.max(-1) - img.min(-1)


def bilinear(img, xs, ys):
    """Sample img (H,W[,C]) at float coords, clamped to the border."""
    H, W = img.shape[:2]
    xs = np.clip(xs, 0, W - 1.001)
    ys = np.clip(ys, 0, H - 1.001)
    x0 = np.floor(xs).astype(int)
    y0 = np.floor(ys).astype(int)
    fx = xs - x0
    fy = ys - y0
    if img.ndim == 3:
        fx = fx[..., None]
        fy = fy[..., None]
    a = img[y0, x0]
    b = img[y0, x0 + 1]
    c = img[y0 + 1, x0]
    d = img[y0 + 1, x0 + 1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


# ----------------------------------------------------------------------------- background
def background_model(img, cache=None):
    """Smooth model of the light-grey background gradient plus a strict 'clean background' mask.

    Returns (bg_model HxWx3 float, bg_mask HxW bool, bg_noise_std float).
    """
    if cache and os.path.exists(cache):
        z = np.load(cache)
        if z["bg"].shape == img.shape:
            return z["bg"], z["mask"], float(z["noise"])
    H, W, _ = img.shape
    L = luma(img)
    C = chroma(img)
    # global background level from the image border
    border = np.concatenate([img[:8].reshape(-1, 3), img[-8:].reshape(-1, 3), img[:, :8].reshape(-1, 3), img[:, -8:].reshape(-1, 3)])
    ref = np.median(border, 0)
    cand = (np.abs(img - ref).max(-1) < 14) & (C < 10)
    # normalised convolution on a 1/8 grid
    f = 8
    hs, ws = (H + f - 1) // f, (W + f - 1) // f
    pad = np.zeros((hs * f, ws * f, 3), np.float32)
    padm = np.zeros((hs * f, ws * f), np.float32)
    pad[:H, :W] = img * cand[..., None]
    padm[:H, :W] = cand
    sm = pad.reshape(hs, f, ws, f, 3).sum((1, 3))
    smm = padm.reshape(hs, f, ws, f).sum((1, 3))
    sig = 6.0
    num = np.stack([ndi.gaussian_filter(sm[..., c], sig, mode="nearest") for c in range(3)], -1)
    den = ndi.gaussian_filter(smm, sig, mode="nearest")[..., None]
    low = np.where(den > 1e-3, num / np.maximum(den, 1e-6), ref)
    bg = np.stack([ndi.zoom(low[..., c], f, order=1, mode="nearest")[:H, :W] for c in range(3)], -1).astype(np.float32)
    dev = np.abs(img - bg).max(-1)
    mask = (dev < 5.5) & (C < 9)
    # tiny interior islands that only look grey (shirt shading etc.) are not background
    lab, n = ndi.label(mask)
    if n:
        sizes = ndi.sum(mask, lab, np.arange(1, n + 1))
        touches = np.zeros(n + 1, bool)
        for edge in (lab[0], lab[-1], lab[:, 0], lab[:, -1]):
            touches[np.unique(edge)] = True
        keep = np.zeros(n + 1, bool)
        keep[1:] = (sizes >= 40) | touches[1:]
        mask = keep[lab]
    resid = (img - bg)[mask]
    noise = float(np.median(np.abs(resid - np.median(resid, 0))) * 1.4826) if resid.size else 0.0
    if cache:
        os.makedirs(os.path.dirname(cache), exist_ok=True)
        np.savez_compressed(cache, bg=bg, mask=mask, noise=noise)
    return bg, mask, noise


def bg_fill(bg_model, noise, ys, xs, seed=0):
    """Background colour for pixels to fill: smooth model plus noise matched to the base's own grain."""
    vals = bg_model[ys, xs].copy()
    if noise > 0.25:
        rng = np.random.default_rng(seed)
        vals += rng.normal(0, noise, size=vals.shape[:-1])[..., None]
    return vals


# ----------------------------------------------------------------------------- ink / band
INK_T_CORE = 60.0   # luma below this = ink core
INK_T_EDGE = 110.0  # hysteresis: luma below this connected to a core = ink


def ink_masks(img):
    """Return (ink_core bool, ink bool (hysteresis), ink_alpha float 0..1)."""
    L = luma(img)
    core = L < INK_T_CORE
    weak = L < INK_T_EDGE
    lab, n = ndi.label(weak, structure=np.ones((3, 3)))
    if n:
        has = np.zeros(n + 1, bool)
        has[np.unique(lab[core])] = True
        has[0] = False
        ink = has[lab]
    else:
        ink = core
    # alpha relative to a local paper level: 1 at <= 25, 0 at >= 185 (bg/band); skin near lines handled by callers
    alpha = np.clip((185.0 - L) / (185.0 - 25.0), 0, 1)
    alpha = np.where(ink | ndi.binary_dilation(ink), alpha, 0.0)
    return core, ink, alpha.astype(np.float32)


def is_bandlike(rgb):
    """Blue-grey / neutral-grey rim-band colour test (vectorised, last axis RGB)."""
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    L = rgb @ LUMA
    C = rgb.max(-1) - rgb.min(-1)
    bluish = (b >= r - 3) & (C < 50)
    neutral = C < 14
    return (bluish | neutral) & (L > 120) & (L < 238)


def is_bglike(rgb, bgm, tol=8.0):
    return (np.abs(rgb - bgm).max(-1) < tol) & (chroma(rgb) < 10)


# ----------------------------------------------------------------------------- smoothing
def whittaker(y, w=None, lam=1.0, order=3, closed=False, row_lam=None, corners=()):
    """Penalised least squares smoother (Whittaker / Reinsch) for y (N,) or (N,d).

    minimise sum w_i |y_i - z_i|^2 + sum_j lam_j |(D^order z)_j|^2
    corners: indices where the curve may bend sharply (difference rows straddling them are dropped).
    row_lam: optional per-row multipliers (length = number of difference rows) for curvature-aware smoothing.
    """
    y = np.asarray(y, np.float64)
    one = y.ndim == 1
    if one:
        y = y[:, None]
    N = len(y)
    if w is None:
        w = np.ones(N)
    if N <= order + 1:
        return y[:, 0] if one else y
    coeff = {1: [-1, 1], 2: [1, -2, 1], 3: [-1, 3, -3, 1], 4: [1, -4, 6, -4, 1]}[order]
    m = order
    rows = []
    cols = []
    vals = []
    nrows = N if closed else N - m
    keep = np.ones(nrows, bool)
    cs = set(int(c) % N for c in corners)
    for j in range(nrows):
        idx = [(j + k) % N for k in range(m + 1)]
        inner = idx[1:-1]
        if any(c in cs for c in inner):
            keep[j] = False
        for k, c in enumerate(coeff):
            rows.append(j)
            cols.append(idx[k])
            vals.append(c)
    D = sparse.csr_matrix((vals, (rows, cols)), shape=(nrows, N))
    lamv = np.full(nrows, float(lam))
    if row_lam is not None:
        rl = np.asarray(row_lam, float)
        if len(rl) != nrows:
            rl = np.interp(np.linspace(0, 1, nrows), np.linspace(0, 1, len(rl)), rl)
        lamv = lamv * rl
    lamv[~keep] = 0.0
    A = sparse.diags(w) + D.T @ sparse.diags(lamv) @ D
    A = A.tocsc()
    z = np.column_stack([spsolve(A, w * y[:, c]) for c in range(y.shape[1])])
    return z[:, 0] if one else z


def lam_for_cutoff(Lc, order=3):
    """Penalty giving a half-power cutoff at wavelength Lc samples."""
    Lc = max(float(Lc), 2.5)
    return 1.0 / (2.0 * np.sin(np.pi / Lc)) ** (2 * order)


def resample_polyline(P, step=1.0, closed=False):
    P = np.asarray(P, np.float64)
    if closed:
        P = np.vstack([P, P[:1]])
    seg = np.hypot(*np.diff(P, axis=0).T)
    s = np.concatenate([[0], np.cumsum(seg)])
    total = s[-1]
    if total < 1e-6:
        return P[:1].copy(), np.array([0.0])
    n = max(int(round(total / step)), 1)
    if closed:
        t = np.linspace(0, total, n, endpoint=False)
    else:
        t = np.linspace(0, total, n + 1)
    out = np.column_stack([np.interp(t, s, P[:, 0]), np.interp(t, s, P[:, 1])])
    return out, t


def tangents_normals(P, closed=False):
    """Unit tangents and left normals (rotate tangent +90 deg in image coords: (-ty, tx))."""
    if closed:
        d = np.roll(P, -1, 0) - np.roll(P, 1, 0)
    else:
        d = np.gradient(P, axis=0)
    t = d / np.maximum(np.hypot(d[:, 0], d[:, 1])[:, None], 1e-9)
    n = np.column_stack([-t[:, 1], t[:, 0]])
    return t, n


def curvature(P, closed=False):
    if closed:
        d1 = (np.roll(P, -1, 0) - np.roll(P, 1, 0)) / 2
        d2 = np.roll(P, -1, 0) - 2 * P + np.roll(P, 1, 0)
    else:
        d1 = np.gradient(P, axis=0)
        d2 = np.gradient(d1, axis=0)
    num = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]
    den = np.maximum((d1 ** 2).sum(1) ** 1.5, 1e-9)
    return num / den


def gsmooth1d(v, sigma, closed=False):
    if sigma <= 0:
        return np.asarray(v, float)
    return ndi.gaussian_filter1d(np.asarray(v, float), sigma, axis=0, mode="wrap" if closed else "nearest")


# ----------------------------------------------------------------------------- crop sheets
def _font(size=14):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/dejavu/DejaVuSans.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def crop_up(img, box, scale=3):
    x0, y0, x1, y1 = [int(v) for v in box]
    c = Image.fromarray(to_u8(img[y0:y1, x0:x1]))
    return c.resize((c.width * scale, c.height * scale), Image.NEAREST)


def labelled_row(tiles, labels, pad=6, bg=(255, 255, 255)):
    f = _font(14)
    h = max(t.height for t in tiles) + 20
    w = sum(t.width for t in tiles) + pad * (len(tiles) + 1)
    row = Image.new("RGB", (w, h), bg)
    d = ImageDraw.Draw(row)
    x = pad
    for t, lab in zip(tiles, labels):
        row.paste(t, (x, 20))
        d.text((x, 2), lab, fill=(0, 0, 0), font=f)
        x += t.width + pad
    return row


def stack_rows(rows, pad=6, bg=(255, 255, 255), max_h=12000):
    if not rows:
        return Image.new("RGB", (10, 10), bg)
    w = max(r.width for r in rows)
    h = sum(r.height for r in rows) + pad * (len(rows) + 1)
    h = min(h, max_h)
    sheet = Image.new("RGB", (w, h), bg)
    y = pad
    for r in rows:
        if y + r.height > h:
            break
        sheet.paste(r, (0, y))
        y += r.height + pad
    return sheet


def boxes_from_mask(mask, grow=10, merge=6, min_px=1):
    """Bounding boxes (x0,y0,x1,y1) of connected regions of a mask, grown and merged."""
    if not mask.any():
        return []
    m = ndi.binary_dilation(mask, iterations=max(merge, 1))
    lab, n = ndi.label(m)
    out = []
    H, W = mask.shape
    for sl in ndi.find_objects(lab):
        y0, y1 = sl[0].start, sl[0].stop
        x0, x1 = sl[1].start, sl[1].stop
        if mask[y0:y1, x0:x1].sum() < min_px:
            continue
        out.append((max(0, x0 - grow), max(0, y0 - grow), min(W, x1 + grow), min(H, y1 + grow)))
    return out


def parse_box(s):
    v = [float(t) for t in s.replace(",", " ").split()]
    if len(v) != 4:
        raise ValueError("box needs x0 y0 x1 y1")
    return v


def parse_points(s):
    """'x,y;x,y;...' -> (N,2) array"""
    pts = []
    for tok in s.split(";"):
        tok = tok.strip()
        if tok:
            a, b = tok.split(",")[:2]
            pts.append((float(a), float(b)))
    return np.array(pts, float)


def poly_mask(shape, pts):
    im = Image.new("L", (shape[1], shape[0]), 0)
    ImageDraw.Draw(im).polygon([tuple(map(float, p)) for p in pts], fill=255)
    return np.asarray(im) > 127


def die(msg):
    print("ERROR:", msg, file=sys.stderr)
    sys.exit(2)
