"""Trial C, part 5: regenerate the grey sticker outline (uniform grey 170, 5 px at 1x = 10 px at 2x,
anti-aliased) from the figure silhouette, and the background (same flat 12.75 grey + same grain)."""
import numpy as np, cv2
from scipy import ndimage as ndi

def full_masks(fin_rgb):
    L = fin_rgb @ np.array([0.299, 0.587, 0.114])
    lab, n = ndi.label(L < 45)
    bg = lab == lab[5, 5]
    d = ndi.distance_transform_edt(~bg)
    core = (np.abs(fin_rgb - 170).max(-1) < 14) & (d <= 7)
    return bg, core

def outline_composite(X2, win1, bg1, core1, band_w2=10.0, grey=170.0, seed=0, fig_extra2=None):
    """X2: cleaned figure content at 2x (window); win1: original window 1x; bg1/core1: masks (window, 1x)."""
    h, w = bg1.shape; H, W = 2 * h, 2 * w
    # figure = not background and not band core (the band's anti-aliased inner pixels count as figure)
    F1 = (~bg1 & ~core1).astype(np.float32)
    # remove specks of figure inside the band / band inside the figure
    Fb = ndi.binary_opening(F1 > 0.5, iterations=1) | (ndi.binary_erosion(F1 > 0.5, iterations=2))
    Fb = ndi.binary_fill_holes(Fb) if False else Fb
    F1s = ndi.gaussian_filter(Fb.astype(np.float32), 0.7)
    S = 4  # supersample over 2x
    F8 = cv2.resize(F1s, (W * S, H * S), interpolation=cv2.INTER_CUBIC) > 0.5
    if fig_extra2 is not None:   # rebuilt metal that pokes into the old band belongs to the figure
        F8 |= cv2.resize(fig_extra2.astype(np.uint8), (W * S, H * S), interpolation=cv2.INTER_NEAREST) > 0
    af = cv2.resize(F8.astype(np.float32), (W, H), interpolation=cv2.INTER_AREA)
    d = ndi.distance_transform_edt(~F8) / S          # distance from the figure, 2x px
    U8 = (d <= band_w2)
    au = cv2.resize(U8.astype(np.float32), (W, H), interpolation=cv2.INTER_AREA)
    a_band = np.clip(au - af, 0, 1); a_bg = 1 - au
    # background at 2x: the original grain where it was background, same grain synthesised elsewhere
    rng = np.random.default_rng(seed)
    v = bg1 & ndi.binary_erosion(bg1, iterations=1)
    mu = win1[v].mean(0) if v.any() else np.array([12.75] * 3); sd = win1[v][:, 0].std() if v.any() else 1.26
    noise1 = rng.normal(0, sd, (h, w)).astype(np.float32)
    syn1 = np.clip(mu[None, None] + noise1[..., None], 0, 255)
    bgsrc1 = np.where(v[..., None], win1, syn1).astype(np.float32)
    bg2 = cv2.resize(bgsrc1, (W, H), interpolation=cv2.INTER_NEAREST)  # keep the grain size of the 1x art
    # figure colours extended outward under the new silhouette edge (no grey fringe from the old band)
    trusted = cv2.resize(ndi.binary_erosion(Fb, iterations=1).astype(np.uint8), (W, H), interpolation=cv2.INTER_NEAREST) > 0
    trusted &= af > 0.99
    if fig_extra2 is not None: trusted |= fig_extra2
    _, (iy, ix) = ndi.distance_transform_edt(~trusted, return_indices=True)
    Xe = np.where(trusted[..., None], X2, X2[iy, ix])
    out = bg2 * a_bg[..., None] + grey * a_band[..., None] + Xe * af[..., None]
    return out, dict(af=af, a_band=a_band, a_bg=a_bg)
