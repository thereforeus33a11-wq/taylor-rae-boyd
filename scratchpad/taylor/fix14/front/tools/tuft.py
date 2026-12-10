"""v14 pubic tuft: one procedural strand set shared by the clothed fringe and the bare patch.
Spec 7c / DECISIONS E: fine anti-aliased wavy cream wisps (cores #E4D0AA, edges #C4A886), no outline, kinks and forks,
central strands tallest, outer ones short and splayed, ragged top, skin showing between strands."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

CORE = (228, 208, 170)
EDGE = (196, 168, 134)
CX = 776.0          # button centre x
HALF = 47.0         # half width of the fringe (4.3 button widths of ~22 px)


def wb_top(x):
    """continuous y of the shorts' waistband top edge near the centre (measured 730-830)."""
    xs = [725, 730, 740, 750, 760, 770, 776, 785, 790, 800, 810, 820, 830, 840]
    ys = [1030.5, 1031.0, 1033.0, 1035.0, 1035.0, 1035.0, 1034.6, 1034.0, 1033.0, 1032.0, 1030.0, 1028.0, 1027.5, 1024.0]
    return np.interp(x, xs, ys)


def _strand(rng, base, ang, length, amp, lam, curl, w0):
    """polyline of a wavy strand from base going in direction ang (radians from straight up, + = to image-right)."""
    n = max(int(length / 1.5), 6)
    s = np.linspace(0, length, n)
    ph = rng.uniform(0, 2 * np.pi)
    d = np.array([np.sin(ang), -np.cos(ang)]); nrm = np.array([-d[1], d[0]])
    lat = amp * np.sin(2 * np.pi * s / lam + ph) * np.clip(s / 6.0, 0, 1)
    # kinks: 1-3 small sideways jogs
    for _ in range(rng.integers(1, 4)):
        k0 = rng.uniform(0.25, 0.85) * length
        lat += rng.uniform(-1.1, 1.1) * np.clip((s - k0) / 3.0, 0, 1)
    # tip curl
    u = np.clip((s / length - 0.72) / 0.28, 0, 1)
    lat += curl * u ** 2
    P = base[None, :] + s[:, None] * d[None, :] + lat[:, None] * nrm[None, :]
    return P


def fringe_strands(seed=14):
    """the fan above the waistband (also the top of the bare patch). Returns [(pts(N,2), wfun), ...]."""
    rng = np.random.default_rng(seed)
    out = []
    nb = 19
    # bases spread over ~65% of the width, denser near the centre
    t = np.sort(rng.uniform(-1, 1, nb))
    for i, ti in enumerate(t):
        bx = CX + ti * HALF * 0.52 + rng.normal(0, 1.5)
        base = np.array([bx, wb_top(bx) + rng.uniform(3, 7)])
        r = abs(ti)
        ang = np.sign(ti) * (np.radians(4) + np.radians(70) * r ** 0.9) + rng.normal(0, np.radians(5))
        length = (50 - 30 * r ** 1.2) * rng.uniform(0.82, 1.08) + 5
        amp = rng.uniform(0.4, 1.1); lam = rng.uniform(16, 28)
        curl = rng.choice([-1, 1]) * rng.uniform(1.5, 4.5)
        w0 = rng.uniform(1.6, 2.05)
        P = _strand(rng, base, ang, length, amp, lam, curl, w0)
        out.append((P, w0))
        # some forks
        if rng.uniform() < 0.3 and length > 25:
            j = int(len(P) * rng.uniform(0.5, 0.7))
            fa = ang + rng.choice([-1, 1]) * np.radians(rng.uniform(18, 32))
            fl = (length - j * 1.5) * rng.uniform(0.45, 0.8)
            Q = _strand(rng, P[j], fa, max(fl, 6), amp * 0.7, lam, curl * 0.5, w0 * 0.7)
            out.append((Q, w0 * 0.7))
    return out


APEX = np.array([795.8, 1137.0])   # top of the cleft


def patch_strands(seed=41, n=72):
    """the bare patch below the fringe: wisps growing down and in, a soft inverted triangle down to the cleft.
    Bases are spread evenly (min spacing) and thin out toward the triangle's edges; each strand follows the flow
    toward the cleft, with waves, kinks and a few forks."""
    rng = np.random.default_rng(seed)
    top_y = 1030.0
    L_ = np.array([CX - 45.0, top_y]); R_ = np.array([CX + 45.0, top_y]); A_ = np.array([APEX[0], APEX[1] - 10])
    def inside_w(p):
        # barycentric-ish distance to the triangle edges -> 0 at the edge, 1 deep inside
        def edge(a, b):
            d = b - a; nrm = np.array([-d[1], d[0]]) / np.hypot(*d)
            return (p - a) @ nrm
        e = np.array([edge(L_, R_), edge(R_, A_), edge(A_, L_)])
        if (e < 0).any(): e = -e
        return np.min(e)
    bases = []
    tries = 0
    while len(bases) < n and tries < 20000:
        tries += 1
        p = np.array([rng.uniform(L_[0], R_[0]), rng.uniform(top_y, A_[1])])
        dw = inside_w(p)
        if dw < 0: continue
        acc = np.clip(dw / 14.0, 0, 1) ** 0.7
        if rng.uniform() > 0.25 + 0.75 * acc: continue
        if any(np.hypot(*(p - q)) < 6.0 for q in bases): continue
        bases.append(p)
    out = []
    sink = np.array([APEX[0], APEX[1] + 18])
    for p in bases:
        v = (p[1] - top_y) / (A_[1] - top_y)
        to = sink - p; to = to / np.hypot(*to)
        dvec = 0.55 * to + 0.45 * np.array([0.0, 1.0]); dvec = dvec / np.hypot(*dvec)
        ang = np.arctan2(dvec[0], -dvec[1]) + rng.normal(0, np.radians(7))
        u = (p[0] - (CX + (APEX[0] - CX) * v)) / max(45 * (1 - v) + 5, 5)
        length = (13 + 13 * (1 - min(abs(u), 1)) * (1 - 0.35 * v)) * rng.uniform(0.8, 1.15)
        amp = rng.uniform(0.3, 0.8); lam = rng.uniform(14, 22)
        curl = rng.choice([-1, 1]) * rng.uniform(0.8, 2.6)
        w0 = rng.uniform(1.6, 2.05) * (1 - 0.2 * min(abs(u), 1))
        P = _strand(rng, p, ang, length, amp, lam, curl, w0)
        out.append((P, w0))
        if rng.uniform() < 0.22 and length > 16:
            j = int(len(P) * rng.uniform(0.45, 0.7))
            fa = ang + rng.choice([-1, 1]) * np.radians(rng.uniform(14, 26))
            Q = _strand(rng, P[j], fa, max(length * 0.4, 6), amp * 0.7, lam, curl * 0.5, w0 * 0.7)
            out.append((Q, w0 * 0.7))
    return out


def render(img, strands, clip=None, ss=4):
    """paint strands: a darker ochre edge pass then the cream core. clip: (H,W) weight 0..1 limiting where hair shows."""
    H, W = img.shape[:2]
    covE = np.zeros((H, W), np.float32); covC = np.zeros((H, W), np.float32)
    for P, w0 in strands:
        pts = [tuple(p) for p in P]
        wf = lambda t, w0=w0: np.maximum(w0 * (1 - 0.82 * t ** 1.2), 0.25)          # tapers to the tip
        cE = stroke_cov((H, W), pts, lambda t, wf=wf: wf(t) + 0.3, ss=ss, n=6)
        cC = stroke_cov((H, W), pts, lambda t, wf=wf: wf(t) * 0.8, ss=ss, n=6)
        covE = np.maximum(covE, cE); covC = np.maximum(covC, cC)
    if clip is not None:
        covE *= clip; covC *= clip
    out = paint(img, covE, EDGE, 0.85)
    out = paint(out, covC, CORE, 1.0)
    return out, covE
