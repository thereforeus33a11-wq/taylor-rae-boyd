"""Canon access and shared pixel helpers (read-only on the canon).

- load_canon(view): the canon clothed view as uint8 RGB (a private copy).
- save(arr, path): refuses paths outside the study folder or inside the off-limits folders,
  and refuses anything that is not 1664x2496 RGB uint8.
- figmask(): figure mask (distance from the grey background).
- skinmask(): skin-coloured pixels (R>150, R-B>15, G>90, G/R>0.55).
- bg_fill(): rebuild background in a region from the low-frequency background field
  (normalised convolution of known background) plus grain copied from a clean strip in the same rows.
"""
import os, numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi

SCR = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
BASE = SCR + '/adult_cues'
FINAL = SCR + '/venice_help/turnaround/final'
CANON = {'front': FINAL + '/clothed_front.png', 'hisleft': FINAL + '/clothed_hisleft.png'}
OFF_LIMITS = [os.path.realpath(FINAL), '/home/user/kyoko-agent/taylor/live']
W, H = 1664, 2496
BG = np.array([178., 175., 175.])


def load_canon(view):
    im = Image.open(CANON[view]).convert('RGB')
    a = np.array(im, dtype=np.uint8)          # private copy; canon file is never written
    assert a.shape == (H, W, 3), a.shape
    return a


def load(path):
    a = np.array(Image.open(path).convert('RGB'), dtype=np.uint8)
    assert a.shape == (H, W, 3), (path, a.shape)
    return a


def _check_path(path):
    rp = os.path.realpath(os.path.abspath(path))
    for bad in OFF_LIMITS:
        if rp == bad or rp.startswith(bad.rstrip('/') + '/'):
            raise PermissionError('refusing to write inside off-limits folder: ' + rp)
    if not rp.startswith(os.path.realpath(BASE) + '/'):
        raise PermissionError('refusing to write outside the adult_cues study folder: ' + rp)
    return rp


def save(arr, path):
    rp = _check_path(path)
    arr = np.asarray(arr)
    assert arr.dtype == np.uint8 and arr.shape == (H, W, 3), (arr.dtype, arr.shape)
    os.makedirs(os.path.dirname(rp), exist_ok=True)
    Image.fromarray(arr, 'RGB').save(rp, optimize=False, compress_level=6)
    chk = Image.open(rp)
    assert chk.size == (W, H) and chk.mode == 'RGB'
    return rp


def save_any(img, path):
    """Save a non-canvas image (sheets, crops, masks) inside the study folder only."""
    rp = _check_path(path)
    os.makedirs(os.path.dirname(rp), exist_ok=True)
    if isinstance(img, np.ndarray):
        img = Image.fromarray(img)
    img.save(rp)
    return rp


def lum(a):
    return a[..., :3].astype(np.float32).mean(-1)


def figmask(a, thr=18, sigma=1.0):
    d = np.sqrt(((a.astype(np.float32) - BG) ** 2).sum(-1))
    if sigma:
        d = cv2.GaussianBlur(d, (0, 0), sigma)
    return d > thr


def skinmask(a):
    f = a.astype(np.int32)
    R, G, B = f[..., 0], f[..., 1], f[..., 2]
    return (R > 150) & (R - B > 15) & (G > 90) & (G * 100 > 55 * R)


def disk(r):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def dilate(m, r):
    return cv2.dilate(m.astype(np.uint8), disk(r)) > 0


def erode(m, r):
    return cv2.erode(m.astype(np.uint8), disk(r)) > 0


def feather(m, sigma):
    return np.clip(cv2.GaussianBlur(m.astype(np.float32), (0, 0), sigma), 0, 1) if sigma else m.astype(np.float32)


def over(base, top, alpha):
    """alpha-composite top over base (float alpha HxW in 0..1). Returns uint8."""
    al = np.clip(alpha, 0, 1)[..., None]
    out = base.astype(np.float32) * (1 - al) + top.astype(np.float32) * al
    return np.clip(np.rint(out), 0, 255).astype(np.uint8)


def bg_field(a, known_bg, roi, sigma=18):
    """Low-frequency background colour inside roi=(x0,y0,x1,y1) by normalised convolution of known bg pixels."""
    x0, y0, x1, y1 = roi
    pad = int(4 * sigma)
    X0, Y0, X1, Y1 = max(0, x0 - pad), max(0, y0 - pad), min(W, x1 + pad), min(H, y1 + pad)
    sub = a[Y0:Y1, X0:X1].astype(np.float32)
    k = known_bg[Y0:Y1, X0:X1].astype(np.float32)
    # smooth the known pixels a little first so grain does not leak into the field
    num = cv2.GaussianBlur(sub * k[..., None], (0, 0), sigma)
    den = cv2.GaussianBlur(k, (0, 0), sigma)[..., None]
    fld = num / np.maximum(den, 1e-4)
    # where den is tiny (deep inside a large hole) fall back to a wider kernel
    num2 = cv2.GaussianBlur(sub * k[..., None], (0, 0), sigma * 4)
    den2 = cv2.GaussianBlur(k, (0, 0), sigma * 4)[..., None]
    fld2 = num2 / np.maximum(den2, 1e-6)
    w = np.clip(den / 0.15, 0, 1)
    fld = fld * w + fld2 * (1 - w)
    return fld[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0]


def grain(a, rows, src_x0, src_x1, dst_x0, dst_x1, sigma=5):
    """High-pass grain from a clean background strip, tiled across dst columns, same rows."""
    y0, y1 = rows
    strip = a[y0:y1, src_x0:src_x1].astype(np.float32)
    hp = strip - cv2.GaussianBlur(strip, (0, 0), sigma)
    n = dst_x1 - dst_x0
    reps = int(np.ceil(n / hp.shape[1])) + 1
    # mirror-tile so there is no hard seam
    tiles = [hp if i % 2 == 0 else hp[:, ::-1] for i in range(reps)]
    t = np.concatenate(tiles, axis=1)[:, :n]
    return t


def bg_fill(img, fill_mask, known_bg, roi, clean_cols=(100, 560), feather_px=2, protect=None):
    """Return img with fill_mask (inside roi) replaced by rebuilt background.
    known_bg: mask of trusted background pixels; clean_cols: x-range of a clean bg strip (same rows) for grain.
    The fill is feathered feather_px outward, never into `protect`."""
    x0, y0, x1, y1 = roi
    out = img.copy()
    fld = bg_field(img, known_bg & ~fill_mask, roi)
    gr = grain(img, (y0, y1), clean_cols[0], clean_cols[1], x0, x1)
    newbg = fld + gr[..., None] if gr.ndim == 2 else fld + gr
    m = fill_mask[y0:y1, x0:x1].astype(np.float32)
    if feather_px:
        f = np.maximum(m, feather(m, feather_px / 2.0))
        f = np.clip(f * 1.0, 0, 1)
    else:
        f = m
    if protect is not None:
        f[protect[y0:y1, x0:x1]] = 0
    sub = out[y0:y1, x0:x1].astype(np.float32)
    sub = sub * (1 - f[..., None]) + newbg * f[..., None]
    out[y0:y1, x0:x1] = np.clip(np.rint(sub), 0, 255).astype(np.uint8)
    return out


def bbox(mask):
    ys, xs = np.where(mask)
    if len(ys) == 0:
        return None
    return (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)


def skinmask_wide(a):
    """Skin including shadowed skin (for painting). Excludes tee black/grey print, bg, white/grey hair,
    the red strand, outlines and the choker."""
    f = a.astype(np.int32)
    R, G, B = f[..., 0], f[..., 1], f[..., 2]
    return (R > 105) & (R - B > 20) & (G * 100 > 55 * R) & (G * 100 < 92 * R) & (G > 60)
