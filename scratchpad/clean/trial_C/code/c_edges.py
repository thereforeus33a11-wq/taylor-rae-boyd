"""Trial C, part 2: re-render hard edges between broad regions as clean anti-aliased contours.
Two-colour model per pixel (darkest and lightest colour within radius r), coverage alpha,
alpha smoothed along the edge (removes lumps), then re-ramped to a 1-px anti-aliased step at 2x."""
import numpy as np, cv2
from scipy import ndimage as ndi
from c_base import lum

def disk_offsets(r):
    return [(dy, dx) for dy in range(-r, r + 1) for dx in range(-r, r + 1) if dy * dy + dx * dx <= r * r]

def minmax_colour(U, r):
    """colour of the darkest and lightest pixel within radius r (whole-pixel picks: no mixed channels)"""
    L = lum(U); H, W = L.shape
    Lp = np.pad(L, r, mode='edge'); Up = np.pad(U, ((r, r), (r, r), (0, 0)), mode='edge')
    bestlo = np.full((H, W), 1e9, np.float32); besthi = np.full((H, W), -1e9, np.float32)
    clo = U.copy(); chi = U.copy()
    for dy, dx in disk_offsets(r):
        Ls = Lp[r + dy:r + dy + H, r + dx:r + dx + W]; Us = Up[r + dy:r + dy + H, r + dx:r + dx + W]
        m = Ls < bestlo; bestlo[m] = Ls[m]; clo[m] = Us[m]
        m = Ls > besthi; besthi[m] = Ls[m]; chi[m] = Us[m]
    return clo, chi, bestlo, besthi

def rerender_edges(U2, ref2, gate_extra, r, c_lo=45, c_hi=75, sig_along=1.0, ramp=1.1):
    """U2: base at 2x; ref2: smoothed reference used for the two-colour model (cubic 2x of original);
    gate_extra: 0-1 map at 2x that excludes thin features / protected areas."""
    R = cv2.GaussianBlur(ref2, (0, 0), 0.7)
    clo, chi, llo, lhi = minmax_colour(R, r)
    clo = cv2.GaussianBlur(clo, (0, 0), 1.5); chi = cv2.GaussianBlur(chi, (0, 0), 1.5)
    d = chi - clo; dd = (d * d).sum(-1) + 1e-3
    a = ((ref2 - clo) * d).sum(-1) / dd
    a = np.clip(a, 0, 1)
    a_s = ndi.gaussian_filter(a, sig_along)
    gy, gx = np.gradient(a_s); g = np.hypot(gx, gy) + 1e-4
    sd = (a_s - 0.5) / g                     # approx signed distance to the 0.5 contour, 2x px
    a2 = np.clip(0.5 + sd / ramp, 0, 1)
    contrast = lum(chi) - lum(clo)
    t = np.clip((contrast - c_lo) / (c_hi - c_lo), 0, 1); gate = t * t * (3 - 2 * t)
    # trust the model only near the transition (where the signed distance is small)
    near = np.clip(1.5 - np.abs(sd) / (2.0 * r), 0, 1)
    gate = gate * gate_extra * near
    gate = ndi.gaussian_filter(gate, 0.7)
    new = clo + a2[..., None] * (chi - clo)
    return U2 * (1 - gate[..., None]) + new * gate[..., None], gate
