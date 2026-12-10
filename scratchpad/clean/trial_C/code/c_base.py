"""Trial C, part 1: code-only 2x base.
- clamped cubic upscale (no overshoot beyond the local 1x range)
- colour shock filter at 4x on gated edges (pixels take a whole neighbour's colour, so no new colours, no halos)
- area downscale 4x -> 2x for anti-aliasing
"""
import numpy as np, cv2
from scipy import ndimage as ndi

W_LUM = np.array([0.299, 0.587, 0.114], np.float32)
def lum(a): return a @ W_LUM

def clamped_up(img, s):
    """cubic upscale by integer s, clamped to the min/max of the 2x2 source pixels around each output pixel"""
    h, w = img.shape[:2]
    up = cv2.resize(img, (w * s, h * s), interpolation=cv2.INTER_CUBIC)
    # output pixel centre maps to source coordinate (x+0.5)/s-0.5; the 2x2 cell starting at floor of that
    ys = np.clip(np.floor((np.arange(h * s) + 0.5) / s - 0.5).astype(int), 0, h - 1)
    xs = np.clip(np.floor((np.arange(w * s) + 0.5) / s - 0.5).astype(int), 0, w - 1)
    p = np.pad(img, ((0, 1), (0, 1), (0, 0)), mode='edge')
    q = [p[:-1, :-1], p[1:, :-1], p[:-1, 1:], p[1:, 1:]]
    lo = np.minimum.reduce(q); hi = np.maximum.reduce(q)
    lo = lo[ys][:, xs]; hi = hi[ys][:, xs]
    return np.clip(up, lo, hi)

def gate_map(L1, c_lo, c_hi, g_lo, g_hi, s):
    """edge gate computed on the 1x luminance, returned at scale s.
    contrast = local max-min within radius 2 px; gradient = Sobel magnitude of slightly smoothed L"""
    Ls = ndi.gaussian_filter(L1, 0.7)
    gy, gx = np.gradient(Ls); G = np.hypot(gx, gy)
    C = ndi.maximum_filter(Ls, 5) - ndi.minimum_filter(Ls, 5)
    def ss(x, a, b):
        t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
    g = ss(C, c_lo, c_hi) * ss(G, g_lo, g_hi)
    g = ndi.maximum_filter(g, 3)            # cover both flanks of the edge
    g = ndi.gaussian_filter(g, 0.8)
    h, w = L1.shape
    return cv2.resize(g.astype(np.float32), (w * s, h * s), interpolation=cv2.INTER_LINEAR)

def shock(U, gate, n_iter=6, sig=1.6):
    """vector shock filter. U float32 HxWx3 (0-255). Each step, gated pixels are pulled toward the
    darkest (if on the dark side of an edge) or lightest (light side) pixel of their 3x3 neighbourhood,
    taking that pixel's whole colour."""
    U = U.copy()
    offs = [(dy, dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1)]
    for it in range(n_iter):
        L = lum(U)
        Ls = ndi.gaussian_filter(L, sig)
        Ly, Lx = np.gradient(Ls)
        Lyy, Lyx = np.gradient(Ly); Lxy, Lxx = np.gradient(Lx)
        G2 = Lx * Lx + Ly * Ly + 1e-6
        Lnn = (Lx * Lx * Lxx + 2 * Lx * Ly * Lxy + Ly * Ly * Lyy) / G2
        Lp = np.pad(L, 1, mode='edge'); Up = np.pad(U, ((1, 1), (1, 1), (0, 0)), mode='edge')
        H, W = L.shape
        stackL = np.stack([Lp[1 + dy:1 + dy + H, 1 + dx:1 + dx + W] for dy, dx in offs], 0)
        imin = stackL.argmin(0); imax = stackL.argmax(0)
        pick = np.where(Lnn > 0, imin, imax)
        sel = np.zeros_like(U)
        for i, (dy, dx) in enumerate(offs):
            m = pick == i
            sel[m] = Up[1 + dy:1 + dy + H, 1 + dx:1 + dx + W][m]
        # only act where the second derivative is clearly signed (avoid flat-area noise)
        conf = np.clip(np.abs(Lnn) / 0.15, 0, 1)
        a = (gate * conf)[..., None]
        U = U * (1 - a) + sel * a
    return U

def base2x(img1, gate_params=(14, 40, 4, 10), n_iter=6, sig=1.6, return_gate=False):
    """img1: float32 RGB 1x window. Returns 2x float32."""
    L1 = lum(img1)
    U4 = clamped_up(img1, 4)
    g4 = gate_map(L1, *gate_params, 4)
    S4 = shock(U4, g4, n_iter=n_iter, sig=sig)
    h, w = img1.shape[:2]
    out = cv2.resize(S4, (w * 2, h * 2), interpolation=cv2.INTER_AREA)
    if return_gate:
        return out, cv2.resize(g4, (w * 2, h * 2), interpolation=cv2.INTER_AREA)
    return out

def thin_map(L1, r=2, thr=(10, 22)):
    """share of 'thin feature' per pixel at 1x: lines, dots, slivers narrower than about 2r+1 px"""
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    Lf = L1.astype(np.float32)
    wth = Lf - cv2.morphologyEx(Lf, cv2.MORPH_OPEN, k)
    bth = cv2.morphologyEx(Lf, cv2.MORPH_CLOSE, k) - Lf
    t = np.maximum(wth, bth)
    m = np.clip((t - thr[0]) / (thr[1] - thr[0]), 0, 1)
    return ndi.maximum_filter(m, 3)

def clamped_unsharp(U, gate, s, amt, r, iters):
    """halo-free sharpening: unsharp mask, then clamp to the local min/max of the input (radius r).
    gate (HxW, 0-1) scales the strength."""
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    lo = cv2.erode(U, k); hi = cv2.dilate(U, k)
    V = U.copy()
    for _ in range(iters):
        B = cv2.GaussianBlur(V, (0, 0), s)
        V = np.clip(V + amt * gate[..., None] * (V - B), lo, hi)
    return V

def base2x_v2(img1, edge_gate=(12, 30, 3, 8), broad_gate=(30, 60, 8, 16), us=(4.0, 1.0, 3, 3),
              n_shock=3, sig=2.0, return_maps=False):
    L1 = lum(img1)
    h, w = img1.shape[:2]
    U4 = clamped_up(img1, 4)
    gE = gate_map(L1, *edge_gate, 4)
    V4 = clamped_unsharp(U4, gE, *us)
    thin = cv2.resize(thin_map(L1).astype(np.float32), (w * 4, h * 4), interpolation=cv2.INTER_LINEAR)
    gB = gate_map(L1, *broad_gate, 4) * (1 - thin)
    S4 = shock(V4, gB, n_iter=n_shock, sig=sig) if n_shock else V4
    out = cv2.resize(S4, (w * 2, h * 2), interpolation=cv2.INTER_AREA)
    if return_maps:
        return out, dict(gE=gE, gB=gB, thin=thin)
    return out
