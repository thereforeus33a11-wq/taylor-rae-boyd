"""vecline.py: re-vectorise the ink strokes inside a region (fingers, toes, nails, glove hems, strap edges).

revector(img, region, ...) -> (out, change)
  1. ink coverage alpha from luma relative to the local non-ink colour;
  2. skeleton of the ink -> graph paths between end points / junctions; short spurs pruned;
  3. each path smoothed (Gaussian on its coordinates, junction ends pinned), its width profile measured
     (2 x distance-to-edge on the skeleton) and smoothed, capped at `target_w` (thin strokes keep their width),
     free ends tapered;
  4. the new strokes are rendered supersampled (4x) as the union of discs along the dense path;
  5. old ink pixels the new strokes do not cover are refilled by membrane interpolation from the surrounding
     non-ink pixels (no blur), then the new ink is composited on top.
Pixels outside `region` (and inside `protect`) never change.
"""
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from skimage.morphology import skeletonize

import sys
sys.path.insert(0, "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/tools")
import clean as cleanmod  # noqa: E402
from common import luma  # noqa: E402

NB = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]


def trace_paths(sk):
    """Paths (lists of (y, x)) between nodes (degree != 2) of an 8-connected skeleton; closed loops too."""
    H, W = sk.shape
    pad = np.pad(sk, 1)
    deg = sum(np.roll(np.roll(pad, dy, 0), dx, 1) for dy, dx in NB)[1:-1, 1:-1] * sk
    nodes = sk & (deg != 2)
    visited_edge = set()
    paths = []

    def nbrs(y, x):
        for dy, dx in NB:
            yy, xx = y + dy, x + dx
            if 0 <= yy < H and 0 <= xx < W and sk[yy, xx]:
                yield yy, xx

    ys, xs = np.nonzero(nodes)
    for y, x in zip(ys, xs):
        for n in nbrs(y, x):
            e = ((y, x), n)
            if e in visited_edge:
                continue
            path = [(y, x), n]
            visited_edge.add(e)
            visited_edge.add((n, (y, x)))
            prev, cur = (y, x), n
            while not nodes[cur]:
                nxt = None
                for m in nbrs(*cur):
                    if m != prev and (cur, m) not in visited_edge:
                        # prefer 4-neighbours to avoid diagonal shortcuts doubling back
                        if nxt is None or (abs(m[0] - cur[0]) + abs(m[1] - cur[1]) == 1):
                            nxt = m
                if nxt is None:
                    break
                visited_edge.add((cur, nxt))
                visited_edge.add((nxt, cur))
                prev, cur = cur, nxt
                path.append(cur)
            paths.append(path)
    # closed loops without nodes
    rest = sk & ~nodes
    seen = np.zeros_like(sk)
    for p in paths:
        for (y, x) in p:
            seen[y, x] = True
    lab, n = ndi.label(rest & ~seen, structure=np.ones((3, 3)))
    for j in range(1, n + 1):
        yy, xx = np.nonzero(lab == j)
        if len(yy) < 6:
            continue
        start = (yy[0], xx[0])
        path = [start]
        prev, cur = None, start
        while True:
            nxt = None
            for m in nbrs(*cur):
                if m != prev and m not in path[-3:] and lab[m] == j:
                    nxt = m
                    break
            if nxt is None or nxt == start:
                break
            path.append(nxt)
            prev, cur = cur, nxt
            if len(path) > 5000:
                break
        path.append(start)
        paths.append(path)
    return paths, nodes, deg


def gsm(a, s, pin0, pin1):
    if s <= 0 or len(a) < 4:
        return a.copy()
    pad = int(3 * s) + 1
    pw = ((pad, pad), (0, 0)) if a.ndim == 2 else (pad, pad)
    ap = np.pad(a, pw, mode="reflect", reflect_type="odd")
    out = ndi.gaussian_filter1d(ap, s, axis=0, mode="nearest")[pad:-pad]
    n = len(a)
    if pin0:
        w = np.clip(np.arange(n) / (2.5 * s), 0, 1)[:, None] if a.ndim == 2 else np.clip(np.arange(n) / (2.5 * s), 0, 1)
        out = a[:1] * (1 - w) + out * w if a.ndim == 2 else a[0] * (1 - w) + out * w
    if pin1:
        w = np.clip(np.arange(n)[::-1] / (2.5 * s), 0, 1)[:, None] if a.ndim == 2 else np.clip(np.arange(n)[::-1] / (2.5 * s), 0, 1)
        out = a[-1:] * (1 - w) + out * w if a.ndim == 2 else a[-1] * (1 - w) + out * w
    return out


def revector(img, region, target_w=2.8, smooth=2.0, wsmooth=3.0, ink_col=None, protect=None, ink_level=100,
             min_spur=5, tip_frac=0.55, tip_len=6.0, ss=4, wscale=1.0, keep_thin=True, wmin=1.2, debug=None, max_chroma=45):
    img = img.astype(np.float32)
    H, W = img.shape[:2]
    ys, xs = np.nonzero(region)
    pad = 10
    x0, x1 = max(0, xs.min() - pad), min(W, xs.max() + pad + 1)
    y0, y1 = max(0, ys.min() - pad), min(H, ys.max() + pad + 1)
    sub = img[y0:y1, x0:x1]
    reg = region[y0:y1, x0:x1]
    L = luma(sub)
    chrom = sub.max(-1) - sub.min(-1)
    core = (L < ink_level) & (chrom < max_chroma)
    # local non-ink reference luma
    nonink = ~ndi.binary_dilation(core, iterations=2)
    Lref = np.where(nonink, L, np.nan)
    from scipy.ndimage import generic_filter  # noqa: F401
    # fast local mean of non-ink luma
    num = ndi.uniform_filter(np.where(nonink, L, 0), 15)
    den = ndi.uniform_filter(nonink.astype(float), 15)
    Lbg = np.where(den > 0.02, num / np.maximum(den, 1e-6), 180.0)
    if ink_col is None:
        cc = sub[core & reg]
        ink_col = np.median(cc[luma(cc) <= np.percentile(luma(cc), 30)], 0) if len(cc) else np.array([14, 8, 9], np.float32)
    ink_col = np.asarray(ink_col, np.float32)
    Lk = float(luma(ink_col[None])[0])
    alpha = np.clip((Lbg - L) / np.maximum(Lbg - Lk, 30), 0, 1)
    near = ndi.binary_dilation(core, iterations=2)
    alpha = np.where(near, alpha, 0)
    M = (alpha > 0.5) & reg
    M = ndi.binary_opening(M, structure=np.ones((2, 2))) | (M & core)
    dt = ndi.distance_transform_edt(M)
    sk = skeletonize(M)
    paths, nodes, deg = trace_paths(sk)
    # prune spurs: paths with a free end shorter than min_spur
    endpt = sk & (deg == 1)
    keep_paths = []
    for p in paths:
        e0 = endpt[p[0]]
        e1 = endpt[p[-1]]
        if (e0 ^ e1) and len(p) < min_spur:
            continue
        if e0 and e1 and len(p) < 3:
            continue
        keep_paths.append(p)
    dense, wd = [], []
    for p in keep_paths:
        P = np.array([(x, y) for (y, x) in p], float)
        wv = np.array([2.0 * dt[y, x] - 0.6 for (y, x) in p], float)
        closed = len(p) > 3 and p[0] == p[-1]
        free0 = endpt[p[0]] and not closed
        free1 = endpt[p[-1]] and not closed
        Ps = gsm(P, smooth, not free0 and not closed, not free1 and not closed)
        ws = gsm(wv, wsmooth, False, False)
        if keep_thin:
            wn = np.minimum(ws * wscale, target_w)
        else:
            wn = np.full_like(ws, target_w)
        wn = np.maximum(wn, wmin)
        # extend free ends by about half the old width so the tip is where it was
        def extend(Pa, wa, at_start):
            if len(Pa) < 3:
                return Pa, wa
            if at_start:
                t = Pa[0] - Pa[min(3, len(Pa) - 1)]
            else:
                t = Pa[-1] - Pa[max(0, len(Pa) - 4)]
            t /= max(np.hypot(*t), 1e-6)
            e = float(np.clip((wv[0] if at_start else wv[-1]) * 0.5, 0.5, 2.5))
            ext = (Pa[0] if at_start else Pa[-1]) + t * np.linspace(0.5, e, 3)[:, None]
            we = np.full(3, wa[0] if at_start else wa[-1])
            if at_start:
                return np.vstack([ext[::-1], Pa]), np.concatenate([we, wa])
            return np.vstack([Pa, ext]), np.concatenate([wa, we])
        if free0:
            Ps, wn = extend(Ps, wn, True)
        if free1:
            Ps, wn = extend(Ps, wn, False)
        # tapers at free ends
        s_ = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(Ps, axis=0).T))])
        tap = np.ones(len(Ps))
        if free0:
            tap = np.minimum(tap, tip_frac + (1 - tip_frac) * np.clip(s_ / tip_len, 0, 1))
        if free1:
            tap = np.minimum(tap, tip_frac + (1 - tip_frac) * np.clip((s_[-1] - s_) / tip_len, 0, 1))
        wn = wn * tap
        # densify to 0.25 px
        if len(Ps) >= 2:
            sd = np.arange(0, s_[-1] + 1e-9, 0.25)
            D = np.column_stack([np.interp(sd, s_, Ps[:, 0]), np.interp(sd, s_, Ps[:, 1])])
            dense.append(D)
            wd.append(np.interp(sd, s_, wn))
    if not dense:
        return img.copy(), np.zeros((H, W), bool)
    D = np.vstack(dense)
    Wd = np.concatenate(wd)
    if debug is not None:
        debug["Wd"] = (np.nanmin(Wd), np.nanmax(Wd), int(np.isnan(Wd).sum()), D.min(0).tolist(), D.max(0).tolist())
    rh, rw = y1 - y0, x1 - x0
    gx = -0.5 + (np.arange(rw * ss) + 0.5) / ss
    gy = -0.5 + (np.arange(rh * ss) + 0.5) / ss
    GX, GY = np.meshgrid(gx, gy)
    G = np.column_stack([GX.ravel(), GY.ravel()])
    tree = cKDTree(D)
    # union of discs: inside if any dense sample within its radius; query a few neighbours
    dist, k = tree.query(G, k=6, distance_upper_bound=float(Wd.max()) / 2 + 1)
    kk = np.where(np.isfinite(dist), k, 0)
    rad = Wd[kk] / 2.0
    inside = (np.isfinite(dist) & (dist <= rad)).any(1)
    A = inside.reshape(rh * ss, rw * ss).reshape(rh, ss, rw, ss).mean((1, 3))
    # refill old ink not covered by the new strokes
    old = (alpha > 0.08) & reg & ndi.binary_dilation(core, iterations=1)
    hole = old & (A < 0.999)
    known = reg | ndi.binary_dilation(reg, iterations=3)
    known &= ~ndi.binary_dilation(old, iterations=1)
    base = sub.astype(np.float64)
    filled = base.copy()
    if hole.any():
        four = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], bool)
        lab, n = ndi.label(hole, structure=four)
        touch = ndi.binary_dilation(known & ~hole, structure=four) & hole
        okc = np.zeros(n + 1, bool)
        okc[np.unique(lab[touch])] = True
        for j in np.nonzero(~okc[1:])[0] + 1:
            comp = lab == j
            known |= ndi.binary_dilation(comp, structure=four) & ~hole
        f = cleanmod.membrane_fill(base, hole, known)
        filled[hole] = f[hole]
    out_sub = filled * (1 - A[..., None]) + ink_col[None, None, :] * A[..., None]
    zone = reg & ((A > 0) | hole)
    res = sub.copy()
    res[zone] = out_sub[zone]
    out = img.copy()
    out[y0:y1, x0:x1] = res
    out = np.clip(np.rint(out), 0, 255)
    if protect is not None:
        out[protect] = img[protect]
    change = (out != np.rint(img)).any(-1)
    if debug is not None:
        debug.update(dict(paths=keep_paths, roi=(x0, y0, x1, y1), A=A, alpha=alpha))
    return out.astype(np.float32), change
