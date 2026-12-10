"""Core pieces of Fix B (his-right arm/hand := his-left arm/hand mirrored, dx +2, dy 0).

Frame: his-right is worked mirrored (x_m = 1663 - x), y unchanged. His-left is used as stored.
All functions are pure (arrays in, arrays out); nothing here reads or writes files except load helpers.
"""
import numpy as np
from scipy import ndimage as ndi

W, H = 1664, 2496
LUMA = np.array([0.299, 0.587, 0.114])
DX = 2              # source = his-left shifted 2 px back in the mirrored frame
SEAM_Y0, SEAM_Y1 = 825, 865
EASE_END = 900


def luma(a):
    return a @ LUMA


def smoothstep(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ outline centres per row (subpixel)
def outline_centre(L, y, x, side):
    """Darkest point of the cel line next to a skin-run edge (parabolic sub-pixel)."""
    xs = np.arange(x - 6, x + 2) if side == 'f' else np.arange(x - 1, x + 7)
    v = L[y, xs]
    i = int(np.argmin(v))
    off = 0.0
    if 0 < i < len(v) - 1:
        a, b, c = v[i - 1], v[i], v[i + 1]
        d = a - 2 * b + c
        if d > 0:
            off = 0.5 * (a - c) / d
    return float(xs[i] + off)


def front_skin_edge(L, y, x0, thr=140.0):
    """Sub-pixel x where the row's luma rises through thr into the arm skin (scanning right from x0-7)."""
    v = L[y, x0 - 7:x0 + 4]
    best = None
    for i in range(1, len(v)):
        if v[i - 1] < thr <= v[i]:
            best = float(x0 - 7 + i - 1 + (thr - v[i - 1]) / (v[i] - v[i - 1]))   # last rise before the skin
    return best if best is not None else float(x0)


def edges_rows(L, arm, ys, dx=0, sigma=1.5):
    f = np.array([front_skin_edge(L, y, arm[y][0]) for y in ys]) + dx
    b = np.array([outline_centre(L, y, arm[y][1], 'b') for y in ys]) + dx
    return ndi.gaussian_filter1d(f, sigma, mode='nearest'), ndi.gaussian_filter1d(b, sigma, mode='nearest')


# ------------------------------------------------------------------ source matte (his-left frame)
def core_mask(arm, hand, y_from, L=None, dark=20, r2=6):
    """Arm runs from y_from down plus the hand mask, closed (r 3) and hole-filled. With L: notches in the hand mask
    narrower than 2*r2 that hold only glove/outline-dark px (luma < dark) are added too (the hand mask can miss a
    corner of the black glove; an open notch is not a hole, so fill_holes alone keeps it out)."""
    m = np.zeros((H, W), bool)
    for y, (x0, x1) in arm.items():
        if y >= y_from:
            m[y, x0:x1 + 1] = True
    m |= hand
    m[:y_from] = False
    r = 3
    yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
    disk = (yy ** 2 + xx ** 2) <= r * r + 1
    pad = np.pad(m, r + 2)
    pad = ndi.binary_closing(pad, structure=disk)
    m = ndi.binary_fill_holes(pad[r + 2:-r - 2, r + 2:-r - 2])
    m[:y_from] = False
    if L is not None:
        yy, xx = np.mgrid[-r2:r2 + 1, -r2:r2 + 1]
        d2 = (yy ** 2 + xx ** 2) <= r2 * r2 + 1
        cl = ndi.binary_closing(np.pad(m, r2 + 2), structure=d2)[r2 + 2:-r2 - 2, r2 + 2:-r2 - 2]
        add = cl & ~m & (L < dark)
        add[~hand.any(1)] = False
        m = ndi.binary_fill_holes(m | add)
        m[:y_from] = False
        core_mask.added = int(add.sum())
    return m


def source_matte(A, K, band=6, ring=(6, 10), neutral_rows=None, front_edge_limit=None):
    """Alpha of the arm/hand incl. its cel line, and the source surround colour under the line's anti-alias.

    alpha = 1 on the core K and on the line up to its darkest ridge; outside the ridge alpha comes from the
    luma between the line core and the source surround (rule 4), or a 2 px geometric fall-off where the
    surround is as dark as the line (denim, glove). Returns alpha, Ssrc (H, W, 3), D (distance outside K)."""
    L = luma(A)
    # peel K boundary px that lie outside the drawn outline: lighter than a dark K neighbour (8-conn) by > 12 and
    # close to the local non-K surround (the hand mask holds 1-2 px of denim in places); up to 3 passes
    fp8 = np.ones((3, 3), bool); fp8[1, 1] = False
    nk = (~K).astype(float)
    LSq = ndi.gaussian_filter(L * nk, 3.0) / np.maximum(ndi.gaussian_filter(nk, 3.0), 1e-6)
    peel = np.zeros_like(K)
    for _ in range(3):
        bnd = K & ~ndi.binary_erosion(K)
        nmin = ndi.minimum_filter(np.where(K, L, 999.0), footprint=fp8)
        pk = bnd & (L > nmin + 12) & (nmin < 40) & (np.abs(L - LSq) < 12)
        pk[:911] = False
        if not pk.any():
            break
        peel |= pk
        K = K & ~pk
    D = ndi.distance_transform_edt(~K)
    inband = (D > 0) & (D <= band)
    rg = (D >= ring[0]) & (D <= ring[1])
    # surround: normalised convolution of the ring pixels
    w = ndi.gaussian_filter(rg.astype(float), 3.0)
    S = np.stack([ndi.gaussian_filter(A[..., c] * rg, 3.0) for c in range(3)], -1)
    with np.errstate(invalid='ignore', divide='ignore'):
        S = S / w[..., None]
    # widen to cover band pixels where the ring weight is tiny
    bad = ~(w > 1e-3)
    if bad.any():
        idx = ndi.distance_transform_edt(bad, return_distances=False, return_indices=True)
        S = S[idx[0], idx[1]]
    LS = luma(S)
    # ridge of the line: walking out from the nearest core px along the normal, the darkest point (<= 3 px out)
    Lb = np.where(inband, L, 999.0)
    Lmin = ndi.minimum_filter(Lb, size=7)
    _, (iy_, ix_) = ndi.distance_transform_edt(~K, return_indices=True)
    ys, xs = np.where(inband)
    qy, qx = iy_[ys, xs].astype(float), ix_[ys, xs].astype(float)
    dy, dx = ys - qy, xs - qx
    nrm = np.hypot(dy, dx)
    nrm[nrm == 0] = 1
    uy, ux = dy / nrm, dx / nrm
    ts = np.arange(1, 7)
    prof = np.stack([ndi.map_coordinates(L, [qy + uy * t, qx + ux * t], order=1) for t in ts], 1)
    rD = np.zeros_like(D)
    # a ridge counts only if it is a drawn line: clearly darker than the surround (else the core already
    # holds the line and the ray only finds texture)
    real = (prof.min(1) < LS[ys, xs] - 10) & (prof.min(1) < 0.6 * LS[ys, xs])
    rD[ys, xs] = np.where(real, np.minimum(ts[np.argmin(prof, 1)], 3.0), 0.0)
    alpha = np.zeros((H, W))
    alpha[K] = 1.0
    con = LS - Lmin
    a_l = np.clip((LS - L) / np.maximum(con, 1e-3), 0, 1)
    a_g = np.clip(1.0 - (D - rD) / 2.0, 0, 1)
    hi = con >= 14
    # between the core and the line's ridge the px belongs to the arm
    # (not px clearly lighter than the dark line px of K they touch: those lie outside the outline)
    Lnk = L[iy_, ix_]
    notline = (L > Lnk + 15) & (Lnk < 40)
    inner = (D <= rD + 0.5) & ~notline
    a = np.where(inner, 1.0, np.where(hi, a_l, a_g))
    a = np.where(D > rD + 3, 0.0, a)
    alpha[inband] = a[inband]
    # arm skin over DARK denim (rows 1000+): luma cannot separate the maroon cel line from the denim, but redness
    # can (denim R-G ~ 2, line R-G up to ~30). alpha = (RG - RG_surround) / (RG_line - RG_surround), RG_line the
    # local max of the line's redness; only band px whose nearest core px is arm skin (not the black glove).
    RG = A[..., 0] - A[..., 1]
    RGs = S[..., 0] - S[..., 1]
    skinA = (A[..., 0] > 120) & (A[..., 0] - A[..., 2] > 18) & (L > 85)
    near_skin = skinA[iy_, ix_]
    dark = inband & (LS < 70) & near_skin & (np.arange(H) >= 1000)[:, None] & (D <= 5)
    if dark.any():
        RGline = ndi.maximum_filter(np.where(inband & (L < 110), RG, -99.0), size=7)
        ar = np.clip((RG - RGs) / np.maximum(RGline - RGs, 8.0), 0, 1)
        # between the core and the line's reddest px the px is arm
        alpha[dark] = ar[dark]
    self_dark_px = int(dark.sum())
    # suppress faint far-out values (source texture, not line)
    alpha[(alpha < 0.12) & ~K] = 0
    if neutral_rows is not None:
        # front line where it meets the black tee (and background seen through its frayed hem): the maroon line
        # mixes with a NEUTRAL partner (tee black or background grey), so alpha comes from its redness, the
        # partner colour is the nearest neutral px on the row, and neutral px are not part of the arm
        y0, y1 = neutral_rows
        RG = A[..., 0] - A[..., 1]
        for y in range(y0, y1 + 1):
            ks = np.where(K[y])[0]
            if len(ks) == 0:
                continue
            xf = ks.min()
            xs = np.arange(xf - 7, xf)
            rgl = [RG[y, x] for x in xs if L[y, x] < 100]
            RGl = max(max(rgl) if rgl else 0, 30.0)
            for x in xs:
                if RG[y, x] < 10:
                    alpha[y, x] = 0.0
                    continue
                alpha[y, x] = float(np.clip((RG[y, x] - 4) / (RGl - 4), 0, 1))
                for xx in range(x - 1, x - 9, -1):
                    if abs(RG[y, xx]) < 10:
                        S[y, x] = A[y, xx]
                        break
    # outer extent of the front line: nothing further than 5 px before the skin edge belongs to the arm
    # (keeps contour lines that touch the arm line, e.g. the waist contour, out of the transplant)
    if front_edge_limit is not None:
        for y, xe in front_edge_limit.items():
            lim = 4 if 970 <= y <= 1000 else 5   # tighter where his-left's waist contour meets the arm line
            alpha[y, :max(int(np.floor(xe - lim)), 0)] = 0.0
    return alpha, S, D, rD, int(peel.sum())


# ------------------------------------------------------------------ warp (junction rows) + shift
def build_maps(fR, bR, fS, bS, ys):
    """Per-row target edges: his-right's on rows <= SEAM_Y1, easing to the source's own by EASE_END."""
    out = {}
    of = {y: fR[i] - fS[i] for i, y in enumerate(ys)}
    ob = {y: bR[i] - bS[i] for i, y in enumerate(ys)}
    for i, y in enumerate(ys):
        if y <= SEAM_Y1:
            tf, tb = fR[i], bR[i]
        else:
            s = 1 - smoothstep((y - SEAM_Y1) / (EASE_END - SEAM_Y1))
            tf, tb = fS[i] + s * of[SEAM_Y1], bS[i] + s * ob[SEAM_Y1]
        out[y] = (tf, tb, fS[i], bS[i])
    return out


def warp_rows(img, maps, y0, y1):
    """img: his-left-frame array (H, W[, C]); returns rows y0..y1 of the target-frame (mirrored his-right) array.
    Target x -> source-frame x: piecewise linear (edges matched), outside edges a constant offset; then the
    source frame is his-left at x - DX."""
    xs = np.arange(W, dtype=float)
    out = {}
    for y in range(y0, y1 + 1):
        tf, tb, sf, sb = maps[y]
        sx = np.where(xs < tf, xs + (sf - tf),
                      np.where(xs > tb, xs + (sb - tb), sf + (xs - tf) * (sb - sf) / (tb - tf)))
        lx = sx - DX  # his-left x
        x0 = np.clip(np.floor(lx).astype(int), 0, W - 2)
        t = np.clip(lx - x0, 0, 1)
        row = img[y]
        if row.ndim == 1:
            out[y] = row[x0] * (1 - t) + row[x0 + 1] * t
        else:
            out[y] = row[x0] * (1 - t)[:, None] + row[x0 + 1] * t[:, None]
    return out


def to_target(img, maps, wy0=SEAM_Y0 - 5, wy1=EASE_END):
    """Shift his-left-frame array +DX (rigid, integer) and apply the junction warp on rows wy0..wy1."""
    out = np.zeros_like(img)
    out[:, DX:] = img[:, :-DX]
    rows = warp_rows(img, maps, wy0, wy1)
    for y, r in rows.items():
        out[y] = r
    return out


# ------------------------------------------------------------------ seam (min-difference path across the arm)
def find_seam(B, Sw, fR, bR, ys, y0=SEAM_Y0, y1=SEAM_Y1, pad=4):
    xa = int(np.floor(min(fR[(ys >= y0) & (ys <= y1)]))) - pad
    xb = int(np.ceil(max(bR[(ys >= y0) & (ys <= y1)]))) + pad
    d = ((B[y0:y1 + 1, xa:xb + 1] - Sw[y0:y1 + 1, xa:xb + 1]) ** 2).sum(-1)
    d = ndi.uniform_filter(d, 3)
    n_r, n_c = d.shape
    cost = d.copy()
    back = np.zeros_like(d, dtype=int)
    for c in range(1, n_c):
        prev = cost[:, c - 1]
        cand = np.stack([np.r_[np.inf, prev[:-1]], prev, np.r_[prev[1:], np.inf]])
        k = np.argmin(cand, 0)
        cost[:, c] += cand[k, np.arange(n_r)]
        back[:, c] = k - 1
    r = int(np.argmin(cost[:, -1]))
    path = np.zeros(n_c, int)
    for c in range(n_c - 1, -1, -1):
        path[c] = r
        r = r + back[r, c] if c > 0 else r
    seam = {xa + c: y0 + path[c] for c in range(n_c)}
    return seam, (xa, xb)
