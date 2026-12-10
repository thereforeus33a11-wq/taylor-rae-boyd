import numpy as np, cv2
from scipy import ndimage as ndi
def holecomp(base, g1, hole, X0=560, Y0=0, grow=1, feather=1.0, cmatch=True):
    """base: full image float; g1: aligned gen crop (1x); hole: full-size bool. returns new full image."""
    out = base.copy()
    H1, W1 = g1.shape[:2]
    hc = hole[Y0:Y0 + H1, X0:X0 + W1]
    g = g1.copy()
    if cmatch:
        ring = ndi.binary_dilation(hc, np.ones((3, 3)), iterations=8) & ~ndi.binary_dilation(hc, np.ones((3, 3)), iterations=2)
        b = base[Y0:Y0 + H1, X0:X0 + W1]
        for ch in range(3):
            x = g[..., ch][ring]; y = b[..., ch][ring]
            A = np.vstack([x, np.ones_like(x)]).T
            k, o = np.linalg.lstsq(A, y, rcond=None)[0]
            k = np.clip(k, 0.9, 1.1)
            o = np.median(y - k * x)
            g[..., ch] = g[..., ch] * k + o
    m = ndi.binary_dilation(hc, np.ones((3, 3)), iterations=grow).astype(np.float32)
    if feather > 0:
        m = np.maximum(cv2.GaussianBlur(m, (0, 0), feather), hc.astype(np.float32))
    sub = out[Y0:Y0 + H1, X0:X0 + W1]
    out[Y0:Y0 + H1, X0:X0 + W1] = sub * (1 - m[..., None]) + g * m[..., None]
    return out
