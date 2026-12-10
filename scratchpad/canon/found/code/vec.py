"""Small vector toolkit for tattoos and drafts: Bezier curves, variable-width strokes, filled shapes, all rendered
anti-aliased by 4x supersampling into float alpha. Coordinates are in output pixels (any scale)."""
import numpy as np, cv2

SS = 4


def bez3(p0, p1, p2, p3, n=64):
    t = np.linspace(0, 1, n)[:, None]
    p0, p1, p2, p3 = (np.asarray(p, float) for p in (p0, p1, p2, p3))
    return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3


def bez2(p0, p1, p2, n=64):
    t = np.linspace(0, 1, n)[:, None]
    p0, p1, p2 = (np.asarray(p, float) for p in (p0, p1, p2))
    return (1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t ** 2 * p2


def path(segs, n=48):
    """segs: list of control-point lists (2 = line, 3 = quad, 4 = cubic), joined end to start."""
    out = []
    for s in segs:
        if len(s) == 2:
            pts = np.linspace(np.asarray(s[0], float), np.asarray(s[1], float), n)
        elif len(s) == 3:
            pts = bez2(*s, n=n)
        else:
            pts = bez3(*s, n=n)
        out.append(pts if not out else pts[1:])
    return np.vstack(out)


def normals(pts):
    d = np.gradient(pts, axis=0)
    d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)
    return np.stack([-d[:, 1], d[:, 0]], 1)


def stroke_poly(pts, widths):
    """Outline polygon of a variable-width stroke (widths per point, full width)."""
    nrm = normals(pts)
    w = np.asarray(widths, float)[:, None] / 2
    left = pts + nrm * w
    right = pts - nrm * w
    return np.vstack([left, right[::-1]])


def sweep_outline(pts, widths, res=8):
    """Simple (non-self-crossing) outline of a variable-width stroke (fix round 2). `stroke_poly` offsets each side by
    half the width along the normal; where a bend is tighter than the half width (the left hip arch's inner apex) the
    inner offset folds back and the outline crosses itself, which the swoosh rim then draws as a small loop. Here the
    stroke is the true swept area instead: the union of the convex hull of each segment's two cross-sections plus a
    disc at each point, rasterised at `res`x and traced back to one outer contour (1/res px steps)."""
    pts = np.asarray(pts, float); w = np.asarray(widths, float)
    nrm = normals(pts); left = pts + nrm * w[:, None] / 2; right = pts - nrm * w[:, None] / 2
    allp = np.vstack([left, right])
    x0, y0 = np.floor(allp.min(0)) - 2; x1, y1 = np.ceil(allp.max(0)) + 2
    hi = np.zeros((int((y1 - y0) * res), int((x1 - x0) * res)), np.uint8)
    q = lambda p: np.round((np.asarray(p, float) - [x0, y0]) * res * 16).astype(np.int32)
    for i in range(len(pts) - 1):
        quad = np.vstack([left[i], left[i + 1], right[i + 1], right[i]])
        hull = cv2.convexHull(q(quad).reshape(-1, 1, 2))
        cv2.fillConvexPoly(hi, hull, 255, cv2.LINE_8, shift=4)
    for p, wi in zip(pts, w):
        c = q([p])[0]
        cv2.circle(hi, (int(c[0]), int(c[1])), int(round(wi / 2 * res * 16)), 255, -1, cv2.LINE_8, shift=4)
    cs, _ = cv2.findContours(hi, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = max(cs, key=cv2.contourArea)
    c = cv2.approxPolyDP(c, 0.5, True)[:, 0, :].astype(float)
    return (c + 0.5) / res + [x0, y0]


class Canvas:
    """Float alpha canvas at size (h, w) with origin offset (ox, oy) in the target frame."""

    def __init__(self, w, h, ox=0.0, oy=0.0):
        self.w, self.h, self.ox, self.oy = int(w), int(h), float(ox), float(oy)
        self.hi = np.zeros((self.h * SS, self.w * SS), np.uint8)

    def _p(self, pts):
        q = (np.asarray(pts, float) - [self.ox, self.oy]) * SS
        return np.round(q * 16).astype(np.int32)        # 4 fractional bits

    def fill(self, poly, value=255):
        cv2.fillPoly(self.hi, [self._p(poly)], value, cv2.LINE_AA, shift=4)

    def stroke(self, pts, widths, round_caps=True):
        pts = np.asarray(pts, float); widths = np.asarray(widths, float)
        # split at sharp corners (cusps such as the heart's top and point) so the outline polygon never folds over
        # itself; each corner gets a round join
        d = np.diff(pts, axis=0)
        ang = np.arctan2(d[:, 1], d[:, 0])
        turn = np.abs((np.diff(ang) + np.pi) % (2 * np.pi) - np.pi)
        cuts = [0] + [i + 1 for i in np.where(turn > np.radians(50))[0]] + [len(pts) - 1]
        for a, b in zip(cuts[:-1], cuts[1:]):
            if b - a >= 1:
                self.fill(stroke_poly(pts[a:b + 1], widths[a:b + 1]))
        for i in cuts[1:-1]:
            self.dot(pts[i], max(widths[i] / 2, 0.05))
        if round_caps:
            for i in (0, -1):
                r = max(widths[i] / 2, 0.05)
                c = self._p([pts[i]])[0]
                cv2.circle(self.hi, (int(c[0]), int(c[1])), int(round(r * SS * 16)), 255, -1, cv2.LINE_AA, shift=4)

    def dot(self, c, r, value=255):
        q = self._p([c])[0]
        cv2.circle(self.hi, (int(q[0]), int(q[1])), int(round(r * SS * 16)), value, -1, cv2.LINE_AA, shift=4)

    def alpha(self):
        return cv2.resize(self.hi.astype(np.float32) / 255.0, (self.w, self.h), interpolation=cv2.INTER_AREA)


def taper(n, start=0.25, end=0.35, lo=0.15):
    """Brush/pen width profile 0..1 over n points: swell in, hold, taper out."""
    t = np.linspace(0, 1, n)
    a = np.clip(t / max(start, 1e-6), 0, 1) ** 0.6
    b = np.clip((1 - t) / max(end, 1e-6), 0, 1) ** 0.8
    return lo + (1 - lo) * np.minimum(a, b)
