"""Neck clean-up (shared by clothed and bare; run after chin.py).
Zone Z = the skin of the neck and shoulder tops between the hair bottoms, from under the chin V down to row 479 (the end of
the edited region), found as the skin component around (800,455) with the lines inside it.
- every skin pixel in Z is set to v14's own cel tone at that spot (v14 skin, normalized-convolution filled under v14's lines),
  which removes the generated mottling, the diagonal polygon seams and the row 479/480 step;
- line pixels keep their ink: new = pixel + (1 - a) * (v14 tone - r1 local skin), a = line coverage from darkness;
- the blue-grey rim pixels that curled out below the hair-bottom line, and the faint grey tail of the image-left neck side
  line below the junction (x 746-753, y 447-453), are treated as skin (a = 0);
- rows 474-479 between x 750 and 850 take v14's collarbone line (r1's grey smears there are dropped); r1's tendon lines
  that end in those rows are kept."""
import numpy as np, cv2
from scipy import ndimage as ndi

def lumf(a): return a @ np.array([0.299, 0.587, 0.114])

def nconv(img, w, sig):
    num = np.stack([cv2.GaussianBlur(img[..., c] * w, (0, 0), sig) for c in range(3)], -1)
    den = cv2.GaussianBlur(w, (0, 0), sig)[..., None]
    return num / np.maximum(den, 1e-6), den[..., 0]

def zone(a):
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    gr = G / np.maximum(R, 1)
    H, W = a.shape[:2]
    box = np.zeros((H, W), bool); box[392:480, 696:905] = True
    skin = box & (gr < 0.66) & (R > 120) & (R - B > 55)
    lab, n = ndi.label(skin)
    z0 = lab == lab[455, 800]
    z = ndi.binary_fill_holes(ndi.binary_closing(z0, np.ones((5, 5)))) & box
    return z, z0

def apply(a, v14):
    a = a.astype(np.float32); v = v14.astype(np.float32)
    H, W = a.shape[:2]
    z, z0 = zone(a)
    L = lumf(a)
    # r1 local skin (from skin pixels only)
    s_old, _ = nconv(a, z0.astype(np.float32), 2.5)
    # v14 tone field: v14 skin pixels (not its lines, not its black chin wedge)
    Rv, Gv, Bv = v[..., 0], v[..., 1], v[..., 2]
    v_skin = (Gv / np.maximum(Rv, 1) < 0.66) & (Rv > 120) & (Rv - Bv > 55) & (lumf(v) > 120)
    v_skin = ndi.binary_erosion(v_skin, np.ones((3, 3)))
    region = ndi.binary_dilation(z, np.ones((3, 3)), iterations=12)
    s_new, den = nconv(v, (v_skin & region).astype(np.float32), 2.0)
    for sg in (5.0, 10.0):
        s2, d2 = nconv(v, (v_skin & region).astype(np.float32), sg)
        s_new = np.where(den[..., None] > 0.05, s_new, s2); den = np.maximum(den, d2)
    Ls = lumf(s_old)
    acov = np.clip((Ls - L) / np.maximum(Ls - 30, 1) * 1.15, 0, 1)
    acov[acov < 0.10] = 0
    # blue-grey (B >= R - 15) below the hair-bottom line -> skin
    bluish = (a[..., 2] >= a[..., 0] - 15) & (L > 110)
    acov[bluish & z] = 0
    tail = np.zeros((H, W), bool); tail[447:454, 746:754] = True
    acov[tail & (L > 60)] = 0
    out = a.copy()
    m = z
    corr = a + (1 - acov[..., None]) * (s_new - s_old)
    flat = acov == 0
    out[m & flat] = s_new[m & flat]
    out[m & ~flat] = corr[m & ~flat]
    # bottom rows: v14 collarbone line; keep r1 tendon pixels (dark, inside the tendon corridors)
    yy, xx = np.mgrid[0:H, 0:W]
    band = (yy >= 474) & (yy <= 479) & (xx >= 746) & (xx <= 854)
    tendon = band & (((xx >= 774) & (xx <= 785)) | ((xx >= 813) & (xx <= 824))) & (acov > 0.15) & (yy <= 477)
    vline = band & (lumf(v) < 150)
    take_v = band & ~tendon
    out[take_v] = v[take_v]
    # where r1 tendon pixels sit, blend their ink over v14 skin
    out[tendon] = v[tendon] + (1 - acov[tendon][:, None]) * 0 + acov[tendon][:, None] * (a[tendon] - s_old[tendon])
    out = np.clip(out, 0, 255)
    return out, dict(zone_px=int(z.sum()))
