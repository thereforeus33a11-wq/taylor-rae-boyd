"""s6_hair.py - forehead bangs and hair detail (DECISIONS V2: layered pointed locks, loose strands, bangs over the
forehead and between the eyes under the visor, in place of r1's smooth helmet).

Steps (clothed; bare uses the same locks with the roots carried up into the hair mass):
 1. the forehead under the visor (between the temple locks, minus the big lock and the eyes) is repainted as v14
    forehead skin in the visor's shadow (luma ramp mapped through v14's own skin colours) - this removes r1's grey
    under-visor smear and the dotted strand remnants;
 2. four pointed bang locks (vector: fill + cel shadow under the visor + white streak + v14-ink outline, tapered);
 3. the brows are put back on top of the bangs (v14 draws its brows over the bangs), the big lock and the eyes on top
    of everything, the visor's lower outline recomposited;
 4. crown: white highlight streaks and a few loose strands; the left strand cut by the old visor is reconnected.
Usage: s6_hair.py KIND BASE.png S1LABELS.png EYEALPHA.npy BROWALPHA.npy VISORALPHA.npy|none OUT.png
"""
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dr
from s2_eyes import lock_mask

HERE = os.path.dirname(os.path.abspath(__file__))
F17 = os.path.abspath(os.path.join(HERE, '..', '..'))
V14 = os.path.join(F17, '..', '..', 'fix14', 'front', 'clothed_v14.png')

HAIR_L = np.array([236.0, 214.0, 177.0])
HAIR_S = np.array([190.0, 160.0, 130.0])     # under-visor shade (v14 hair shadow)
HAIR_M = np.array([214.0, 189.0, 154.0])
STREAK = np.array([252.0, 249.0, 240.0])
AX = 800.0
PROFB = [(0, 205.0), (23, 205.7), (46, 208.8), (69, 212.6), (81, 216.2), (93, 219.3), (101, 220.6), (111, 214.0)]


def vb(x):
    d = np.abs(np.asarray(x, float) - AX)
    return np.interp(d, [p[0] for p in PROFB], [p[1] for p in PROFB])


# bang locks: (left edge pts root->tip, right edge pts root->tip, streak?)  - clothed roots sit under the visor
LOCKS = {
    'A1': ([(691, 207), (682, 233), (685, 260)], [(717, 214), (707, 237), (685, 260)], True),
    'A4': ([(733, 209), (737, 228), (749, 245)], [(766, 207), (760, 227), (749, 245)], False),
    'A3': ([(849, 205), (852, 222), (858, 237)], [(869, 208), (866, 223), (858, 237)], True),
    'A2': ([(885, 211), (896, 237), (914, 262)], [(909, 208), (921, 236), (914, 262)], False),
}


def big_lock(lab):
    """Only the big lock crossing the face (connected hair component through (818,215)) plus its own outline."""
    hair = np.isin(lab, [2, 13])
    box = np.zeros_like(hair)
    box[196:335, 728:840] = True
    h = ndi.binary_erosion(hair & box, iterations=1)
    cc, _ = ndi.label(h)
    m = cc == cc[215, 818]
    m = ndi.binary_dilation(m, iterations=1) & hair
    ink = (lab == 11) & ndi.binary_dilation(m, iterations=3) & box
    return m | ink


def skin_lut():
    """luma -> colour from v14's own face skin (median per luma bin)."""
    lab = np.asarray(Image.open(os.path.join(F17, 'maps', 'v14_clothed_labels.png')))
    im = dr.load_rgb(V14)
    m = lab == 3
    m[:150] = False
    m[330:] = False
    c = im[m]
    Y = c @ np.array([0.299, 0.587, 0.114])
    lut = np.zeros((256, 3))
    have = np.zeros(256, bool)
    for v in range(256):
        s = np.abs(Y - v) < 3
        if s.sum() > 20:
            lut[v] = np.median(c[s], 0)
            have[v] = True
    idx = np.nonzero(have)[0]
    for ch in range(3):
        lut[:, ch] = np.interp(np.arange(256), idx, lut[idx, ch])
    return lut


def lock_poly(Lp, Rp):
    Lc = dr.resample(dr.catmull(Lp, step=0.25), 0.3)
    Rc = dr.resample(dr.catmull(Rp, step=0.25), 0.3)
    return Lc, Rc, np.vstack([Lc, Rc[::-1]])


def draw_lock(img, Lp, Rp, streak, under, kind, rng_seed=0):
    """Draw one bang lock; `under` (H,W) in 0..1 is what must stay on top (multiplies the lock's alpha)."""
    H, W = img.shape[:2]
    Lc, Rc, poly = lock_poly(Lp, Rp)
    a = dr.poly_alpha(poly, ss=6, sigma=0.3)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float64)
    y_root = min(Lp[0][1], Rp[0][1])
    y_tip = Lp[-1][1]
    t = (yy - y_root) / max(y_tip - y_root, 1)
    col = np.zeros((H, W, 3)) + HAIR_L
    if kind == 'clothed':
        # cel shade of the visor's shadow across the root: crisp slanted edge (1 px AA)
        edge = y_root + 0.40 * (y_tip - y_root) + 0.18 * (xx - (Lp[0][0] + Rp[0][0]) / 2)
        sh = np.clip(edge - yy + 0.5, 0, 1)
        col = col * (1 - sh[..., None]) + HAIR_S * sh[..., None]
    else:
        # bare: a soft mid tone along the left side of the lock (light from upper right)
        cx = np.interp(yy, Lc[:, 1], Lc[:, 0])
        sh = np.clip(1 - (xx - cx) / 5.0, 0, 1) * 0.55
        col = col * (1 - sh[..., None]) + HAIR_M * sh[..., None]
    A = a * under
    dr.over(img, A, col)
    if streak:
        # white streak: tapered stroke down the lock, offset toward the right edge
        n = 40
        u = np.linspace(0.38, 0.86, n)
        Lr = dr.resample(Lc, 0.3)
        Rr = dr.resample(Rc, 0.3)
        li = np.interp(u, np.linspace(0, 1, len(Lr)), np.arange(len(Lr))).astype(int)
        ri = np.interp(u, np.linspace(0, 1, len(Rr)), np.arange(len(Rr))).astype(int)
        S = Lr[li] * 0.42 + Rr[ri] * 0.58
        w = dr.taper_profile(S, 1.5, t0=0.35, t1=0.45, wmin=0.3)
        dr.over(img, dr.stroke_alpha(S, w, ss=6) * A, STREAK)
    # outline: both edges, root -> tip taper
    for C in (Lc, Rc):
        u = np.linspace(0, 1, len(C))
        w = np.interp(u, [0, 0.55, 0.85, 1.0], [1.75, 1.45, 0.9, 0.35])
        ao = dr.stroke_alpha(C, w, ss=6)
        if kind == 'bare':
            ao *= np.clip((yy - (C[0][1] + 1)) / 10.0, 0, 1)
        dr.over(img, ao * under, dr.INK)
    return np.maximum(a, 0) * under


def u_root_fade(C, yy):
    return 1.0


def strand(img, P, wmax, under, color=None, t0=0.3, t1=0.4):
    C = dr.resample(dr.catmull(P, step=0.25), 0.3)
    w = dr.taper_profile(C, wmax, t0=t0, t1=t1, wmin=0.25)
    a = dr.stroke_alpha(C, w, ss=6) * under
    dr.over(img, a, dr.INK if color is None else color)
    return a


def run(kind, base_p, lab_p, eye_p, brow_p, visor_p, out_p):
    img = dr.load_rgb(base_p)
    src = img.copy()
    lab = np.asarray(Image.open(lab_p))
    H, W = lab.shape
    eye_a = np.load(eye_p)
    # eyes on top: only the eye's own features (liner/lashes, white, iris), not the skin of the eye patch
    Y0 = dr.luma(img)
    dark = (eye_a > 0.5) & (Y0 < 110)
    cc, n = ndi.label(dark)
    if n:
        sizes = ndi.sum(np.ones_like(cc), cc, index=np.arange(1, n + 1))
        big = np.zeros(n + 1, bool)
        big[1:] = sizes >= 150                      # liner / lashes / lid line; thin strand remnants are small
        dark = big[cc]
    feat = dark | ((eye_a > 0.5) & ((img[..., 2] > img[..., 0] + 20) | ((Y0 > 215) & (img[..., 2] > img[..., 0] - 25))))
    feat = ndi.binary_dilation(feat, iterations=1)
    small_dark = (Y0 < 120) & ~ndi.binary_dilation(dark, iterations=2)
    # r1's two strand remnants running down to the lids (x ~715 and ~884): not part of the eyes
    for x0, x1 in ((710, 721), (878, 890)):
        bx = (xx_ := np.mgrid[0:H, 0:W][1]) >= x0
        bx &= xx_ < x1
        yy_ = np.mgrid[0:H, 0:W][0]
        st = bx & (yy_ >= 226) & (yy_ <= 254) & (Y0 < 160)
        feat &= ~ndi.binary_dilation(st, iterations=1)
        small_dark |= st
    eye = ndi.gaussian_filter(feat.astype(np.float64), 0.6)
    eye = np.maximum(eye, feat * 1.0)
    brow = np.load(brow_p)
    visor = np.load(visor_p) if visor_p != 'none' else np.zeros((H, W), np.float32)
    lock = big_lock(lab)
    lock_soft = ndi.gaussian_filter(lock.astype(np.float64), 0.5)
    lock_soft = np.maximum(lock_soft, lock)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float64)

    # ---- 0. bare: the hair mass comes down to the visor line - clear r1's skin triangles above it into hair
    if kind == 'bare':
        Y0 = dr.luma(img)
        zone = (xx > 682) & (xx < 925) & (yy > 140) & (yy < vb(xx) + 3)
        skinish = zone & (lab == 3)
        skinish |= zone & ((img[..., 0] - img[..., 2]) > 70) & (img[..., 1] < 0.78 * img[..., 0]) & (Y0 < 200)
        skinish = ndi.binary_opening(skinish, iterations=1)
        skinish = ndi.binary_dilation(skinish, iterations=1) & zone
        inkn = zone & (Y0 < 120) & ndi.binary_dilation(skinish, iterations=3) & ~lock
        rimn = zone & (lab == 13) & ndi.binary_dilation(skinish, iterations=4)
        hole = (skinish | inkn | rimn) & ~lock
        known = zone & ~hole & (lab == 2) & (Y0 > 185)
        img = dr.fill_from(img, hole, known)

    # ---- 1. forehead repaint (between the temple locks' centre lines, visor line down to y 252)
    cL = np.array(LOCKS['A1'][0]) * 0.5 + np.array(LOCKS['A1'][1]) * 0.5
    cR = np.array(LOCKS['A2'][0]) * 0.5 + np.array(LOCKS['A2'][1]) * 0.5
    xs_top = np.linspace(cL[0][0], cR[0][0], 60)
    top = np.stack([xs_top, vb(xs_top) - (4 if kind == 'clothed' else -1)], 1)
    poly = np.vstack([top, cR, [(AX, 252.0)], cL[::-1]])
    Z = dr.poly_alpha(poly, ss=4, sigma=0.4)
    GAPS = [(717, 733, 9), (766, 805, 17), (838, 849, 6), (869, 885, 9)]
    if kind == 'bare':
        for xa, xb, up in GAPS:
            xm = (xa + xb) / 2
            tri = np.array([(xa, vb(xa) + 3), (xm, vb(xm) - up), (xb, vb(xb) + 3)])
            Z = np.maximum(Z, dr.poly_alpha(tri, ss=6, sigma=0.3))
    # near the eyes (y >= 246) only hair-coloured pixels and stray strand marks are repainted (the lid/crease skin
    # of the transplanted eye stays)
    hairlike = (img[..., 1] > 0.8 * img[..., 0]) & (Y0 > 120)
    low_ok = ndi.binary_dilation(hairlike | small_dark, iterations=1).astype(np.float64)
    low_ok = np.maximum(ndi.gaussian_filter(low_ok, 0.5), low_ok)
    lw = np.clip((yy - 244) / 3.0, 0, 1)
    Z = Z * (1 - lw + lw * low_ok)
    Z = Z * (1 - np.clip(eye * 1.5, 0, 1)) * (1 - lock_soft)
    # cel: a shadow band under the visor / hair mass (crisp 1 px edge, wavy), lit forehead below
    d = yy - vb(xx)
    edge = 9.0 + 1.5 * np.sin(xx / 9.0)
    c = np.clip(d - edge + 0.5, 0, 1)
    Yr = 128 * (1 - c) + (146 + 4 * np.clip((yy - 215) / 30, 0, 1)) * c
    lut = skin_lut()
    Yi = np.clip(Yr, 0, 255)
    lo = np.floor(Yi).astype(int)
    fr = (Yi - lo)[..., None]
    skin = lut[lo] * (1 - fr) + lut[np.minimum(lo + 1, 255)] * fr
    # fade the repaint out over the last 5 px above y 252 (meets the existing forehead skin between the eyes)
    fb = np.clip((253 - yy) / 5.0, 0, 1)
    mid = np.clip((xx - 760) / 6.0, 0, 1) * np.clip((840 - xx) / 6.0, 0, 1)
    fb = fb * mid + (1 - mid)
    Zf = Z * fb
    dr.over(img, Zf, skin)

    # ---- 2. bangs (under: visor, big lock, eyes)
    under = (1 - np.clip(visor, 0, 1)) * (1 - lock_soft) * (1 - np.clip(eye * 1.2, 0, 1))
    bang_a = np.zeros((H, W))
    for k in ('A1', 'A4', 'A3', 'A2'):
        Lp, Rp, st = LOCKS[k]
        if kind == 'bare':
            # carry the root up into the hair mass
            Lp = [(Lp[0][0] + 1, Lp[0][1] - 14)] + Lp
            Rp = [(Rp[0][0] - 1, Rp[0][1] - 14)] + Rp
        bang_a = np.maximum(bang_a, draw_lock(img, Lp, Rp, st, under, kind))

    # ---- 2b. bare: the skin gaps between the bangs close in apex-up points (outlined like the lock edges)
    if kind == 'bare':
        for xa, xb, up in GAPS:
            xm = (xa + xb) / 2
            apex = (xm, vb(xm) - up)
            for C in ([(xa + 0.3, vb(xa) + 3), apex], [(xb - 0.3, vb(xb) + 3), apex]):
                Cc = dr.resample(np.array(C, float), 0.3)
                w = np.linspace(1.5, 0.45, len(Cc))
                dr.over(img, dr.stroke_alpha(Cc, w, ss=6) * (1 - lock_soft), dr.INK)

    # ---- 3. brows back on top of the bangs (under the big lock), visor bottom outline recomposited
    dr.over(img, np.clip(brow, 0, 1) * (1 - lock_soft), dr.INK)
    if kind == 'clothed':
        full = visor >= 0.999
        img[full] = src[full]
        part = (visor > 0) & ~full & (yy > 195)
        a = visor[part][:, None]
        img[part] = a * dr.INK + (1 - a) * img[part]

    # ---- 4. crown streaks / loose strands / reconnect
    crown_under = (1 - np.clip(visor, 0, 1))
    hairish = np.isin(lab, [2, 13]).astype(np.float64)
    hairish = ndi.gaussian_filter(hairish, 0.8) * crown_under
    if kind == 'clothed':
        # left strand cut by the old visor droop: continue it from above the visor end down the side hair
        strand(img, [(717, 146), (703, 170), (690, 196), (676, 224), (663, 252)], 1.25, hairish, t0=0.2, t1=0.35)
    # white highlight streaks on the crown (v14 style: thin tapered white wedges following the hair flow)
    for P, w in [([(742, 112), (730, 124), (719, 138)], 2.2), ([(770, 102), (760, 114), (752, 126)], 1.6),
                 ([(862, 108), (874, 121), (884, 136)], 2.0), ([(889, 122), (899, 134), (906, 148)], 1.4)]:
        if kind == 'clothed' and max(p[1] for p in P) > 136 and min(p[0] for p in P) > 700 and max(p[0] for p in P) < 900:
            pass
        strand(img, P, w, hairish * (1 - np.clip(visor, 0, 1)), color=STREAK, t0=0.35, t1=0.55)
    # a few loose strands crossing the crown (thin ink hairlines)
    for P, w in [([(790, 96), (772, 108), (758, 124), (750, 136)], 0.9), ([(826, 98), (842, 110), (853, 126)], 0.9)]:
        strand(img, P, w, hairish, t0=0.3, t1=0.45)

    dr.save_rgb(out_p, img)
    np.save(out_p.replace('.png', '_bangalpha.npy'), bang_a.astype(np.float32))
    return img


if __name__ == '__main__':
    run(*sys.argv[1:8])
