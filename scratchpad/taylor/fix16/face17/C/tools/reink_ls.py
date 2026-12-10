"""reink_ls.py - candidate C: crisp re-inking of soft v15 ink by a supersampled level set (no vector fitting).

For every ink pixel in `zone`:
  a     = ink coverage (fill - Y) / (fill - ink), fill = grey closing of luma (thin dark lines removed);
  peak  = local max of a (the line's own darkness);
  at 4x (bicubic upsampling of a) the line is the set a >= 0.5 * peak (its half-maximum contour), rendered
  binary at 4x and box-averaged back (= an anti-aliased edge on a smooth sub-pixel contour), then given v14's
  Gaussian edge spread (sigma 0.35 px). Darkness is full ink where peak >= 0.55, proportionally lighter below.
  The colour under the line is the nearest pixel with a < 0.12 (each side keeps its own fill).
So the line keeps its path and its half-maximum width but loses the grey halo and the soft tail (DECISIONS U1:
re-ink v15's lines crisp; 'edge-limited sharpening').
"""
import os, sys
import cv2
import numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cl

INK = np.array([6.0, 4.0, 4.0])


def coverage(img, r=5, box=None):
    Y = cl.luma(img)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    F = cv2.morphologyEx(Y.astype(np.float32), cv2.MORPH_CLOSE, k).astype(np.float64)
    a = np.clip((F - Y) / np.maximum(F - 6.0, 25.0), 0, 1)
    return a, Y, F


def reink(img, zone, r=5, ss=4, sigma=0.35, full_peak=0.55, min_peak=0.18, level=0.5, a_under=0.12,
          box=(560, 0, 1042, 490), dark_gain=1.0):
    """img float RGB (H,W,3); zone bool (H,W): where lines may be re-inked. Returns new image and coverage."""
    x0, y0, x1, y1 = box
    sub = img[y0:y1, x0:x1].astype(np.float64)
    zs = zone[y0:y1, x0:x1]
    a, Y, F = coverage(sub, r)
    a = np.where(zs, a, 0.0)
    peak = ndi.grey_dilation(a, size=(5, 5))
    peak = ndi.gaussian_filter(peak, 0.7)
    h, w = a.shape
    A4 = cv2.resize(a.astype(np.float32), (w * ss, h * ss), interpolation=cv2.INTER_CUBIC)
    P4 = cv2.resize(peak.astype(np.float32), (w * ss, h * ss), interpolation=cv2.INTER_LINEAR)
    on = (A4 >= level * P4) & (P4 >= min_peak) & (A4 > 0.08)
    cov = on.astype(np.float32).reshape(h, ss, w, ss).mean((1, 3))
    if sigma > 0:
        cov = cv2.GaussianBlur(cov, (0, 0), sigma)
    dark = np.clip(peak / full_peak, 0, 1) * dark_gain
    cov = np.clip(cov * np.minimum(dark, 1.0), 0, 1)
    # only where there was a line: footprint = old coverage support or the new line
    foot = (a > 0.04) | (cov > 0.01)
    foot &= ndi.binary_dilation(zs, iterations=1)
    # under colour: nearest low-coverage pixel
    clean = (a < a_under)
    _, (iy, ix) = ndi.distance_transform_edt(~clean, return_indices=True)
    under = sub[iy, ix]
    # keep the real fill where the old pixel was nearly clean (AA of a lighter fill edge)
    wkeep = np.clip(1 - a / a_under, 0, 1)[..., None]
    under = wkeep * sub + (1 - wkeep) * under
    new = under * (1 - cov[..., None]) + INK * cov[..., None]
    out_sub = np.where(foot[..., None], new, sub)
    out = img.copy()
    out[y0:y1, x0:x1] = out_sub
    C = np.zeros(img.shape[:2], np.float32)
    C[y0:y1, x0:x1] = np.where(foot, cov, 0)
    return out, C
