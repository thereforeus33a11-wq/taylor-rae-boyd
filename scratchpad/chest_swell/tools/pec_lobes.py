"""Soft two-lobe pec shading field for the front (luminance delta in levels).
Anchored on the flat build's own male lower-pec line (chest_flat/front/build_final.py pec_field:
level ~774 at the sternum, rising to ~730 at the armpit). With lam in [0,1] the line is
rounded per lobe (slightly lower under each lobe centre, a touch higher at the sternum), the
shadow below it is a SOFT tone change (10 px onset, ~18 px decay; never a line) and it fades
out near the sternum (no cleavage cue) and at the armpit. A broad soft lift sits on each lobe
(two Gaussians, sigma_x 45 px), so the sternum between them stays a broad, gentle valley."""
import numpy as np
XC = 842.0
U_M = np.array([0, 35, 70, 110, 150, 175.0]); Y_MALE = np.array([774, 773, 771.5, 766, 744, 728.0])
Y_ROUND = np.array([780, 787, 790, 784, 760, 736.0])
def ss(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)
def field(H, W, lam, shade, lift, y_l=722.0, ux=72.0, sx=45.0, sy=34.0, box=(600, 640, 1080, 860)):
    x0, y0, x1, y1 = box
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    F = np.zeros((H, W), np.float32); f = np.zeros_like(yy)
    for s in (-1, 1):
        u = (xx - XC) * s
        yb = np.interp(np.clip(u, 0, 175), U_M, Y_MALE + lam * (Y_ROUND - Y_MALE))
        d = yy - yb
        wx = ss((u - 6) / 34) * ss((172 - u) / 30)
        sh = ss((d + 2) / 12) * np.exp(-np.clip(d - 4, 0, None) / 18)
        f += -shade * sh * wx * (u > 0)
        f += lift * np.exp(-((u - ux) ** 2) / (2 * sx ** 2) - ((yy - y_l) ** 2) / (2 * sy ** 2)) * (u > -60)
    F[y0:y1, x0:x1] = f
    return F
