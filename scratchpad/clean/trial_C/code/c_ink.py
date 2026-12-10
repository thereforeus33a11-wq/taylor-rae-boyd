"""Trial C, part 3: re-ink dark line work on light paint at 2x from traced centre lines.
Detection: black top-hat (thin dark features) with a light surround. Centre lines: skeleton split
into chains, smoothed along the chain. Widths: half-max width from the distance transform, then
scaled per chain so the line keeps the same total darkness ("weight") as the original.
Colour: the darkest core colour along the chain, de-blurred a little, smoothed along the chain."""
import numpy as np, cv2
from scipy import ndimage as ndi
from scipy.special import erf
from skimage.morphology import skeletonize
from c_base import lum

N8 = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]

def chains_from_skeleton(sk):
    H, W = sk.shape
    nb = ndi.convolve(sk.astype(np.uint8), np.ones((3, 3), np.uint8), mode='constant') - 1
    nb[~sk] = 0
    junction = sk & (nb >= 3)
    body = sk & ~junction
    lab, n = ndi.label(body, structure=np.ones((3, 3)))
    chains = []
    objs = ndi.find_objects(lab)
    for i, sl in enumerate(objs):
        ys, xs = np.where(lab[sl] == i + 1); ys = ys + sl[0].start; xs = xs + sl[1].start
        pts = set(zip(ys.tolist(), xs.tolist()))
        # endpoint: a pixel with <=1 neighbour inside the chain
        def nbrs(p): return [(p[0] + dy, p[1] + dx) for dy, dx in N8 if (p[0] + dy, p[1] + dx) in pts]
        start = next((p for p in pts if len(nbrs(p)) <= 1), next(iter(pts)))
        path = [start]; seen = {start}
        while True:
            cand = [q for q in nbrs(path[-1]) if q not in seen]
            if not cand: break
            # prefer 4-neighbours for a clean walk
            cand.sort(key=lambda q: abs(q[0] - path[-1][0]) + abs(q[1] - path[-1][1]))
            path.append(cand[0]); seen.add(cand[0])
        chains.append(np.array(path, float))
    jy, jx = np.where(junction)
    return chains, np.stack([jy, jx], 1).astype(float) if len(jy) else np.zeros((0, 2))

def smooth_chain(P, s):
    if len(P) < 3: return P
    return np.stack([ndi.gaussian_filter1d(P[:, k], s, mode='nearest') for k in range(P.shape[1])], 1)

def render_strokes(strokes, H, W, SS=4):
    """strokes: list of (points Nx2 in 2x px (y,x), widths N). Returns coverage alpha HxW."""
    can = np.zeros((H * SS, W * SS), np.uint8)
    sh = 4; F = SS * (1 << sh)
    for P, w in strokes:
        for i in range(len(P)):
            c = (int(round((P[i, 1] + 0.5) * F - (1 << sh) / 2 * 0)), int(round((P[i, 0] + 0.5) * F)))
            rr = int(round(max(w[i], 0.3) / 2 * F))
            cv2.circle(can, c, rr, 255, -1, lineType=cv2.LINE_8, shift=sh + 0) if False else None
            cv2.circle(can, (int(round((P[i, 1] + 0.5) * SS * 16)), int(round((P[i, 0] + 0.5) * SS * 16))),
                       int(round(max(w[i], 0.3) / 2 * SS * 16)), 255, -1, cv2.LINE_8, 4)
            if i + 1 < len(P):
                a, b = P[i], P[i + 1]; t = b - a; L = np.hypot(*t)
                if L < 1e-6: continue
                n = np.array([-t[1], t[0]]) / L
                q = np.array([a + n * w[i] / 2, b + n * w[i + 1] / 2, b - n * w[i + 1] / 2, a - n * w[i] / 2])
                qq = np.round((q[:, ::-1] + 0.5) * SS * 16).astype(np.int32)
                cv2.fillConvexPoly(can, qq, 255, cv2.LINE_8, 4)
    return cv2.resize(can.astype(np.float32) / 255., (W, H), interpolation=cv2.INTER_AREA)

def reink(U2, ref2, allow, blur_sigma2x=1.3, r=8, depth_min=60, core_max=115, surround_min=110,
          min_len=2, min_area=30, weight_match=True, return_dbg=False):
    """U2: current 2x image; ref2: clamped cubic 2x of the original (for measuring the lines);
    allow: bool mask at 2x where re-inking is permitted (skin/light-paint areas, not metal)."""
    H, W = U2.shape[:2]
    L = ndi.gaussian_filter(lum(ref2), 0.6)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    clo = cv2.morphologyEx(L, cv2.MORPH_CLOSE, k)
    surround = cv2.GaussianBlur(clo, (0, 0), 1.5)
    bth = clo - L
    peak = ndi.maximum_filter(bth, 5)
    strong = (bth > depth_min) & (L < core_max) & (surround > surround_min) & allow
    # big dark fills (hair, clothes, brows wider than the top-hat) and a margin around them are not line work
    big = cv2.morphologyEx((L < 90).astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 3, 2 * r + 3))) > 0
    big = ndi.binary_dilation(big, iterations=2)
    strong &= ~big
    strong = ndi.binary_opening(strong, iterations=1)
    weak = (bth > 0.45 * depth_min) & (L < core_max + 25) & allow & ~big
    # hysteresis: weak line pixels connected to strong ones
    lab, n = ndi.label(weak, structure=np.ones((3, 3)))
    keep = np.zeros(n + 1, bool); keep[np.unique(lab[strong])] = True; keep[0] = False
    det = keep[lab]
    fwhm = det & (bth > 0.5 * peak)
    fwhm = ndi.binary_closing(fwhm, iterations=1) & det
    lab, n = ndi.label(fwhm, structure=np.ones((3, 3)))
    sizes = ndi.sum(np.ones_like(L), lab, index=np.arange(1, n + 1))
    ok = np.zeros(n + 1, bool); ok[1:] = sizes >= min_area
    fwhm = ok[lab]
    sk = skeletonize(fwhm)
    dt = ndi.distance_transform_edt(fwhm)
    chains, junc = chains_from_skeleton(sk)
    # core colour: darkest colour within 1 px of each skeleton pixel
    Rp = cv2.GaussianBlur(ref2, (0, 0), 0.5)
    Lm = ndi.minimum_filter(lum(Rp), 3)
    strokes = []; meta = []
    for P in chains:
        if len(P) < min_len: continue
        iy, ix = P[:, 0].astype(int), P[:, 1].astype(int)
        w = 2 * dt[iy, ix] - 0.5
        core = np.array([Rp[max(y - 1, 0):y + 2, max(x - 1, 0):x + 2].reshape(-1, 3)[
            lum(Rp[max(y - 1, 0):y + 2, max(x - 1, 0):x + 2].reshape(-1, 3)).argmin()] for y, x in zip(iy, ix)])
        sur = surround[iy, ix]
        Ps = smooth_chain(P, 1.5)
        ws = ndi.gaussian_filter1d(w, 2.0, mode='nearest')
        cs = np.stack([ndi.gaussian_filter1d(core[:, c], 3.0, mode='nearest') for c in range(3)], 1)
        # de-blur: a line of width w blurred by sigma loses contrast by erf(w / (2 sqrt2 sigma))
        ratio = np.clip(erf(np.maximum(ws, 0.5) / (2 * np.sqrt(2) * blur_sigma2x)), 0.9, 1.0)
        lc = lum(cs)
        target = sur - (sur - lc) / ratio
        scale = np.clip(target / np.maximum(lc, 1), 0.6, 1.0)
        cs = cs * scale[:, None]
        strokes.append((Ps, np.maximum(ws, 0.6))); meta.append(cs)
    for jy, jx in junc:
        y, x = int(jy), int(jx)
        if not fwhm[y, x]: continue
        blk = Rp[max(y - 1, 0):y + 2, max(x - 1, 0):x + 2].reshape(-1, 3)
        strokes.append((np.array([[jy, jx]]), np.array([max(2 * dt[y, x] - 0.5, 0.6)]))); meta.append(blk[lum(blk).argmin()][None])
    # weight match per chain: rendered darkness vs original darkness in the chain's zone
    owner = np.full((H, W), -1, int)
    if strokes:
        skm = np.zeros((H, W), int) - 1
        for i, (P, w) in enumerate(strokes):
            skm[P[:, 0].round().astype(int).clip(0, H - 1), P[:, 1].round().astype(int).clip(0, W - 1)] = i
        d, (iy, ix) = ndi.distance_transform_edt(skm < 0, return_indices=True)
        owner = np.where(d < 6, skm[iy, ix], -1)
    colour = np.zeros_like(U2)
    if strokes:
        # per-pixel ink colour: colour of the nearest stroke point
        pts = np.concatenate([P for P, _ in strokes]); cols = np.concatenate(meta)
        canv = np.zeros((H, W), bool); idxmap = np.zeros((H, W), int)
        yy = pts[:, 0].round().astype(int).clip(0, H - 1); xx = pts[:, 1].round().astype(int).clip(0, W - 1)
        canv[yy, xx] = True; idxmap[yy, xx] = np.arange(len(pts))
        _, (iy, ix) = ndi.distance_transform_edt(~canv, return_indices=True)
        colour = cols[idxmap[iy, ix]]
    alpha = render_strokes(strokes, H, W)
    if weight_match and strokes:
        dark_orig = np.clip(surround - L, 0, None) * fwhm_zone(fwhm)
        dark_new = np.clip(surround - lum(colour), 0, None) * alpha
        new_strokes = []
        for i, (P, w) in enumerate(strokes):
            m = owner == i
            a, b = dark_orig[m].sum(), dark_new[m].sum()
            f = np.clip(a / max(b, 1e-3), 0.7, 1.4) if b > 0 else 1.0
            new_strokes.append((P, w * f))
        strokes = new_strokes
        alpha = render_strokes(strokes, H, W)
    # paint under the line: inpaint the zone around the old line
    zone = (ndi.binary_dilation(fwhm, iterations=2) & ndi.binary_dilation(alpha > 0.02, iterations=3)) | (alpha > 0.02)
    zone_in = ndi.binary_dilation(zone, iterations=1)
    U8 = np.clip(U2, 0, 255).astype(np.uint8)
    under = cv2.inpaint(U8, zone_in.astype(np.uint8), 4, cv2.INPAINT_TELEA).astype(np.float32)
    # inpaint only within the zone; feather the zone edge
    zf = ndi.gaussian_filter(zone.astype(np.float32), 0.8)
    paint = U2 * (1 - zf[..., None]) + under * zf[..., None]
    out = paint * (1 - alpha[..., None]) + colour * alpha[..., None]
    if return_dbg:
        return out, dict(det=det, fwhm=fwhm, alpha=alpha, n_chains=len(strokes), zone=zone)
    return out

def fwhm_zone(fwhm):
    return ndi.binary_dilation(fwhm, iterations=3).astype(np.float32)
