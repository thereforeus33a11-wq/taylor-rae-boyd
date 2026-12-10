import numpy as np, cv2
def plane_fill(img, mask, ring_mask, order=2):
    """fill img[mask] with a polynomial surface fitted on img[ring_mask] (per channel)"""
    ys, xs = np.nonzero(ring_mask)
    cx, cy = xs.mean(), ys.mean(); s = max(xs.std(), ys.std(), 1)
    def feats(x, y):
        x = (x - cx) / s; y = (y - cy) / s
        f = [np.ones_like(x), x, y]
        if order >= 2: f += [x*x, x*y, y*y]
        return np.vstack(f).T
    A = feats(xs.astype(float), ys.astype(float))
    my, mx = np.nonzero(mask); B = feats(mx.astype(float), my.astype(float))
    out = img.copy()
    for ch in range(3):
        c = np.linalg.lstsq(A, img[ys, xs, ch], rcond=None)[0]
        out[my, mx, ch] = B @ c
    return out
def disk(H, W, cx, cy, r):
    Y, X = np.ogrid[:H, :W]; return (X - cx)**2 + (Y - cy)**2 <= r*r
