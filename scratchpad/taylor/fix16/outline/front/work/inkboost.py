"""Ink boost: thicken / darken / lightly smooth existing thin soft ink lines inside a region (keeps their shapes).
Works at 4x: bicubic upsample, line core = luma < thr, optional morphological smoothing, dilation by `grow` px
(base pixels), area downsample -> new coverage; pixels are recoloured toward the body ink by the extra coverage."""
import numpy as np
import cv2
from scipy import ndimage as ndi

LUMA = np.array([0.2126, 0.7152, 0.0722])


def boost(img, region, grow=0.6, thr=95.0, ink=(7, 6, 6), smooth=1.2, ss=4, protect=None, minlen=0, darken_core=True, seeds=None):
    ys, xs = np.nonzero(region)
    pad = 6
    y0, y1 = max(0, ys.min() - pad), min(img.shape[0], ys.max() + pad + 1)
    x0, x1 = max(0, xs.min() - pad), min(img.shape[1], xs.max() + pad + 1)
    sub = img[y0:y1, x0:x1].astype(np.float32)
    h, w = sub.shape[:2]
    L = sub @ LUMA
    Lu = cv2.resize(L.astype(np.float32), (w * ss, h * ss), interpolation=cv2.INTER_CUBIC)
    core = Lu < thr
    if smooth > 0:
        core = ndi.gaussian_filter(core.astype(np.float32), smooth * ss / 2.0) > 0.5
    if seeds is not None:
        sd = cv2.resize(seeds[y0:y1, x0:x1].astype(np.uint8), (w * ss, h * ss), interpolation=cv2.INTER_NEAREST) > 0
        lab, n = ndi.label(core, structure=np.ones((3, 3)))
        ok = np.zeros(n + 1, bool)
        ok[np.unique(lab[core & sd])] = True
        ok[0] = False
        core = ok[lab]
    r = grow * ss
    if r > 0:
        dt = ndi.distance_transform_edt(~core)
        grown = dt <= r
    else:
        grown = core
    cov = cv2.resize(grown.astype(np.float32), (w, h), interpolation=cv2.INTER_AREA)
    # existing ink coverage estimate (luma based, relative to the lighter neighbour)
    light = ndi.maximum_filter(L, size=7)
    old = np.clip((light - L) / np.maximum(light - 10.0, 1.0), 0, 1)
    add = np.clip(cov - old * 0.0, 0, 1)
    reg = region[y0:y1, x0:x1]
    if protect is not None:
        reg = reg & ~protect[y0:y1, x0:x1]
    a = np.where(reg, add, 0.0)[..., None]
    inkc = np.asarray(ink, np.float32)
    newsub = sub * (1 - a) + inkc * a
    # never lighten a pixel
    newsub = np.where((newsub @ LUMA)[..., None] > (sub @ LUMA)[..., None], sub, newsub)
    out = img.copy()
    out[y0:y1, x0:x1] = newsub
    return out
