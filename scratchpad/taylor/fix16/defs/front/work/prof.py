"""prof.py - perpendicular line profiles along a polyline (front defs, fix round 1).
profile(img_rgb, P, ys): for each y, find the polyline point at that y, sample the darkness
(local closing background 13 px minus luma) across the line, return FWHM, peak contrast,
10-90 % edge widths (left/right) and the core RGB."""
import numpy as np
from scipy import ndimage as ndi
import cv2

def luma(a):
    return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114

def darkmap(a):
    L = luma(a.astype(np.float32))
    bg = cv2.morphologyEx(L, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)))
    return bg - L, L

def resample(P, step=0.5):
    P = np.asarray(P, float)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    t = np.arange(0, d[-1] + 1e-9, step)
    return np.c_[np.interp(t, d, P[:, 0]), np.interp(t, d, P[:, 1])]

def profile(a, P, ys=None, xs=None, half=5.0, D=None, L=None):
    if D is None:
        D, L = darkmap(a)
    Q = resample(P)
    T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
    N = np.c_[-T[:, 1], T[:, 0]]
    out = []
    keys = ys if ys is not None else xs
    for v in keys:
        j = int(np.argmin(np.abs(Q[:, 1 if ys is not None else 0] - v)))
        q, n = Q[j], N[j]
        ts = np.arange(-half, half + 1e-9, 0.1)
        X = q[0] + ts * n[0]; Y = q[1] + ts * n[1]
        p = ndi.map_coordinates(D, [Y, X], order=1)
        k = int(np.argmax(p)); pk = p[k]
        if pk <= 2:
            out.append(dict(y=v, pk=round(float(pk), 1))); continue
        def cross(level, side):
            i = k
            while 0 < i < len(p) - 1 and p[i] > level:
                i += side
            return ts[i]
        fwhm = cross(pk / 2, 1) - cross(pk / 2, -1)
        eL = cross(pk * 0.1, -1) - cross(pk * 0.9, -1)
        eR = cross(pk * 0.1, 1) - cross(pk * 0.9, 1)
        cx, cy = q[0] + ts[k] * n[0], q[1] + ts[k] * n[1]
        rgb = [int(round(float(ndi.map_coordinates(a[..., c].astype(float), [[cy], [cx]], order=1)[0]))) for c in range(3)]
        out.append(dict(y=v, x=round(float(cx), 1), yy=round(float(cy), 1), fwhm=round(float(fwhm), 2),
                        pk=round(float(pk), 1), eL=round(float(-eL), 2), eR=round(float(eR), 2), rgb=rgb))
    return out

def lab_chroma(rgb):
    c = np.uint8([[rgb]])
    lab = cv2.cvtColor(c, cv2.COLOR_RGB2LAB)[0, 0].astype(float)
    L = lab[0] * 100 / 255; A = lab[1] - 128; B = lab[2] - 128
    return round(L, 1), round(float(np.hypot(A, B)), 1)

def show(title, rows):
    print(title)
    for r in rows:
        if 'fwhm' not in r:
            print(f"  y {r['y']}: no line (pk {r['pk']})"); continue
        Lc, C = lab_chroma(r['rgb'])
        print(f"  {r['y']:7.1f} at ({r['x']},{r['yy']}): FWHM {r['fwhm']:.2f} contrast {r['pk']:5.1f} "
              f"edge10-90 {r['eL']:.2f}/{r['eR']:.2f} core {tuple(r['rgb'])} L* {Lc} C* {C}")
