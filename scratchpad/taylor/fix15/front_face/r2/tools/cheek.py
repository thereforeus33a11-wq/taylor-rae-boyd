"""Image-left cheek / jaw-corner outline mirrored from the image-right one (shared by clothed and bare).
The left outline flared 4-6 px wider than the right at y 296-312 and its jaw-corner bump sat ~8 px further out.
For rows 283-347 the band from just inside the hair lock's outer line (left of the face) to 7 px inside the mirrored outline
is replaced by the mirror (about x = 800) of the image-right outline band: the right outline ink and the cheek edge come
across exactly; the right side's lit cream hair outside the outline is recoloured to the left side's khaki shadow by the
khaki/cream ratio (ink stays black). Feathered 3 px on both sides and 6 rows at the top and bottom."""
import numpy as np, cv2
from scipy import ndimage as ndi

KHAKI = np.array([176., 145., 116.]); CREAM = np.array([232., 213., 180.])

def right_edge(a, y):
    L = a[y] @ np.array([0.299, 0.587, 0.114])
    R, G, B = a[y, :, 0], a[y, :, 1], a[y, :, 2]
    skin = (R > 140) & (R - G > 40) & (R - B > 60)
    xs = np.where(skin[840:905])[0] + 840
    r = xs.max()
    x = r + 1
    while x < 960 and L[x] < 120: x += 1
    return r, x - 1          # last skin px, outer ink edge

def apply(a, y0=283, y1=348):
    a = a.astype(np.float32); out = a.copy()
    H, W = a.shape[:2]
    L = a @ np.array([0.299, 0.587, 0.114])
    M = a[:, ::-1].copy()                     # M[:, x] = a[:, W-1-x]; we need a[:, 1600 - x]
    M = np.roll(M, 1600 - (W - 1), axis=1)    # now M[:, x] = a[:, 1600 - x]
    k = KHAKI / CREAM
    rows = {}
    for y in range(y0, y1):
        r_skin, r_out = right_edge(a, y)
        t_out = 1600 - r_out                  # target outer edge of the left outline
        t_in = 1600 - r_skin                  # first skin px inside it
        # the lock's outer line left of the face: first dark run scanning right from x 676
        x = 676
        while x < t_out - 2 and L[y, x] >= 110: x += 1
        while x < t_out - 2 and L[y, x] < 110: x += 1
        lock = x                               # first pixel after the lock line
        xa, xb = lock + 1, t_in + 7
        if xb <= xa: continue
        seg = M[y, xa - 3:xb + 3].copy()
        xs = np.arange(xa - 3, xb + 3)
        hair_side = xs < t_out + 1
        seg[hair_side] = np.clip(seg[hair_side] * k, 0, 255)
        w = np.ones(len(xs))
        w = np.minimum(w, np.clip((xs - (xa - 3)) / 3.0, 0, 1))
        w = np.minimum(w, np.clip(((xb + 3) - xs) / 3.0, 0, 1))
        fy = min(1.0, (y - y0 + 1) / 6.0, (y1 - y) / 6.0)
        w = w * fy
        out[y, xa - 3:xb + 3] = a[y, xa - 3:xb + 3] * (1 - w[:, None]) + seg * w[:, None]
        rows[y] = (lock, t_out, t_in)
    return np.clip(out, 0, 255), dict(rows=len(rows), sample={y: rows[y] for y in list(rows)[::8]})
