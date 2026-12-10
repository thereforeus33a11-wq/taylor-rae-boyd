"""painting helpers: tapered strokes, discs, blends"""
import numpy as np, cv2
from common import *
INK = hexc('#502726'); INK2 = hexc('#43191a')
def bez(p0, p1, p2, n=120):
    t = np.linspace(0, 1, n)[:, None]
    return (1 - t) ** 2 * np.array(p0, float) + 2 * (1 - t) * t * np.array(p1, float) + t ** 2 * np.array(p2, float)
def stroke(pts, wmax, segs=((0.0, 1.0),), taper=1.0, ss=4):
    """anti-aliased tapered stroke(s) along a polyline; each seg (t0,t1) tapers to a hairline at both ends.
    Returns float alpha HxW (computed in a local box)."""
    pts = np.asarray(pts, float)
    x0, y0 = np.floor(pts.min(0) - wmax - 4).astype(int); x1, y1 = np.ceil(pts.max(0) + wmax + 4).astype(int)
    w, h = (x1 - x0) * ss, (y1 - y0) * ss
    m = np.zeros((h, w), np.float32)
    n = len(pts)
    for i in range(n - 1):
        t = i / (n - 1)
        sg = [(a, b) for a, b in segs if a <= t <= b]
        if not sg: continue
        a, b = sg[0]; tt = (t - a) / max(b - a, 1e-6)
        wv = wmax * np.sin(np.pi * np.clip(tt, 0.0, 1.0)) ** taper
        if wv < 0.15: continue
        p = ((pts[i] - [x0, y0]) * ss); q = ((pts[i + 1] - [x0, y0]) * ss)
        tmp = np.zeros((h, w), np.uint8)
        cv2.line(tmp, (int(round(p[0])), int(round(p[1]))), (int(round(q[0])), int(round(q[1]))), 255, max(1, int(round(wv * ss))), cv2.LINE_AA)
        m = np.maximum(m, tmp / 255.0 * min(1.0, wv / 0.6))     # sub-pixel widths fade in opacity
    small = cv2.resize(m, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
    full = np.zeros((H, W), np.float32)
    ys0, xs0 = max(y0, 0), max(x0, 0)
    full[ys0:y1, xs0:x1] = small[ys0 - y0:, xs0 - x0:]
    return full
def disc(cx, cy, rx, ry, feather_frac=0.33, ang=0.0):
    ca, sa = np.cos(np.radians(ang)), np.sin(np.radians(ang))
    r = 2 * max(rx, ry)
    x0, x1 = int(cx - r), int(cx + r) + 1; y0, y1 = int(cy - r), int(cy + r) + 1
    m = np.zeros((H, W), np.float32)
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    u = ((xx - cx) * ca + (yy - cy) * sa) / rx; v = (-(xx - cx) * sa + (yy - cy) * ca) / ry
    d = np.sqrt(u * u + v * v)
    f = feather_frac
    val = np.clip((1 + f / 2 - d) / f, 0, 1); val = val * val * (3 - 2 * val)
    m[y0:y1, x0:x1] = val
    return m
def over(OUT, a, col):
    return OUT + a[..., None] * (np.asarray(col, np.float32) - OUT)
def mult(OUT, a, col):
    return OUT * (1 - a[..., None]) + (OUT * np.asarray(col, np.float32) / 255.0) * a[..., None]
