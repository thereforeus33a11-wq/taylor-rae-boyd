import sys,os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','tools'))
from qgate import *
def ink_edges_pos(rgb, box=FACE_BOX, ink_max=70.0, min_contrast=60.0, gmin=12.0,
              half=6.0, step=0.1, tol=0.6, exclude_wedge=True):
    """Return widths (px) of 10-90 % rises at dark-ink edges, plus ink levels.

    Edge points: non-max-suppressed Sobel gradient maxima of luma.
    Profile: bilinear samples along the gradient (dark -> light), +-half px.
    From the edge point the profile is followed while it keeps falling
    (dark side) and while it keeps rising (light side). lo/hi are the ends.
    The edge counts when lo <= ink_max (black ink) and hi - lo >= min_contrast.
    """
    pad = int(half) + 3
    Y = luma(crop(rgb, box, pad))
    gx = cv2.Sobel(Y, cv2.CV_64F, 1, 0, ksize=3) / 8.0
    gy = cv2.Sobel(Y, cv2.CV_64F, 0, 1, ksize=3) / 8.0
    mag = np.hypot(gx, gy)
    # non-maximum suppression along the quantised gradient direction
    ang = (np.rad2deg(np.arctan2(gy, gx)) + 180.0) % 180.0
    q = np.zeros_like(mag, dtype=np.int8)
    q[(ang >= 22.5) & (ang < 67.5)] = 1
    q[(ang >= 67.5) & (ang < 112.5)] = 2
    q[(ang >= 112.5) & (ang < 157.5)] = 3
    m = np.pad(mag, 1, mode='edge')
    H, W = mag.shape
    c = m[1:-1, 1:-1]
    nb = {0: (m[1:-1, 2:], m[1:-1, :-2]), 1: (m[2:, 2:], m[:-2, :-2]),
          2: (m[2:, 1:-1], m[:-2, 1:-1]), 3: (m[2:, :-2], m[:-2, 2:])}
    keep = np.zeros_like(mag, dtype=bool)
    for k, (a, b) in nb.items():
        sel = q == k
        keep |= sel & (c >= a) & (c >= b)
    keep &= mag >= gmin
    inner = np.zeros_like(keep)
    inner[pad:H - pad, pad:W - pad] = True
    keep &= inner & region_mask(box, pad, exclude_wedge)
    ys, xs = np.nonzero(keep)
    if len(ys) == 0:
        return np.array([]), np.array([]), 0
    nx = gx[ys, xs] / mag[ys, xs]
    ny = gy[ys, xs] / mag[ys, xs]
    t = np.arange(-half, half + step / 2, step)
    T = len(t)
    cidx = int(round(half / step))
    px = xs[:, None] + t[None, :] * nx[:, None]
    py = ys[:, None] + t[None, :] * ny[:, None]
    prof = ndi.map_coordinates(Y, [py.ravel(), px.ravel()], order=1,
                               mode='nearest').reshape(len(ys), T)
    # walk to the dark side (indices below cidx) while the profile falls
    left = prof[:, :cidx + 1][:, ::-1]
    dl = left[:, 1:] - left[:, :-1]          # should stay <= tol
    badl = dl > tol
    nl = np.where(badl.any(1), badl.argmax(1), dl.shape[1])
    right = prof[:, cidx:]
    dr = right[:, 1:] - right[:, :-1]        # should stay >= -tol
    badr = dr < -tol
    nr = np.where(badr.any(1), badr.argmax(1), dr.shape[1])
    kL = cidx - nl
    kR = cidx + nr
    idx = np.arange(T)[None, :]
    seg = (idx >= kL[:, None]) & (idx <= kR[:, None])
    lo = np.where(seg, prof, np.inf).min(1)
    hi = np.where(seg, prof, -np.inf).max(1)
    C = hi - lo
    ok = (lo <= ink_max) & (C >= min_contrast)
    widths = []
    pos = []
    levels = []
    for i in np.nonzero(ok)[0]:
        p = prof[i, kL[i]:kR[i] + 1]
        p = np.maximum.accumulate(p)            # monotone envelope
        l10 = lo[i] + 0.1 * C[i]
        l90 = lo[i] + 0.9 * C[i]
        tt = t[kL[i]:kR[i] + 1]
        if p[-1] < l90 or p[0] > l10:
            continue
        t10 = np.interp(l10, p + np.arange(len(p)) * 1e-9, tt)
        t90 = np.interp(l90, p + np.arange(len(p)) * 1e-9, tt)
        widths.append(t90 - t10); pos.append((xs[i]+box[0]-pad, ys[i]+box[1]-pad, lo[i], hi[i]))
        levels.append(lo[i])
    return np.array(widths), np.array(pos)


# --------------------------------------------------- (b) Laplacian variance

if __name__=="__main__":
    rgb=load_rgb(sys.argv[1])
    w,p=ink_edges_pos(rgb)
    print('n',len(w),'p50',np.median(w),'p75',np.percentile(w,75))
    bad=w>2.0
    import collections
    cells=collections.Counter([(int(x)//20*20,int(y)//20*20) for x,y,_,_ in p[bad]])
    print('soft edges by 20px cell (x,y):count')
    for k,v in sorted(cells.items(), key=lambda kv:-kv[1])[:25]: print(k,v)
    np.save(sys.argv[2], np.column_stack([p,w]))
