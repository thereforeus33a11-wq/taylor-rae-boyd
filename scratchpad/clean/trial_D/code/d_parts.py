"""Trial D parts: model-base blend, ink-weight lock, along-stroke line clean, metal with model interiors."""
import sys, numpy as np, cv2
from scipy import ndimage as ndi
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean/trial_C/code')
from c_base import lum, gate_map, clamped_up, clamped_unsharp
from c_metal import cover, draw_ellipse, fit_colour, highlights
from c_metal2 import item_alpha

def ss(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def up2(m, interp=cv2.INTER_LINEAR):
    h, w = m.shape[:2]
    return cv2.resize(m.astype(np.float32), (w * 2, h * 2), interpolation=interp)

# ---------------------------------------------------------------- 1. base
def cugan_weight(win1, protect1):
    """1x map, 0-1: where CUGAN is used (near strong edges and on dark line work); swin elsewhere.
    protect1: 1x float map (0-1) of zones where CUGAN is kept off (trial A: tee hem, belt top, navel)."""
    L1 = lum(win1)
    g = gate_map(L1, 45, 70, 6, 12, 1)                       # strong edges (same gate as C's sharpen)
    d = ndi.distance_transform_edt(g < 0.5)
    w_edge = 1 - ss(d, 1.5, 3.0)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    bth = cv2.morphologyEx(L1.astype(np.float32), cv2.MORPH_CLOSE, k) - L1
    lines = (bth > 40) & (L1 < 140)                            # dark line work (lids, lashes, creases)
    w_line = ndi.gaussian_filter(ndi.binary_dilation(lines, iterations=1).astype(np.float32), 0.8)
    # dark clothing (belt, jeans, boots): their edges are dark on dark, under C's 45-level gate
    dark = ndi.gaussian_filter((ndi.gaussian_filter(L1, 2) < 85).astype(np.float32), 1.5)
    gd = gate_map(L1, 14, 30, 2, 5, 1) * dark
    w_dark = 1 - ss(ndi.distance_transform_edt(gd < 0.5), 1.5, 3.0)
    w = np.maximum(np.maximum(w_edge, w_dark), np.clip(w_line * 1.5, 0, 1))
    w = ndi.gaussian_filter(w, 0.7)
    return np.clip(w, 0, 1) * (1 - protect1)

def blend_base(cug2, swn2, w1):
    w2 = up2(w1)[..., None]
    return cug2 * w2 + swn2 * (1 - w2), w2[..., 0]

# ---------------------------------------------------------------- 2. ink-weight lock
def surround_colour(R, inkmask, sig):
    wgt = (~inkmask).astype(np.float32)
    num = cv2.GaussianBlur(R * wgt[..., None], (0, 0), sig); den = cv2.GaussianBlur(wgt, (0, 0), sig)[..., None]
    return num / np.maximum(den, 1e-3), den[..., 0]

def ink_lock(R, ref2, sig=3.0, r=5, lo=0.6, hi=1.35, allow=None):
    """Scale each dark line's depth (below its light surround) so the line's darkness, summed over a
    ~1.5 px (1x) neighbourhood, matches the original's. Changes line weight only, not line position."""
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    LR, LO = lum(R), lum(ref2)
    DR = np.clip(cv2.morphologyEx(LR, cv2.MORPH_CLOSE, k) - LR, 0, None)
    DO = np.clip(cv2.morphologyEx(LO, cv2.MORPH_CLOSE, k) - LO, 0, None)
    gR = cv2.GaussianBlur(DR, (0, 0), sig); gO = cv2.GaussianBlur(DO, (0, 0), sig)
    ratio = np.clip((gO + 3) / (gR + 3), lo, hi)
    act = ss(DR, 6, 16) * ss(gR, 4, 10)
    if allow is not None: act = act * allow
    ratio = 1 + (ratio - 1) * act
    S, den = surround_colour(R, DR > 6, sig * 1.5)
    S = np.where(den[..., None] > 0.05, S, R)
    out = S - (S - R) * ratio[..., None]
    # never past the darkest/lightest of the original's local range (no new extremes)
    kk = np.ones((5, 5), np.uint8)
    lo_ = np.minimum(cv2.erode(R, kk), cv2.erode(ref2, kk)); hi_ = np.maximum(cv2.dilate(R, kk), cv2.dilate(ref2, kk))
    return np.clip(out, lo_, hi_), ratio

# ---------------------------------------------------------------- 3. along-stroke line clean ("re-ink")
def along_stroke(R, mask, sig_t=2.0, sig_along=1.6, n=4):
    """Average each line pixel along the local stroke direction (structure tensor), so lumps, dashes and
    blobs along a line even out while the cross-section (its crispness and width) is untouched.
    mask: 0-1 map at 2x where it applies. Coherence gates it off at junctions and in flat paint."""
    L = ndi.gaussian_filter(lum(R), 0.8)
    gy, gx = np.gradient(L)
    Jxx = ndi.gaussian_filter(gx * gx, sig_t); Jyy = ndi.gaussian_filter(gy * gy, sig_t); Jxy = ndi.gaussian_filter(gx * gy, sig_t)
    tr = Jxx + Jyy; det = np.sqrt((Jxx - Jyy) ** 2 + 4 * Jxy ** 2)
    coh = det / (tr + 1e-3)
    th = 0.5 * np.arctan2(2 * Jxy, Jxx - Jyy)          # gradient direction; stroke runs across it
    tx, ty = -np.sin(th), np.cos(th)
    H, W = L.shape; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    acc = np.zeros_like(R); wsum = 0.0
    for i in range(-n, n + 1):
        wt = np.exp(-0.5 * (i * 0.5 / sig_along) ** 2); t = i * 0.5
        ys, xs = yy + ty * t, xx + tx * t
        smp = np.stack([cv2.remap(R[..., c], xs, ys, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) for c in range(3)], -1)
        acc += wt * smp; wsum += wt
    A = acc / wsum
    g = mask * ss(coh, 0.55, 0.8) * ss(np.sqrt(tr), 3, 8)
    return R * (1 - g[..., None]) + A * g[..., None], g

def line_mask(R, ref2, r=5):
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    LO = lum(ref2); DO = cv2.morphologyEx(LO, cv2.MORPH_CLOSE, k) - LO
    m = (DO > 25) & (LO < 150)
    m = ndi.binary_dilation(m, iterations=2)
    return ndi.gaussian_filter(m.astype(np.float32), 1.0)

# ---------------------------------------------------------------- 4. metal: C geometry, model interiors
def metal(R, ref2, srcs, items, ox, oy):
    """R: current 2x image; srcs: dict name->2x image for interiors ('cugan', 'swin');
    items: C's geometry (final 1x coords) with extra key 'src'. Returns out, infos, zone, alpha."""
    H, W = R.shape[:2]
    built = []; infos = []; zone_all = np.zeros((H, W), bool)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    for it in items:
        a = item_alpha(it, H, W, ox, oy)
        inside = a > 0.5
        dist = ndi.distance_transform_edt(inside)
        trusted = dist >= it.get('trust', 2.0)
        if trusted.sum() < 6: trusted = dist >= 1
        _, (iy, ix) = ndi.distance_transform_edt(~trusted, return_indices=True)
        src = srcs[it.get('src', 'cugan')]
        col = src[iy, ix]                       # interior pushed out to the new clean edge
        col = cv2.GaussianBlur(col, (0, 0), it.get('smooth', 0.6))
        if it.get('neutral'):
            Lc = lum(col)[..., None]; col = Lc * 0.65 + col * 0.35
        cy, cx = ndi.center_of_mass(inside); s = np.sqrt(inside.sum() / np.pi) + 1e-3
        u, v = (xx - cx) / s, (yy - cy) / s; one = np.ones_like(u)
        L = lum(ref2); fm = inside & (dist >= 1)
        excl = fm & (L > np.percentile(L[fm], 90) + 4) if fm.sum() > 10 else np.zeros_like(fm)
        fit, _ = fit_colour(ref2, fm if fm.sum() > 10 else inside, [one, u, v, u * u, v * v, u * v], excl)
        hls = highlights(ref2, inside & (dist >= 0.5), lum(fit), max_n=it.get('n_hl', 1), min_peak=it.get('hl_min', 14))
        # highlight: the art's own bright shape (from the model interior, above the smooth body fit),
        # kept at its size and shape but given a crisp edge (a short ramp instead of a smear)
        # measured on the model's own interior before the push-out, so a highlight that runs along the
        # item's edge (choker inner spikes) is kept
        Ls = ndi.gaussian_filter(lum(np.where(inside[..., None], src, col)), 0.5)
        fitS, _ = fit_colour(col, fm if fm.sum() > 10 else inside, [one, u, v, u * u, v * v, u * v],
                             fm & (Ls > np.percentile(Ls[fm], 90) + 4) if fm.sum() > 10 else np.zeros_like(fm))
        dl = np.where(inside, Ls - lum(fitS), 0)
        hl_a = np.zeros((H, W), np.float32)
        for (c, axes, ang, hc) in hls:
            near = cover(draw_ellipse(c, (axes[0] / 2 + 4, axes[1] / 2 + 4), ang), H, W) > 0
            lb_, n_ = ndi.label((dl > 0) & near & inside)
            if n_ == 0: continue
            pk = dl[near & inside].max()
            if pk < 8: continue
            m = ss(dl, 0.40 * pk, 0.62 * pk) * near * a
            m = ndi.gaussian_filter(m, 0.3)
            reg = m > 0.5
            if reg.sum() < 1: continue
            # same total light as the art's highlight (no brighter, no bigger): lift spread over the crisp shape
            zone_h = near & inside & (dl > 0)
            lift = float(dl[zone_h].sum()) / max(float(m.sum()), 1e-3)
            hcol = np.clip(fitS[reg].mean(0) + lift, 0, 255)
            hcol = np.minimum(hcol, np.percentile(col[reg], 95, axis=0) + 10)
            col = col * (1 - m[..., None]) + hcol * m[..., None]
            hl_a = np.maximum(hl_a, m)
        zone = ndi.binary_dilation(a > 0.01, iterations=it.get('halo', 3))
        zone_all |= zone
        built.append((a, col))
        info = {k: v for k, v in it.items()}
        info['highlights_1x'] = [[round(c[0] / 2 + ox, 1), round(c[1] / 2 + oy, 1), round(ax_[0] / 2, 2), round(ax_[1] / 2, 2)] for c, ax_, _, _ in hls]
        info['area_1x'] = round(float(a.sum()) / 4, 1)
        infos.append(info)
    if not built: return R, infos, zone_all, np.zeros((H, W), np.float32)
    alpha_all = np.max(np.stack([a for a, _ in built]), 0)
    U8 = np.clip(R, 0, 255).astype(np.uint8)
    ring = zone_all & (alpha_all < 0.999)
    under = cv2.inpaint(U8, ndi.binary_dilation(ring, iterations=1).astype(np.uint8), 5, cv2.INPAINT_TELEA).astype(np.float32)
    zf = ndi.gaussian_filter(ring.astype(np.float32), 0.7)[..., None]
    out = R * (1 - zf) + under * zf
    for a, c in built:
        out = out * (1 - a[..., None]) + c * a[..., None]
    return out, infos, zone_all, alpha_all

# ---------------------------------------------------------------- 5. dark-on-dark seams
def seam_sharpen(R, win1, amt=2.5):
    """halo-free (clamped) sharpen of low-contrast detail inside dark clothing (tee, jeans, boots),
    where C's light-surround re-ink could not reach."""
    L1 = lum(win1)
    dark = ndi.binary_erosion(ndi.gaussian_filter(L1, 2) < 85, iterations=3)
    strong = ndi.binary_dilation(gate_map(L1, 35, 60, 5, 10, 1) > 0.3, iterations=2)
    dark = ndi.gaussian_filter((dark & ~strong).astype(np.float32), 1.0)
    g = gate_map(L1, 10, 25, 2, 6, 1) * dark
    return clamped_unsharp(R, up2(g), 1.0, amt, 1, 2)

# ---------------------------------------------------------------- C's edge re-render, transition pixels only
from c_edges import minmax_colour
def rerender_edges_t(U2, ref2, gate_extra, r, c_lo=45, c_hi=75, sig_along=1.0, ramp=1.1):
    """C's two-colour edge re-render, but only the transition pixels are replaced. C also repainted the
    plateau beside the edge with a far-away (lighter / darker) colour, which drew a thin fringe line
    along three-colour edges (tee hem, belt top)."""
    R = cv2.GaussianBlur(ref2, (0, 0), 0.7)
    clo, chi, llo, lhi = minmax_colour(R, r)
    clo = cv2.GaussianBlur(clo, (0, 0), 1.5); chi = cv2.GaussianBlur(chi, (0, 0), 1.5)
    d = chi - clo; dd = (d * d).sum(-1) + 1e-3
    a = np.clip(((ref2 - clo) * d).sum(-1) / dd, 0, 1)
    a_s = ndi.gaussian_filter(a, sig_along)
    gy, gx = np.gradient(a_s); g = np.hypot(gx, gy) + 1e-4
    sd = (a_s - 0.5) / g
    a2 = np.clip(0.5 + sd / ramp, 0, 1)
    contrast = lum(chi) - lum(clo)
    gate = ss(contrast, c_lo, c_hi) * gate_extra * np.clip(1.5 - np.abs(sd) / (2.0 * r), 0, 1)
    trans = ndi.binary_dilation((a2 > 0.02) & (a2 < 0.98), iterations=1)
    gate = ndi.gaussian_filter(gate * trans, 0.5)
    new = clo + a2[..., None] * (chi - clo)
    # the transition never goes outside the local range of the base it replaces (no fringe)
    k = np.ones((3, 3), np.uint8)
    new = np.clip(new, cv2.erode(U2, k), cv2.dilate(U2, k))
    return U2 * (1 - gate[..., None]) + new * gate[..., None], gate
