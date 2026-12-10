#!/usr/bin/env python3
"""replate.py - re-plate the background around a moved head (v3b review fix, front and back).

When the head layer moves, the base's soft background glow (a few levels lighter within ~20 px of every
outline) stays behind as a ghost of the old silhouette, and a plain plate under the new head has no glow at all.
This rebuilds the background in a band around the old and the new head outline:

    new bg = smooth local background (from clean pixels far from both outlines, glow removed)
           + the base's own glow profile, laid around the NEW outlines (distance to every outline: head, body, strand)
           + fine mottle (the image's own background residual, mirrored tiles)

and feathers it into the untouched pixels. Pixels covered by the new head layer are not touched here: call it on
the fixed layer before the head layer is composited, so the head's soft edge lands on the new background.
"""
import numpy as np, cv2
from scipy import ndimage as ndi


def sst(t):
    t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)


def _poly_fit(sub, m):
    H, W = sub.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); u, v = xx / W, yy / H
    M = np.stack([t.ravel() for t in [np.ones_like(u), u, v, u * u, u * v, v * v, u ** 3, u * u * v, u * v * v, v ** 3]], 1)
    out = np.zeros_like(sub)
    for c in range(3):
        cf, *_ = np.linalg.lstsq(M[m.ravel()], sub[..., c].ravel()[m.ravel()], rcond=None)
        out[..., c] = (M @ cf).reshape(H, W)
    return out


def glow_profile(I, fg, roi, bins=(0, 2, 4, 6, 8, 10, 13, 16, 20, 25, 30, 40, 55, 70, 100)):
    """per-channel median of (base - far plate) against distance to the nearest outline, on background pixels"""
    x0, y0, x1, y1 = roi; sub = I[y0:y1, x0:x1]; f = fg[y0:y1, x0:x1]
    d = ndi.distance_transform_edt(~f)
    Bp = _poly_fit(sub, d > 70)
    r = sub - Bp; centres, vals = [], []
    for a, b in zip(bins[:-1], bins[1:]):
        m = (d > a) & (d <= b)
        if m.sum() < 200: continue
        if (d > 70).sum() < 5000: raise ValueError('glow_profile: roi has too little far background')
        centres.append(0.5 * (a + b)); vals.append(np.median(r[m], axis=0))
    centres = np.array(centres); vals = np.array(vals)
    vals = vals - vals[-1]                       # far ring = 0
    return centres, vals


def glow_at(d, prof):
    c, v = prof
    return np.stack([np.interp(d, c, v[:, k], right=0.0) for k in range(3)], -1).astype(np.float32)


def mottle(I, shape, blk=(30, 20, 480, 600)):
    x0, y0, x1, y1 = blk
    b = I[y0:y1, x0:x1]; res = b - cv2.GaussianBlur(b, (0, 0), 18)
    t = np.concatenate([res, res[::-1]], 0); t = np.concatenate([t, t[:, ::-1]], 1)
    H, W = shape
    t = np.tile(t, (int(np.ceil(H / t.shape[0])) + 1, int(np.ceil(W / t.shape[1])) + 1, 1))
    return t[:H, :W]


def replate(F, I, roi, fg_old, fg_new, head_old, head_new, wmask=None, rmax=46.0, feather=16.0, sig=14.0,
            clean_d=28.0, bg_tol=14.0, prof_roi=None, extra_samples=None, protect_drawn=True):
    """F: the fixed layer (new frame, float HxWx3), changed in place inside roi and returned with the weight map.
    I: the base. fg_old / fg_new: every outline (head, body, strand ...) in the base / in the new picture.
    head_old / head_new: the head that moved, in the base / in the new picture. wmask: optional 0..1 map that
    limits the re-plate (e.g. 0 where nothing moved). extra_samples: background pixels that stay as drawn (where
    wmask is 0), used as plate samples too so the new background meets them without a step."""
    x0, y0, x1, y1 = roi
    sl = (slice(y0, y1), slice(x0, x1))
    Is, Fs = I[sl], F[sl]
    prof = glow_profile(I, fg_old, prof_roi or roi)    # the glow profile needs plenty of far background: use a big roi
    do = ndi.distance_transform_edt(~fg_old[sl]); dn = ndi.distance_transform_edt(~fg_new[sl])
    dho = ndi.distance_transform_edt(~head_old[sl]); dhn = ndi.distance_transform_edt(~head_new[sl])
    med = np.median(I[0:200, 0:300].reshape(-1, 3), axis=0)
    # clean background samples: far from every outline in both pictures, glow removed
    samp = (do > clean_d) & (dn > clean_d) & (np.abs(Is - med).max(-1) < 2 * bg_tol)
    if extra_samples is not None:   # background that is kept as drawn (e.g. by the nape): the plate must meet it
        samp |= extra_samples[sl] & ~fg_old[sl] & (do > 2) & (np.abs(Is - med).max(-1) < 2 * bg_tol)
    val = (Is - glow_at(do, prof)) * samp[..., None]
    num = cv2.GaussianBlur(val.astype(np.float32), (0, 0), sig); den = cv2.GaussianBlur(samp.astype(np.float32), (0, 0), sig)
    num2 = cv2.GaussianBlur(val.astype(np.float32), (0, 0), 3 * sig); den2 = cv2.GaussianBlur(samp.astype(np.float32), (0, 0), 3 * sig)
    poly = _poly_fit(Is, samp)
    lo = num / np.maximum(den, 1e-4)[..., None]; lo2 = num2 / np.maximum(den2, 1e-4)[..., None]
    a1 = np.clip(den / 0.08, 0, 1)[..., None]; a2 = np.clip(den2 / 0.04, 0, 1)[..., None]
    Bfar = a1 * lo + (1 - a1) * (a2 * lo2 + (1 - a2) * poly)
    # fine mottle: the image's own background residual (mirrored tiles)
    tex = mottle(I, Is.shape[:2])
    NEW = Bfar + tex + glow_at(dn, prof)
    w = sst((rmax - np.minimum(dho, dhn)) / feather)
    # never paint over anything drawn: the new outlines, plus every pixel that stands out from the new background
    # by more than 14 levels (thin hair tips and their anti-aliasing, which the opened masks above leave out)
    drawn = np.abs(Fs - NEW).max(-1) > 14
    protect = fg_new[sl] | (ndi.binary_dilation(drawn, iterations=1) if protect_drawn else False)
    w *= ~protect
    if wmask is not None: w = w * wmask[sl]
    w = w.astype(np.float32)
    Fs[:] = Fs * (1 - w[..., None]) + NEW * w[..., None]
    W = np.zeros(F.shape[:2], np.float32); W[sl] = w
    return F, W, dict(glow_bins=[round(float(c), 1) for c in prof[0]],
                      glow_luma=[round(float(v @ np.array([.299, .587, .114])), 2) for v in prof[1]],
                      replated_px=int((w > 0.01).sum()))
