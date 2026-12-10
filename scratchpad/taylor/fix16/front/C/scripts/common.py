"""Shared helpers for artist C (feature transplant). Original v14 pixels only; no image model."""
import os, json
import numpy as np
import cv2
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from scipy.sparse import lil_matrix, csr_matrix
from scipy.sparse.linalg import spsolve

HERE = os.path.dirname(os.path.abspath(__file__))
C = os.path.abspath(os.path.join(HERE, '..'))                 # .../fix16/front/C
FRONT = os.path.abspath(os.path.join(C, '..'))                # .../fix16/front
TAY = os.path.abspath(os.path.join(FRONT, '..', '..'))        # .../taylor
V14C = os.path.join(TAY, 'fix14', 'front', 'clothed_v14.png')
V14B = os.path.join(TAY, 'fix14', 'front', 'bare_v14.png')
V15C = os.path.join(TAY, 'fix15', 'front_face', 'clothed_v15face.png')
V15B = os.path.join(TAY, 'fix15', 'front_face', 'bare_v15face.png')
MASK = os.path.join(FRONT, 'measure', 'allowed_mask.png')
WORK = os.path.join(C, 'work')
AXIS = 800.0          # figure axis; mirror x -> 1600 - x (pixel centres)
os.makedirs(WORK, exist_ok=True)


def load(p):
    return np.asarray(Image.open(p).convert('RGB')).astype(np.float64)


def save(a, p):
    Image.fromarray(np.clip(np.round(a), 0, 255).astype(np.uint8)).save(p)


def save_mask(m, p):
    Image.fromarray((np.clip(m, 0, 1) * 255).round().astype(np.uint8)).save(p)


def load_mask(p):
    return np.asarray(Image.open(p).convert('L')).astype(np.float64) / 255.0


def luma(a):
    return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114


def poly_mask(shape, pts, value=1.0):
    """Filled polygon mask (pixel centres inside), float."""
    im = Image.new('L', (shape[1], shape[0]), 0)
    d = ImageDraw.Draw(im)
    d.polygon([(float(x), float(y)) for x, y in pts], fill=255, outline=255)
    return np.asarray(im).astype(np.float64) / 255.0 * value


def poly_mask_aa(shape, pts, ss=4):
    """Anti-aliased polygon coverage (0..1) via supersampling."""
    H, W = shape
    im = Image.new('L', (W * ss, H * ss), 0)
    d = ImageDraw.Draw(im)
    d.polygon([((x + 0.5) * ss - 0.5, (y + 0.5) * ss - 0.5) for x, y in pts], fill=255)
    a = np.asarray(im).astype(np.float64) / 255.0
    return a.reshape(H, ss, W, ss).mean((1, 3))


def classify(a):
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    Y = luma(a)
    hair = (R - G < 45) & (Y > 110) & (G >= B - 5)
    ink = Y < 90
    skin = (R - G >= 50) & (Y >= 90)
    return hair, ink, skin


# ------------------------------------------------------------ resampling
def up4(a, ss=4):
    """Lanczos upsample of an HxWxC float array."""
    H, W = a.shape[:2]
    chans = []
    for k in range(a.shape[2]):
        im = Image.fromarray(a[..., k].astype(np.float32), mode='F')
        chans.append(np.asarray(im.resize((W * ss, H * ss), Image.LANCZOS)))
    return np.stack(chans, -1).astype(np.float64)


def down4(a, ss=4):
    H, W = a.shape[:2]
    chans = []
    for k in range(a.shape[2]):
        im = Image.fromarray(a[..., k].astype(np.float32), mode='F')
        chans.append(np.asarray(im.resize((W // ss, H // ss), Image.LANCZOS)))
    return np.stack(chans, -1).astype(np.float64)


def affine_patch(rgba, M, out_shape, ss=4):
    """Warp a premultiplied RGBA float patch (HxWx4, colour premultiplied by
    alpha) with the 2x3 forward affine M (source px -> dest px) at 4x
    supersampling: Lanczos up, Lanczos4 warp, Lanczos down."""
    U = up4(rgba, ss)
    S = np.array([[ss, 0, (ss - 1) / 2.0], [0, ss, (ss - 1) / 2.0], [0, 0, 1]])
    Si = np.linalg.inv(S)
    M3 = np.vstack([M, [0, 0, 1]])
    Mu = (S @ M3 @ Si)[:2]
    Ho, Wo = out_shape
    out = np.zeros((Ho * ss, Wo * ss, rgba.shape[2]))
    for k in range(rgba.shape[2]):
        out[..., k] = cv2.warpAffine(U[..., k].astype(np.float32), Mu.astype(np.float64), (Wo * ss, Ho * ss),
                                     flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    return down4(out, ss)


def remap_patch(img, mapx, mapy, ss=4):
    """Backward-map warp at 4x: dest(x,y) = src(mapx, mapy). img HxWxC float;
    mapx/mapy are dest-sized arrays in source pixel coordinates."""
    U = up4(img, ss)
    H, W = mapx.shape
    # upsample the maps (bilinear) to the 4x grid
    yy, xx = np.mgrid[0:H * ss, 0:W * ss].astype(np.float64)
    gx = (xx - (ss - 1) / 2.0) / ss
    gy = (yy - (ss - 1) / 2.0) / ss
    mx = ndi.map_coordinates(mapx, [gy, gx], order=1, mode='nearest')
    my = ndi.map_coordinates(mapy, [gy, gx], order=1, mode='nearest')
    mxu = (mx * ss + (ss - 1) / 2.0).astype(np.float32)
    myu = (my * ss + (ss - 1) / 2.0).astype(np.float32)
    out = np.zeros((H * ss, W * ss, img.shape[2]))
    for k in range(img.shape[2]):
        out[..., k] = cv2.remap(U[..., k].astype(np.float32), mxu, myu, cv2.INTER_LANCZOS4,
                                borderMode=cv2.BORDER_REFLECT)
    return down4(out, ss)


def els(img, sigma=0.8, amount=0.8, ref=None):
    """Edge-limited sharpen: unsharp mask clamped to each pixel's 3x3 min/max
    of the (resampled) input, so it never overshoots: no halos."""
    ref = img if ref is None else ref
    out = np.empty_like(img)
    for k in range(img.shape[2]):
        c = img[..., k]
        bl = cv2.GaussianBlur(c.astype(np.float32), (0, 0), sigma).astype(np.float64)
        u = c + amount * (c - bl)
        r = ref[..., k]
        lo = ndi.minimum_filter(r, 3)
        hi = ndi.maximum_filter(r, 3)
        out[..., k] = np.clip(u, lo, hi)
    return out


# ------------------------------------------------------------- fills
def harmonic_fill(img, hole, valid=None):
    """Fill hole pixels (bool) of img (HxWxC) by solving Laplace's equation.
    Known neighbours that are 'valid' act as fixed boundary values; known
    neighbours that are not valid (ink, hair) are ignored (Neumann), so they
    do not bleed into the fill."""
    hole = hole.astype(bool)
    H, W = hole.shape
    valid = np.ones((H, W), bool) if valid is None else valid.astype(bool)
    ys, xs = np.nonzero(hole)
    if len(ys) == 0:
        return img.copy()
    idx = -np.ones(hole.shape, np.int64)
    idx[ys, xs] = np.arange(len(ys))
    n = len(ys)
    rows, cols, vals = [], [], []
    Bv = np.zeros((n, img.shape[2]))
    diag = np.zeros(n)
    for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        yy, xx = ys + dy, xs + dx
        ok = (yy >= 0) & (yy < H) & (xx >= 0) & (xx < W)
        yyc, xxc = np.clip(yy, 0, H - 1), np.clip(xx, 0, W - 1)
        j = idx[yyc, xxc]
        inh = ok & (j >= 0)
        kn = ok & (j < 0) & valid[yyc, xxc]
        diag += inh | kn
        rows += list(np.nonzero(inh)[0]); cols += list(j[inh]); vals += [-1.0] * int(inh.sum())
        Bv[kn] += img[yyc[kn], xxc[kn]]
    diag = np.maximum(diag, 1e-6)
    rows += list(range(n)); cols += list(range(n)); vals += list(diag)
    A = csr_matrix((vals, (rows, cols)), shape=(n, n))
    out = img.copy()
    for k in range(img.shape[2]):
        out[ys, xs, k] = spsolve(A, Bv[:, k])
    return out


def directional_fill(img, hole, angles=None, maxd=40, step=0.5, known=None):
    """Fill each hole pixel by linear interpolation between the first known
    pixels found along +d and -d, choosing the direction d (from a set of
    angles) whose two end samples match best. Good for continuing hair lines
    through a gap. Returns the filled image."""
    hole = hole.astype(bool)
    known = ~hole if known is None else known
    if angles is None:
        angles = np.deg2rad(np.arange(0, 180, 6))
    ys, xs = np.nonzero(hole)
    if len(ys) == 0:
        return img.copy()
    H, W = hole.shape
    best = np.full(len(ys), np.inf)
    val = np.zeros((len(ys), img.shape[2]))
    ts = np.arange(step, maxd + step, step)
    for th in angles:
        dx, dy = np.cos(th), np.sin(th)
        res = []
        for sgn in (1, -1):
            px = xs[:, None] + sgn * ts[None, :] * dx
            py = ys[:, None] + sgn * ts[None, :] * dy
            pxi = np.clip(np.round(px).astype(int), 0, W - 1)
            pyi = np.clip(np.round(py).astype(int), 0, H - 1)
            inside = (px >= 0) & (px <= W - 1) & (py >= 0) & (py <= H - 1)
            k = known[pyi, pxi] & inside
            has = k.any(1)
            first = np.where(has, k.argmax(1), 0)
            t = ts[first]
            sx = pxi[np.arange(len(ys)), first]
            sy = pyi[np.arange(len(ys)), first]
            v = img[sy, sx]
            res.append((has, t, v))
        (h1, t1, v1), (h2, t2, v2) = res
        ok = h1 & h2
        cost = np.abs(v1 - v2).sum(1) + 0.5 * (t1 + t2)
        cost[~ok] = np.inf
        upd = cost < best
        w1 = (t2 / (t1 + t2))[:, None]
        val[upd] = (w1 * v1 + (1 - w1) * v2)[upd]
        best[upd] = cost[upd]
    out = img.copy()
    good = np.isfinite(best)
    out[ys[good], xs[good]] = val[good]
    return out, ~good


def matte(P, Bk, t0=4.0, T=45.0):
    """Additive matte of a feature over a known background Bk.
    alpha = clip((|P-Bk|max - t0)/(T - t0)); colour C = Bk + (P-Bk)/alpha."""
    d = np.abs(P - Bk).max(-1)
    a = np.clip((d - t0) / (T - t0), 0, 1)
    Cc = np.where(a[..., None] > 1e-3, Bk + (P - Bk) / np.maximum(a[..., None], 1e-3), P)
    return a, np.clip(Cc, 0, 255)


def over(dst, col, a):
    return dst * (1 - a[..., None]) + col * a[..., None]


def place_feature(dst, col, a, M, box_src, box_dst, ss=4, sharpen=True, amount=0.8):
    """Warp a feature (colour col, alpha a) from box_src with forward affine M
    (full-image coords) into box_dst and composite it over dst."""
    x0, y0, x1, y1 = box_src
    X0, Y0, X1, Y1 = box_dst
    pa = a[y0:y1, x0:x1]
    pc = col[y0:y1, x0:x1]
    rgba = np.concatenate([pc * pa[..., None], pa[..., None]], -1)
    # shift M into patch coordinates
    T1 = np.array([[1, 0, x0], [0, 1, y0], [0, 0, 1]])
    T2 = np.array([[1, 0, -X0], [0, 1, -Y0], [0, 0, 1]])
    Mp = (T2 @ np.vstack([M, [0, 0, 1]]) @ T1)[:2]
    w = affine_patch(rgba, Mp, (Y1 - Y0, X1 - X0), ss)
    aw = np.clip(w[..., 3], 0, 1)
    cw = np.where(aw[..., None] > 1e-4, w[..., :3] / np.maximum(aw[..., None], 1e-4), 0)
    cw = np.clip(cw, 0, 255)
    sub = dst[Y0:Y1, X0:X1].copy()
    comp = over(sub, cw, aw)
    out = dst.copy()
    out[Y0:Y1, X0:X1] = comp
    return out, aw, cw


def rot_about(cx, cy, deg, tx=0.0, ty=0.0):
    """Forward 2x3 affine: rotate by deg (image coords, + = clockwise on
    screen) about (cx, cy), then translate by (tx, ty)."""
    t = np.deg2rad(deg)
    c, s = np.cos(t), np.sin(t)
    return np.array([[c, -s, cx - c * cx + s * cy + tx],
                     [s, c, cy - s * cx - c * cy + ty]])


def mirror_x(a, axis2=1600):
    """Mirror an image horizontally about x = axis2/2 (pixel centres): x -> axis2 - x."""
    H, W = a.shape[:2]
    out = np.zeros_like(a)
    xs = np.arange(W)
    src = axis2 - xs
    ok = (src >= 0) & (src < W)
    out[:, xs[ok]] = a[:, src[ok]]
    return out


def directional_extend(img, hole, th_deg, sign=-1, maxd=40, step=0.25):
    """One-sided fill: each hole pixel takes the bilinear sample of the first
    point along sign*(cos th, sin th) whose 4 bilinear neighbours are known.
    Continues lines and fills from one side only (e.g. hair from above)."""
    hole = hole.astype(bool)
    known = ~hole
    H, W = hole.shape
    ys, xs = np.nonzero(hole)
    th = np.deg2rad(th_deg)
    dx, dy = sign * np.cos(th), sign * np.sin(th)
    out = img.copy()
    left = np.ones(len(ys), bool)
    for t in np.arange(step, maxd, step):
        if not left.any():
            break
        px = xs + t * dx; py = ys + t * dy
        x0 = np.floor(px).astype(int); y0 = np.floor(py).astype(int)
        ok = left & (x0 >= 0) & (y0 >= 0) & (x0 < W - 1) & (y0 < H - 1)
        x0c = np.clip(x0, 0, W - 2); y0c = np.clip(y0, 0, H - 2)
        allk = known[y0c, x0c] & known[y0c + 1, x0c] & known[y0c, x0c + 1] & known[y0c + 1, x0c + 1]
        sel = ok & allk
        if sel.any():
            fx = (px - x0c)[sel][:, None]; fy = (py - y0c)[sel][:, None]
            a = img[y0c[sel], x0c[sel]]; b = img[y0c[sel], x0c[sel] + 1]
            c = img[y0c[sel] + 1, x0c[sel]]; d = img[y0c[sel] + 1, x0c[sel] + 1]
            v = (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy
            out[ys[sel], xs[sel]] = v
            left[sel] = False
    return out, left
