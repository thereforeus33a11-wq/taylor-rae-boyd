# fixes.py: the three clean-up passes the judges asked for, applied after the model layer.
import numpy as np, cv2
from scipy import ndimage as ndi
from pd_common import luma

def halo_clean(img, box, piece_m1, thr=7.0, dist=2.3, bg_sat=18, dark_L=110, origin=(0, 0)):
    """Remove the pale 1-2 px halo a piece leaves on the grey BACKGROUND (an upscale/sharpen artefact that makes
    it look like a sticker). piece_m1: soft 1x mask of the piece over the same box. Halo = low-saturation pixels within
    `dist` px of the piece's dark outline that are more than `thr` luma above the local background; they are refilled
    from the background 3.5-9 px away (normalized convolution). Returns the number of pixels changed."""
    x0, y0, x1, y1 = [v - o for v, o in zip(box, origin * 2)]
    sub = img[y0:y1, x0:x1]
    L = luma(sub); sat = sub.max(-1) - sub.min(-1)
    dark = (L < dark_L) & (piece_m1 > 0.02)
    if not dark.any(): return 0
    dd = ndi.distance_transform_edt(~dark)
    bgc = (sat < bg_sat) & (L > 140) & (L < 225)          # grey background (+ its halo); whites = hair strands
    far = bgc & (dd >= 3.5) & (dd <= 9)
    if far.sum() < 12: return 0
    # local background level, per pixel (smooth), from the far ring only
    w = far.astype(float)
    num = ndi.gaussian_filter(L * w, 4); den = ndi.gaussian_filter(w, 4) + 1e-6
    bgL = num / den
    # only pixels connected to the open background through background-like pixels (4-connected): the highlight stripe
    # inside a hoop is walled off by the tube's body and outline, so it is never mistaken for a halo
    bglike = (sat < bg_sat) & (L > bgL - 12)
    lab, n = ndi.label(bglike)
    keep = np.unique(lab[far & bglike]); keep = keep[keep > 0]
    outside = np.isin(lab, keep)
    halo = outside & bgc & (dd > 0) & (dd <= dist) & (L > bgL + thr)
    if not halo.any(): return 0
    todo = halo.copy()
    for s in (1.5, 2.5, 4.0, 6.0):
        if not todo.any(): break
        n3 = np.stack([ndi.gaussian_filter(sub[..., k] * w, s) for k in range(3)], -1); dn = ndi.gaussian_filter(w, s)
        ok = todo & (dn > 0.05)
        sub[ok] = n3[ok] / dn[ok][..., None]; todo &= ~ok
    return int(halo.sum())

def warm_darks(rgb, k=(0.28, -0.12, 0.0), deepen=0.35, L0=30.0, L1=90.0, sat_max=45):
    """Give near-black pixels the canon's warm black instead of a cool/teal black (canon skull sockets: about
    (10,7,8)-(13,9,9); the model drew about (8,20,22)). Weight 1 below luma L0, 0 above L1, low-saturation pixels only
    (skin and lips are never touched); deepen pulls the weighted darks a little lower (sockets read deep, not grey)."""
    L = luma(rgb); sat = rgb.max(-1) - rgb.min(-1)
    wgt = np.clip((L1 - L) / (L1 - L0), 0, 1) * (sat < sat_max)
    Ld = L * (1 - deepen * wgt)
    warm = Ld[..., None] * (1 + np.asarray(k, np.float32))
    w3 = wgt[..., None]
    return rgb * (1 - w3) + warm * w3

def cel_smooth(rgb, mask1, d=5, sigma_color=60, sigma_space=1.5, passes=3, erode=1, keep_lo=35, keep_hi=200):
    """Edge-preserving flattening of the jewellery's tone steps (removes the model's pixel texture while keeping the
    outline, stripe and core edges crisp). Only inside mask1 (eroded so the outer anti-aliasing stays as drawn), and
    only on mid tones: the outline (luma < keep_lo) and the highlight stripe (luma > keep_hi) are never touched."""
    L = luma(rgb)
    m = ndi.binary_erosion(mask1 > 0.5, iterations=erode) & (L >= keep_lo) & (L <= keep_hi)
    sm = np.clip(rgb, 0, 255).astype(np.float32)
    for _ in range(passes): sm = cv2.bilateralFilter(sm, d, sigma_color, sigma_space)
    out = rgb.copy(); out[m] = sm[m]
    return out

def texture(img, box):
    """pixel-texture measure on a piece (lower = cleaner cel tones): mean |luma - median3(luma)| over the jewellery's
    interior (low-saturation pixels that are dark or bright, eroded 1 px). Canon: #6 9.3, #7 8.6, #8 14.0, #9 10.3."""
    x0, y0, x1, y1 = box; s = img[y0:y1, x0:x1]; L = luma(s); sat = s.max(-1) - s.min(-1)
    jm = ndi.binary_opening((sat < 30) & ((L < 150) | (L > 215)), iterations=1); inner = ndi.binary_erosion(jm, iterations=1)
    med = cv2.medianBlur(np.clip(L, 0, 255).astype(np.uint8), 3).astype(float)
    return round(float(np.abs(L - med)[inner].mean()), 2)
