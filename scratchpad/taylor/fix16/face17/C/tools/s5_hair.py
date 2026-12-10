"""s5_hair.py KIND SRC OUT - candidate C hair pass: layered pointed locks instead of a smooth helmet (DECISIONS V-2).

All new hair is vector-drawn (supersampled, v14 ink profile) in v14's hair tones:
  clothed: two pointed temple bangs falling from under the visor over the outer ends of the brows, loose forehead
           strands beside the lock; both: white streak highlights on the crown cap, crown strand lines, and on each
           side of the head long tapered strand lines with shadow spikes between the locks (pointed lock ends).
"""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cl, geom_c as g

INK = np.array([6.0, 4.0, 4.0])
HAIR_L = np.array([238.0, 216.0, 179.0])     # v14 light hair tone
HAIR_M = np.array([214.0, 186.0, 148.0])     # mid shadow
HAIR_D = np.array([186.0, 154.0, 122.0])     # deep shadow (between locks)
HAIR_W = np.array([251.0, 247.0, 238.0])     # white streak
M = g.mirror


def C(P, step=0.25):
    return cl.catmull(np.asarray(P, float), step=step)


def strand(img, P, wmax, t0=0.3, t1=0.4, wmin=0.3, color=INK, under=None):
    c = C(P)
    w = cl.taper_profile(c, wmax, t0=t0, t1=t1, wmin=wmin)
    a = cl.stroke_alpha(c, w)
    if under is not None:
        a = a * under
    return cl.over(img, a, color), a


def spindle(img, left, right, factor, inkside=None, wink=1.2, under=None):
    """shadow between two locks: a lens between two curves sharing both ends, the hair under it darkened (keeps the
    local shading), crisp edges; optional tapered ink along one side."""
    l, r = C(left), C(right)
    poly = np.vstack([l, r[::-1]])
    a = cl.poly_alpha(poly)
    if under is not None:
        a = a * under
    f = np.asarray(factor, float)
    img[:] = img * (1 - a[..., None]) + img * f * a[..., None]
    if inkside is not None:
        side = l if inkside == 'left' else r
        w = cl.taper_profile(side, wink, t0=0.4, t1=0.4, wmin=0.25)
        ai = cl.stroke_alpha(side, w)
        if under is not None:
            ai = ai * under
        img = cl.over(img, ai, INK)
    return img, a


def bang(img, inner, outer_tip_join, shade_top, kind_side):
    """a pointed bang: polygon between its inner edge (top -> tip) and the side-hair edge (top -> tip)."""
    li, lo = C(inner), C(outer_tip_join)
    poly = np.vstack([li, lo[::-1]])
    a = cl.poly_alpha(poly)
    yy = np.arange(cl.H)[:, None] + np.zeros((1, cl.W))
    t = np.clip((yy - shade_top) / 10.0, 0, 1)[..., None]
    col = HAIR_M * (1 - t) + HAIR_L * t
    img = img * (1 - a[..., None]) + col * a[..., None]
    w = cl.taper_profile(li, 2.0, t0=0.0, t1=0.55, wmin=0.35)
    img = cl.over(img, cl.stroke_alpha(li, w), INK)
    return img, a


def clothed_bangs(img):
    # image-right temple bang (her left); its outer side is the side-hair edge drawn in s4b
    inner_R = [[879.0, 210.0], [884.0, 226.0], [890.5, 241.0], [898.5, 255.0]]
    outer_R = [[899.0, 210.0], [903.0, 226.0], [904.0, 241.0], [898.5, 255.0]]
    img, aR = bang(img, inner_R, outer_R, 220.0, 'R')
    img, aL = bang(img, M(inner_R), M(outer_R), 220.0, 'L')
    # loose strands beside the lock, from under the visor
    img, _ = strand(img, [[826.0, 213.0], [823.0, 226.0], [815.0, 240.0], [806.5, 251.0]], 1.25, t0=0.15, t1=0.6)
    img, _ = strand(img, [[781.0, 213.0], [778.5, 225.0], [772.0, 238.0], [764.0, 247.0]], 1.15, t0=0.15, t1=0.6)
    return img


def framing_lock(img):
    """image-right face-framing lock ending in a sharp tip over the darker hair beside the neck (the big lock
    does this on the image-left side)."""
    inner = [[897.0, 352.0], [893.0, 380.0], [884.0, 405.0], [869.0, 431.0]]
    outer = [[912.0, 352.0], [910.0, 380.0], [896.0, 408.0], [869.0, 431.0]]
    li, lo = C(inner), C(outer)
    poly = np.vstack([li, lo[::-1]])
    a = cl.poly_alpha(poly)
    yy = np.arange(cl.H)[:, None] + np.zeros((1, cl.W))
    t = np.clip((yy - 352.0) / 70.0, 0, 1)[..., None]
    col = HAIR_L * (1 - t) + HAIR_M * t
    img = img * (1 - a[..., None]) + col * a[..., None]
    w = cl.taper_profile(li, 1.7, t0=0.0, t1=0.5, wmin=0.3)
    img = cl.over(img, cl.stroke_alpha(li, w), INK)
    w = cl.taper_profile(lo, 1.5, t0=0.35, t1=0.5, wmin=0.3)
    img = cl.over(img, cl.stroke_alpha(lo, w), INK)
    return img


def cap(img, kind):
    # white streak highlights on the crown cap (7570699c, 33a7fbe2): crisp, pointed ends
    y0 = 0.0 if kind == 'clothed' else 4.0
    for P, wm in (([[736.0, 132.0 + y0], [752.0, 125.5 + y0], [772.0, 121.0 + y0], [790.0, 119.5 + y0]], 3.4),
                  ([[806.0, 119.0 + y0], [824.0, 119.5 + y0], [842.0, 122.5 + y0], [856.0, 127.0 + y0]], 2.8),
                  ([[870.0, 131.0 + y0], [878.0, 135.0 + y0], [884.0, 140.0 + y0]], 1.6)):
        c = C(P)
        w = cl.taper_profile(c, wm, t0=0.45, t1=0.45, wmin=0.2)
        img = cl.over(img, cl.stroke_alpha(c, w), HAIR_W)
    # crown strand lines (parting flow toward the ahoge root)
    img, _ = strand(img, [[786.0, 99.0], [770.0, 107.0], [752.0, 119.0], [738.0, 134.0]], 1.25, t0=0.3, t1=0.5)
    img, _ = strand(img, [[815.0, 100.0], [833.0, 109.0], [850.0, 121.0], [862.0, 135.0]], 1.2, t0=0.3, t1=0.5)
    return img


def sides(img, hairmask):
    u = hairmask.astype(float)
    SH = (0.86, 0.82, 0.78)
    E = []
    # image-left side (her right); the image-right side is the mirror (square-on)
    E.append(('spindle', [[662.0, 214.0], [655.0, 262.0], [650.0, 312.0], [648.0, 352.0]],
              [[662.0, 214.0], [661.0, 262.0], [657.0, 312.0], [648.0, 352.0]], SH, 'left'))
    E.append(('spindle', [[688.0, 296.0], [682.0, 336.0], [678.0, 382.0], [678.0, 420.0]],
              [[688.0, 296.0], [688.5, 336.0], [686.0, 382.0], [678.0, 420.0]], SH, 'left'))
    E.append(('strand', [[668.0, 262.0], [664.0, 300.0], [661.0, 350.0], [662.0, 400.0]], 1.3))
    E.append(('strand', [[646.0, 236.0], [639.0, 285.0], [635.0, 340.0], [634.0, 392.0]], 1.1))
    E.append(('strand', [[696.0, 270.0], [693.0, 300.0], [692.0, 334.0]], 1.0))
    for e in E:
        for side in (0, 1):
            if e[0] == 'spindle':
                l, r = e[1], e[2]
                if side:
                    l, r = M(r), M(l)
                img, _ = spindle(img, l, r, e[3], inkside=('left' if not side else 'right'), under=u)
            else:
                P = e[1] if not side else M(e[1])
                img, _ = strand(img, P, e[2], under=u)
    return img


if __name__ == '__main__':
    kind, src, out = sys.argv[1], sys.argv[2], sys.argv[3]
    img = cl.load_rgb(src)
    lab = np.asarray(Image.open(os.path.join(cl.F17, 'C', 'work', 's1_%s_labels.png' % kind)))
    hair = np.isin(lab, [2, 13, 11])
    hair = ndi.binary_closing(hair, iterations=2)
    # side strands only on the side hair (not over the face, not outside the outline)
    hm = ndi.gaussian_filter(ndi.binary_erosion(hair, iterations=2).astype(float), 0.8)
    if kind == 'clothed':
        img = clothed_bangs(img)
    img = cap(img, kind)
    img = sides(img, np.clip(hm * 1.5, 0, 1))
    img = framing_lock(img)
    cl.save_rgb(out, img)
