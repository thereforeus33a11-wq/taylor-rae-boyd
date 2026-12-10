# common.py: compositing helpers for the piercing paint-over (works on a float RGB copy of the canon, 1x).
import numpy as np, cv2
from scipy import ndimage as ndi
from render import S, down, grid, H2

def luma(a): return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114

def disk(r):
    k = int(np.ceil(r)); yy, xx = np.mgrid[-k:k + 1, -k:k + 1]; return (xx * xx + yy * yy) <= r * r + 1e-6

def lineart(sub):
    """warm dark line art (skin/hair contours): never erased"""
    L = luma(sub); rb = sub[..., 0] - sub[..., 2]
    return (L < 115) & (rb > 15)

def skin(sub):
    L = luma(sub); rb = sub[..., 0] - sub[..., 2]
    return (rb > 17) & (L > 105)

def inpaint(out, box, mask1x, radius=2.5):
    """fill mask (local 1x bool, same shape as box) from its surroundings (Telea), in place on out"""
    x0, y0, x1, y1 = box; m = 6
    X0, Y0, X1, Y1 = x0 - m, y0 - m, x1 + m, y1 + m
    win = np.clip(out[Y0:Y1, X0:X1], 0, 255).astype(np.uint8)
    mk = np.zeros(win.shape[:2], np.uint8); mk[m:m + (y1 - y0), m:m + (x1 - x0)] = mask1x.astype(np.uint8) * 255
    res = cv2.inpaint(win, mk, radius, cv2.INPAINT_TELEA).astype(float)
    sel = mk > 0
    out[Y0:Y1, X0:X1][sel] = res[sel]

def skin_fill(out, box, mask1x, fit_ring=(2, 6), ok=None):
    """fill mask with a smooth (quadratic) skin model fitted on nearby skin pixels (for small holes on even skin)"""
    x0, y0, x1, y1 = box; sub = out[y0:y1, x0:x1]
    d_in = ndi.distance_transform_edt(~mask1x)
    ring = (d_in >= fit_ring[0]) & (d_in <= fit_ring[1])
    if ok is not None: ring &= ok
    yy, xx = np.mgrid[0:y1 - y0, 0:x1 - x0].astype(float)
    A = np.stack([np.ones_like(xx), xx, yy, xx * xx, yy * yy, xx * yy], -1)
    cf, *_ = np.linalg.lstsq(A[ring], sub[ring], rcond=None)
    pred = A @ cf
    sub[mask1x] = pred[mask1x]

def apply_shadow(out, box, alpha1x, factor, where1x):
    """darken (multiply by a warm factor) where alpha>0 and where1x (skin only)"""
    x0, y0, x1, y1 = box; sub = out[y0:y1, x0:x1]
    a = (alpha1x * where1x)[..., None]
    sub[:] = sub * (1 - a) + sub * np.asarray(factor) * a

def over(out, box, rgb8, a8):
    """composite an 8x layer (rgb, alpha) over the 1x image, box-downsampled with premultiplied alpha"""
    x0, y0, x1, y1 = box; sub = out[y0:y1, x0:x1]
    a = down(a8); c = down(rgb8 * a8[..., None])
    sub[:] = sub * (1 - a[..., None]) + c
    return a

def up_mask(m1x, smooth=True):
    """1x bool -> 8x bool with a smooth boundary (bilinear then threshold)"""
    f = m1x.astype(np.float32)
    big = cv2.resize(f, (f.shape[1] * S, f.shape[0] * S), interpolation=cv2.INTER_LINEAR if smooth else cv2.INTER_NEAREST)
    return big > 0.5

def blur8(m8, sigma1x):
    return ndi.gaussian_filter(m8.astype(float), sigma1x * S)

def shift8(m8, dx1x, dy1x):
    return ndi.shift(m8.astype(float), (dy1x * S, dx1x * S), order=1, mode='constant')

def nc_fill(out, box, mask1x, src_ok1x, sigmas=(0.7, 1.2, 2.0, 3.5)):
    """fill mask from allowed source pixels only (normalized convolution, growing radius); never pulls line art in"""
    x0, y0, x1, y1 = box; sub = out[y0:y1, x0:x1]
    w = (src_ok1x & ~mask1x).astype(float)
    todo = mask1x.copy()
    for s in sigmas:
        if not todo.any(): break
        num = np.stack([ndi.gaussian_filter(sub[..., k] * w, s) for k in range(3)], -1)
        den = ndi.gaussian_filter(w, s)
        ok = todo & (den > 0.08)
        sub[ok] = num[ok] / den[ok][..., None]
        todo &= ~ok
