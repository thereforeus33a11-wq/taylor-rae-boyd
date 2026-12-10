"""s4b_face.py KIND - candidate C: forehead under the visor (clothed), new thin brows with the V2 notch, mouth line.

clothed: the forehead between the side hair edges and under the new visor is repainted as skin (Laplace from the
skin around), the visor's cast shadow goes on it (cel tone of r1's own darker forehead skin), new side-hair edge
lines frame it. Both: r1's mouth is erased and redrawn as one thin tapered line (N1); new brows (2.9 px max,
tapered, DECISIONS V3) with a clean 3 px slit in the outer third of her LEFT (image-right) brow (V2).
The lock (and, for bare, any hair over the brows) stays on top of the brows.
"""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cl, geom_c as g

WORK = os.path.join(cl.F17, 'C', 'work')
INK = np.array([6.0, 4.0, 4.0])


def skinlike(img):
    R, G, B = img[..., 0], img[..., 1], img[..., 2]
    Y = cl.luma(img)
    return (R - B > 55) & (R - G > 28) & (Y > 95) & (Y < 200)


def hairlike(img):
    R, G, B = img[..., 0], img[..., 1], img[..., 2]
    Y = cl.luma(img)
    return (R - G < 32) & (G - B > 10) & (Y > 120)


def side_edges():
    L = np.array([[707.0, 206.0], [706.0, 222.0], [704.0, 238.0], [700.5, 252.0], [697.0, 262.0]])
    return L, g.mirror(L)


def forehead_zone(shape):
    yy, xx = np.mgrid[0:shape[0], 0:shape[1]]
    L, R = side_edges()
    xl = np.interp(yy, L[:, 1], L[:, 0])
    xr = np.interp(yy, R[:, 1], R[:, 0])
    eyehull = np.asarray(Image.open(os.path.join(WORK, 's4a_clothed_eyehull.png'))) > 127
    # down to the top of the eye (per column), at most y 262
    top_eye = np.where(eyehull.any(0), np.argmax(eyehull, 0), 262)
    yb = np.minimum(top_eye, 262)
    z = (yy >= 200) & (yy <= yb[None, :]) & (xx >= xl) & (xx <= xr)
    return z


def brow_width(C, notch=False):
    return cl.taper_profile(C, 2.9, t0=0.30, t1=0.42, wmin=0.45, wmid=[(0, 1.6), (0.3, 2.9), (0.6, 2.7), (1, 2.2)])


def slit_alpha(C, frac=0.62, width=3.0, tilt_deg=12.0):
    d = cl.arclen(C)
    s = frac * d[-1]
    i = int(np.searchsorted(d, s))
    p = C[i]
    t = C[min(i + 4, len(C) - 1)] - C[max(i - 4, 0)]
    t /= np.linalg.norm(t)
    n = np.array([-t[1], t[0]])
    th = np.radians(tilt_deg)
    # slit direction: across the brow, tilted a little (682ff3a1's cut leans with the brow's outer fall)
    a = n * np.cos(th) + t * np.sin(th)
    a /= np.linalg.norm(a)
    b = np.array([-a[1], a[0]])          # along the slit width
    hw, hl = width / 2.0, 4.0
    poly = np.array([p + b * hw + a * hl, p - b * hw + a * hl, p - b * hw - a * hl, p + b * hw - a * hl])
    return cl.poly_alpha(poly), p


def draw_brows(img, protect):
    out = img.copy()
    CR = g.brow_R()
    CL = g.brow_L()
    aR = cl.stroke_alpha(CR, brow_width(CR))
    sl, p = slit_alpha(CR)
    aR = aR * (1 - sl)
    aL = cl.stroke_alpha(CL, brow_width(CL))
    a = np.maximum(aR, aL) * (1 - protect)
    out = cl.over(out, a, INK)
    return out, a, p


def mouth(img, lab):
    hole = ndi.binary_dilation(lab == 9, iterations=2)
    # the soft halo around it
    Y = cl.luma(img)
    med = ndi.median_filter(Y, size=13)
    hole |= ndi.binary_dilation(lab == 9, iterations=4) & (Y < med - 5)
    known = skinlike(img) & ~hole
    out = cl.fill_from(img, hole, known, iters=500, pad=6)
    xs = np.array([782.3, 790.0, 799.6, 809.2, 816.9])
    ys = np.array([362.9, 363.3, 363.4, 363.3, 362.9])
    C = cl.catmull(np.stack([xs, ys], 1), step=0.25)
    w = cl.taper_profile(C, 1.75, t0=0.35, t1=0.35, wmin=0.35)
    a = cl.stroke_alpha(C, w)
    out = cl.over(out, a, INK)
    return out


def forehead(img, lab, lock):
    z = forehead_zone(img.shape) & ~ndi.binary_dilation(lock, iterations=1)
    eyehull = np.asarray(Image.open(os.path.join(WORK, 's4a_clothed_eyehull.png'))) > 127
    z &= ~eyehull
    ring = ndi.binary_dilation(z, iterations=6) & ~z
    known = ring & skinlike(img) & ~lock
    out = cl.fill_from(img, z, known, iters=1200, pad=8)
    # visor cast shadow: a cel band from under the visor to a gently waving edge just above the brow peaks
    yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    edge = 229.5 + 2.2 * np.cos((xx - g.AX) / 54.0 * np.pi) + 0.0 * xx
    sh = np.clip(edge - yy + 0.5, 0, 1)
    sk = skinlike(out) | z
    hr = hairlike(out) & ~sk
    near_vis = np.clip((g.vis_bot(xx) + 9 - yy) / 9.0, 0, 1) * (yy > g.vis_bot(xx) - 3) * (np.abs(xx - g.AX) < g.VHW - 4)
    f_skin = np.array([0.86, 0.78, 0.79])
    f_hair = np.array([0.90, 0.86, 0.80])
    m_s = (sh * sk)[..., None]
    m_h = (near_vis * hr)[..., None] * 0.9
    out = out * (1 - m_s) + out * f_skin * m_s
    out = out * (1 - m_h) + out * f_hair * m_h
    return out, z


if __name__ == '__main__':
    kind = sys.argv[1]
    src = sys.argv[2] if len(sys.argv) > 2 else os.path.join(WORK, 's4f_%s.png' % kind)
    img = cl.load_rgb(src)
    lab = np.asarray(Image.open(os.path.join(WORK, 's1_%s_labels.png' % kind)))
    lock = np.asarray(Image.open(os.path.join(WORK, 's4a_%s_lock.png' % kind))) > 127
    if kind == 'clothed':
        img, z = forehead(img, lab, lock)
        Image.fromarray((z * 255).astype(np.uint8)).save(os.path.join(WORK, 's4b_%s_fhz.png' % kind))
        prot = ndi.gaussian_filter(lock.astype(float), 0.6)
        prot = np.clip(prot * 1.5, 0, 1)
    else:
        # bare: r1-bare draws the brows over its forehead locks (see-through brows, as v14 does); the new brows do
        # the same so the notch shows. The lock edges and strand that crossed the erased brows are bridged.
        for P, w in ((((733.5, 216.0), (721.3, 240.0)), 1.2),
                     (((762.5, 223.5), (748.0, 237.5)), 2.0), (((746.0, 240.0), (739.0, 246.5)), 1.8),
                     (((833.6, 227.0), (829.0, 233.5)), 2.0), (((827.5, 236.0), (824.4, 246.0)), 1.9),
                     (((873.5, 222.0), (876.8, 229.0), (879.2, 235.5), (879.6, 240.5)), 2.1)):
            c = cl.catmull(np.array(P, float), step=0.25) if len(P) > 2 else cl.resample(np.array(P, float), 0.25)
            img = cl.over(img, cl.stroke_alpha(c, np.full(len(c), w)), INK)
        prot = np.zeros(img.shape[:2])
    img = mouth(img, lab)
    img, a, p = draw_brows(img, prot)
    cl.save_rgb(os.path.join(WORK, 's4b_%s.png' % kind), img)
    print('notch at', p)
