"""warp.py - apply the backward field at 4x with Lanczos, then edge-limited re-sharpening.

warp4x(img_full, back_field) -> warped crop (float RGB), plus the per-pixel local
input range (min / max of the v14 3x3 neighbourhood around each source point),
which bounds the re-sharpening so it never overshoots what v14 had there.
"""
import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

from common import CROP


def _up(field, sc):
    """Field sampled on the 1-px crop grid -> 4x grid (cubic)."""
    H, W = field.shape[:2]
    fy = (np.arange(H * sc) + 0.5) / sc - 0.5
    fx = (np.arange(W * sc) + 0.5) / sc - 0.5
    X, Y = np.meshgrid(fx, fy)
    out = np.stack([ndi.map_coordinates(field[..., k], [Y, X], order=3, mode='nearest')
                    for k in range(field.shape[2])], -1)
    return out, X, Y


def warp4x(img, back, sc=4, pad=12):
    x0, y0, x1, y1 = CROP
    H, W = y1 - y0, x1 - x0
    # source crop with padding so the Lanczos kernel has context
    src = img[y0:y1 + pad, x0 - pad:x1 + pad].astype(np.float32)
    up = cv2.resize(src, (src.shape[1] * sc, src.shape[0] * sc), interpolation=cv2.INTER_LANCZOS4)
    B4, X, Y = _up(back, sc)
    # 1-px target coords (relative to crop) -> source coords -> 4x source pixel coords
    sx = X + B4[..., 0] + pad
    sy = Y + B4[..., 1]
    mx = ((sx + 0.5) * sc - 0.5).astype(np.float32)
    my = ((sy + 0.5) * sc - 0.5).astype(np.float32)
    w4 = cv2.remap(up, mx, my, interpolation=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    # careful downsample: Lanczos (PIL), per channel in float
    out = np.stack([np.asarray(Image.fromarray(w4[..., k]).resize((W, H), Image.LANCZOS))
                    for k in range(3)], -1).astype(np.float64)
    # local input range: v14 3x3 min / max at each pixel's source point
    sx1 = (np.arange(W)[None, :] + back[..., 0] + pad).astype(np.float32)
    sy1 = (np.arange(H)[:, None] + back[..., 1]).astype(np.float32)
    lo = ndi.minimum_filter(src, size=(3, 3, 1))
    hi = ndi.maximum_filter(src, size=(3, 3, 1))
    # min/max over the 2x2 source pixels around the (fractional) source point
    def rng(a, f):
        vals = []
        for dy in (0, 1):
            for dx in (0, 1):
                vals.append(cv2.remap(a, np.floor(sx1) + dx, np.floor(sy1) + dy, interpolation=cv2.INTER_NEAREST,
                                      borderMode=cv2.BORDER_REFLECT))
        return f(np.stack(vals, 0), 0)
    LO = rng(lo, np.min).astype(np.float64)
    HI = rng(hi, np.max).astype(np.float64)
    return out, LO, HI


def el_sharpen(img, lo, hi, sigma=0.8, amount=0.8):
    """Unsharp mask, then clamp each pixel to [lo, hi] (its local input range): no halos."""
    bl = np.stack([cv2.GaussianBlur(img[..., k], (0, 0), sigma) for k in range(3)], -1)
    sh = img + amount * (img - bl)
    return np.clip(sh, lo, hi)
