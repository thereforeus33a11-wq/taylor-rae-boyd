"""Step 6: the clothed image.
- Start from the new bare image (work/bare_full.png: new face + centred crown).
- Visor: cut from clothed v14 (red body + its black outline, soft alpha from an
  additive matte over an inpainted background), rotated +THETA deg (4x
  Lanczos) so it is level, placed so its centre is on x = 800, then made
  frontal by mirroring its image-right half (the half without the turned side
  panel) about x = 800.
- Shadow: v14's cast shadow is a band about 26-33 px deep under the brim's
  lower edge, a multiplier of about (0.87, 0.81, 0.74) on skin and
  (0.79, 0.74, 0.71) on hair. The new band follows the new brim edge, so it is
  level and symmetric. Hard edge with 1 px anti-aliasing, as in v14.
- Outside the allowed mask the result is clothed v14, pixel for pixel.
Out: work/clothed_full.png, work/visor_new.npy, work/shadow_new.png"""
import sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *

THETA = float(os.environ.get('VISOR_THETA', 5.0))
KX = float(os.environ.get('VISOR_KX', 0.97))     # width scale about the axis
CX, CY = 785.0, 180.0
C14 = load(V14C)
B14 = load(V14B)
BF = load(os.path.join(WORK, 'bare_full.png'))
H, W = BF.shape[:2]
MK = load_mask(MASK) > 0.5
BOX = (630, 85, 970, 270)          # visor work box (x0, y0, x1, y1)
SKIN_T = np.array([0.870, 0.806, 0.735])
HAIR_T = np.array([0.791, 0.743, 0.706])


def visor_mask():
    YC, YB = luma(C14), luma(B14)
    R, G = C14[..., 0], C14[..., 1]
    box = np.zeros((H, W), bool)
    box[90:260, 640:960] = True
    red = (R - G > 85) & (G < 95) & box
    lab, n = ndi.label(red)
    sz = ndi.sum(red, lab, range(1, n + 1))
    red = np.isin(lab, 1 + np.nonzero(sz > 200)[0])
    dark = (YC < 100) & (YB - YC > 50) & box
    S = red | (dark & ndi.binary_dilation(red, iterations=4))
    S = ndi.binary_closing(S, iterations=1)
    S = ndi.binary_fill_holes(S)
    lab, n = ndi.label(S)
    sz = ndi.sum(S, lab, range(1, n + 1))
    return lab == (1 + int(np.argmax(sz)))


def visor_layer(S):
    """premultiplied RGBA of the visor, full frame."""
    Sd = ndi.binary_dilation(S, iterations=2)
    x0, y0, x1, y1 = BOX
    sub = C14[y0:y1, x0:x1]
    hole = Sd[y0:y1, x0:x1]
    Bk = harmonic_fill(sub, hole)                # background under the visor (estimate)
    a, col = matte(sub, Bk, 4.0, 45.0)
    a = a * hole
    a[ndi.binary_erosion(S, iterations=1)[y0:y1, x0:x1]] = 1.0
    col = np.where(a[..., None] > 0.999, sub, col)
    out = np.zeros((H, W, 4))
    out[y0:y1, x0:x1] = np.concatenate([col * a[..., None], a[..., None]], -1)
    return out


def warp_full(rgba, M):
    x0, y0, x1, y1 = BOX
    pad = 30
    X0, Y0, X1, Y1 = x0 - pad, y0 - pad, x1 + pad, y1 + pad
    patch = rgba[Y0:Y1, X0:X1]
    T1 = np.array([[1, 0, X0], [0, 1, Y0], [0, 0, 1]])
    T2 = np.array([[1, 0, -X0], [0, 1, -Y0], [0, 0, 1]])
    Mp = (T2 @ np.vstack([M, [0, 0, 1]]) @ T1)[:2]
    w = affine_patch(patch, Mp, (Y1 - Y0, X1 - X0))
    out = np.zeros_like(rgba)
    out[Y0:Y1, X0:X1] = w
    return out


def finish(rgba, amount=0.8):
    a = np.clip(rgba[..., 3], 0, 1)
    pm = np.concatenate([rgba[..., :3], a[..., None] * 255.0], -1)
    sp = els(pm, sigma=0.8, amount=amount)
    a2 = np.clip(sp[..., 3] / 255.0, 0, 1)
    c2 = np.clip(np.where(a2[..., None] > 1e-4, sp[..., :3] / np.maximum(a2[..., None], 1e-4), 0), 0, 255)
    return np.concatenate([c2 * a2[..., None], a2[..., None]], -1)


def edges(alpha, xs):
    top, bot = {}, {}
    for x in xs:
        c = np.nonzero(alpha[:, x] > 0.5)[0]
        if len(c):
            top[x] = c.min(); bot[x] = c.max()
    return top, bot


def peak_x(prof):
    xs = np.array(sorted(prof)); ys = np.array([prof[x] for x in xs], float)
    k = int(np.argmin(ys))
    sel = np.abs(xs - xs[k]) <= 45
    p = np.polyfit(xs[sel], ys[sel], 2)
    return -p[1] / (2 * p[0])


if __name__ == '__main__':
    S = visor_mask()
    V = visor_layer(S)
    # 1. rotate about (CX, CY), find the arch centre, then place it on x = 800
    M0 = rot_about(CX, CY, THETA)
    V0 = warp_full(V, M0)
    top, bot = edges(V0[..., 3], range(700, 900))
    ax = 0.5 * (peak_x(top) + peak_x(bot))
    tx = AXIS - ax
    M = rot_about(CX, CY, THETA, tx, 0.0)
    Sx = np.array([[KX, 0, AXIS * (1 - KX)], [0, 1, 0], [0, 0, 1]])
    M = (Sx @ np.vstack([M, [0, 0, 1]]))[:2]
    V1 = finish(warp_full(V, M))
    # 2. frontal: mirror the image-right half about x = 800
    xs = np.arange(W)
    Vm = mirror_x(V1)
    Vn = np.where((xs >= AXIS)[None, :, None], V1, Vm)
    np.save(os.path.join(WORK, 'visor_new.npy'), Vn.astype(np.float32))
    an = np.clip(Vn[..., 3], 0, 1)
    # 3. shadow band under the new brim
    yy = np.arange(H)[:, None]
    sil = np.abs(BF - np.array([201.0, 201.0, 202.0])).max(-1) > 12
    sil = ndi.binary_fill_holes(sil & MK)
    cols = np.nonzero((an > 0.5).any(0))[0]
    half = max(cols.max() - AXIS, AXIS - cols.min())
    sh = np.zeros((H, W))
    ss = 4
    for x in cols:
        c = np.nonzero(an[:, x] > 0.5)[0]
        yb = c.max() + 0.5
        u = abs(x - AXIS) / half
        depth = 31.0 - 5.0 * u * u
        if u > 0.8:                      # round the band's ends up to the brim tips
            t = (u - 0.8) / 0.2
            depth *= 0.5 + 0.5 * np.cos(np.pi * min(1.0, t))
        ye = yb + depth
        # coverage of rows by [top of visor, ye] with 1 px soft edge
        y = np.arange(H)
        sh[:, x] = np.clip(ye - y + 0.5, 0, 1) * (y >= c.min())
    sh *= sil
    # soften the band's side ends (no hard vertical cut at the brim tips)
    sh = ndi.uniform_filter1d(sh, 3, axis=1) * (sh > 0)
    save_mask(sh, os.path.join(WORK, 'shadow_new.png'))
    # no white sheen inside the visor shadow: hair highlight streaks there
    # (blobs of >= 8 px, more than 15 levels above the 11x11 median, not
    # touching ink lines) take the median colour
    BFs = BF.copy()
    y0s, y1s, x0s, x1s = 150, 260, 640, 960
    sub = BF[y0s:y1s, x0s:x1s]
    med = np.stack([ndi.median_filter(sub[..., k], size=11) for k in range(3)], -1)
    hl = (luma(sub) > luma(med) + 15) & (sh[y0s:y1s, x0s:x1s] > 0) & (an[y0s:y1s, x0s:x1s] < 1)
    near_ink = ndi.binary_dilation(luma(sub) < 120, iterations=2)
    hl = ndi.binary_dilation(hl, iterations=1) & (sh[y0s:y1s, x0s:x1s] > 0) & ~near_ink
    lab_, n_ = ndi.label(hl)
    if n_:
        sz_ = ndi.sum(hl, lab_, range(1, n_ + 1))
        hl = np.isin(lab_, 1 + np.nonzero(sz_ >= 8)[0])
    sub2 = sub.copy(); sub2[hl] = med[hl]
    BFs[y0s:y1s, x0s:x1s] = sub2
    R_, G_ = BF[..., 0], BF[..., 1]
    wsk = np.clip((R_ - G_ - 40.0) / 15.0, 0, 1)[..., None]
    tint = wsk * SKIN_T + (1 - wsk) * HAIR_T
    mult = 1 - sh[..., None] * (1 - tint)
    base = BFs * mult
    # 4. visor over
    out = base * (1 - an[..., None]) + Vn[..., :3]
    # 5. pixels the head work never touched keep clothed v14 exactly
    D_old = np.abs(C14 - B14).max(-1) > 0
    headbox = np.zeros((H, W), bool); headbox[60:270, 620:980] = True
    touched = (np.abs(BF - B14).max(-1) > 0) | (D_old & headbox) | (sh > 0) | (an > 0)
    out = np.where(touched[..., None], out, C14)
    out = np.where(MK[..., None], out, C14)
    save(out, os.path.join(WORK, 'clothed_full.png'))
    print('theta', THETA, 'arch centre (rotated)', round(ax, 2), 'tx', round(tx, 2), 'visor cols', cols.min(), cols.max())
