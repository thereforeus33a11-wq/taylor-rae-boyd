"""Front, s2 with the reviewer's fixes. Deterministic pixel work, no image model.

Kept from s2 exactly: the print/panel micro-warp (p = 0.3369, print follows the surface by ~1.3 px),
the lift on each lobe (pec_lobes lift 3.032, same centre and size) and the upper-chest/sternum
tone from the old-vs-flat low-frequency difference (gain 0.4515, its positive part and everything
above the pec line).

Changed (review fixes):
 2. under-pec shade reshaped: one gentle pec band. Its line is level from the sternum to under
    each lobe and its outer third rises ~10 px toward the armpit (never droops); the shade keeps
    its strength out to the rise; the sternum gap is partly filled (centre at least half as dark
    as the lobes); overall strength ~75% of s2. The old bust's under-curve (the negative part of
    the old-vs-flat difference below the pec line) is no longer used.
 3. side easing removed, and the tee's silhouette is kept exactly canon (pixels within 3 px of background
    or skin are the canon's, cross-fading into the edited panel over 4 px): no added width anywhere.
"""
import sys, os, numpy as np, cv2
from scipy.interpolate import PchipInterpolator
sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/chest_swell/tools')
import swell_front as SF, pec_lobes as PL

S2 = dict(r=(21.92 - 9.36) / (28.0 - 9.36))
for k, v in dict(p=0.5, g=0.67, lam=1.0, shade=9.0, lift=4.5).items(): S2[k] = v * S2['r']
XC = 842.0
# new lower-pec line: u = |x - 842| (px from the sternum), y of the line (shade sits ~10 px below it)
U_N = [0, 40, 70, 90, 110, 125, 140, 160, 185]
Y_N = [783, 784, 784, 782, 777, 771, 764, 752, 736]
_line = PchipInterpolator(U_N, Y_N)

def field_new(shade, lift, c0=0.55, u_fade=(145, 172), lam=S2['lam'], box=(600, 640, 1080, 860)):
    x0, y0, x1, y1 = box
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    F = np.zeros((SF.H_, SF.W_), np.float32); f = np.zeros_like(yy)
    for s in (-1, 1):
        u = (xx - XC) * s
        half = (u >= 0) if s > 0 else (u > 0)
        yb = _line(np.clip(u, 0, 185))
        d = yy - yb
        wx = (c0 + (1 - c0) * PL.ss((u - 6) / 34)) * PL.ss((u_fade[1] - u) / (u_fade[1] - u_fade[0]))
        sh = PL.ss((d + 2) / 12) * np.exp(-np.clip(d - 4, 0, None) / 18)
        f += -shade * sh * wx * half
    F[y0:y1, x0:x1] = f
    # the s2 lift, unchanged (pec_lobes with shade 0)
    F += PL.field(SF.H_, SF.W_, lam, 0.0, lift)
    return F

def gD_split(g, y_cut=(768, 788), sig=12.0, clip=4.5):
    """old-vs-flat low-frequency difference at gain g: positive part kept everywhere; the negative
    part kept above the pec line and faded out over y_cut (that is the old bust's under-curve)."""
    Dl = g * SF.lum(SF.shading_delta(sig, clip))
    yy = np.arange(SF.H_, dtype=np.float32)[:, None]
    keep = 1 - PL.ss((yy - y_cut[0]) / (y_cut[1] - y_cut[0]))
    return np.where(Dl > 0, Dl, Dl * keep)

def shade_new(img, shade, lift, c0, g=S2['g']):
    Mp = SF.inner_taper(6, 4.0)
    l = SF.lum(img)
    base = np.maximum(cv2.GaussianBlur(l, (0, 0), 8), 6)
    alpha = np.clip((l - base - 6) / 25, 0, 1)            # print strokes keep their pixels (as s2)
    Fl = field_new(shade, lift, c0) + gD_split(g)
    fac = 1 + Fl * Mp * (1 - alpha) / base
    return img * fac[..., None], fac

SHADE = 6.05      # pec-band strength: gives ~75% of s2's measured under-pec darkening (the old under-curve part is dropped)

def build(shade=SHADE, lift=S2['lift'], c0=0.55, p=S2['p']):
    c = SF.load(); f = c['f']
    a, pmax = SF.panel_warp(f, p)
    a, fac = shade_new(a, shade, lift, c0)
    # keep the tee's silhouette exactly canon: within 3 px of any background/skin pixel the canon is
    # kept, cross-fading to the edited panel over the next 4 px (the surface warp would otherwise
    # nudge the side edges and the wedge tips by up to 1 px)
    import meas_front as MF
    nt = MF.nontee(c['f8']).astype(np.uint8)
    dist = cv2.distanceTransform(1 - nt, cv2.DIST_L2, 5)
    al = np.clip((dist - 3.0) / 4.0, 0, 1)[..., None]
    a = al * a + (1 - al) * f
    o8 = np.clip(np.round(a), 0, 255).astype(np.uint8)
    o8[~c['poly']] = c['f8'][~c['poly']]                 # only the tee chest panel may differ
    return o8, dict(print_shift_max=pmax, fac_min=float(fac.min()), fac_max=float(fac.max()))

# ---------- analysis of the under-pec shade (low-frequency luminance change vs the flat canon)
def shade_map(o8, sig=6.0):
    f = SF.load()['f']; a = o8.astype(np.float32)
    lf, la = SF.lum(f), SF.lum(a)
    pr = cv2.dilate(((lf > 60) | (la > 60)).astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)
    fab = ((~pr) & SF.load()['poly']).astype(np.float32)
    num = cv2.GaussianBlur((la - lf) * fab, (0, 0), sig); den = cv2.GaussianBlur(fab, (0, 0), sig)
    return num / np.maximum(den, 1e-3)

def shade_report(o8, sig=6.0, xs=None):
    dl = shade_map(o8, sig)
    xs = xs or list(range(690, 1001, 15))
    out = {}
    for x in xs:
        col = dl[755:826, x]; i = int(np.argmin(col)); out[x] = (755 + i, round(float(col[i]), 2))
    return out, dl
