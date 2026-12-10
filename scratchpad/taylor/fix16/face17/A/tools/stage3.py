"""stage3.py - candidate A, iteration 2 (redesign of the crown, bangs and visor after the iteration-1 look).

Changes against stage2.py (whose part functions are reused where unchanged):
  * silhouette: r1's own silhouette is kept below y 250 (its bell flare to the shoulders); above, a new smaller
    crown (crown y 92, 7570699c's narrow cap) joins r1's outline at y 250 on each side;
  * crown hair: locks radiating from the crown, each ending in a pointed bang tip over the forehead (one zig-zag
    edge), lock separations running into the notches between the tips, cel shade on the left of each lock, white
    sheen arcs per lock, glints; no flat hairline;
  * visor: an arched band (top arch, rounded top corners, ends flaring slightly outward), tall (about 0.22 head
    height) and wide, worn down near the brows, narrow end faces, crease and fold sheen (7570699c / 682ff3a1);
  * eyes: the v14/v16 eye goes on as a multiply layer relative to v16's own local skin wherever v16 shows skin or
    neutral ink, so no v16 skin tone is pasted (iteration 1 showed skin patches at the outer corners);
  * nothing below y 262 at the silhouette is redrawn (iteration 1's grey patch at the neck V and the marks at the
    shoulders came from that).
"""
import json
import os
import sys

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
F17 = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(F17, 'tools'))
sys.path.insert(0, HERE)
from f17lib import V14, load_rgb, save_rgb, luma  # noqa: E402
from geom import INK, catmull, resample, arclen, normals, lock_polygon, fill_cov, stroke, over  # noqa: E402
import eyes as eyemod  # noqa: E402
import stage2 as s2  # noqa: E402

S1, OUTD, WORK = s2.S1, s2.OUTD, os.path.join(F17, 'A', 'work', 's3')
os.makedirs(WORK, exist_ok=True)
H, W, SH, YY, XX, AX = s2.H, s2.W, s2.SH, s2.YY, s2.XX, s2.AX
put = s2.put
HAIR, HAIR_SH, HAIR_SH2, HAIR_HL = s2.HAIR, s2.HAIR_SH, s2.HAIR_SH2, s2.HAIR_HL
V_RED, V_SH, V_END_L, V_END_R, V_HL = s2.V_RED, s2.V_SH, s2.V_END_L, s2.V_END_R, s2.V_HL

# ------------------------------------------------------------------ locks: shade strip kept 2 px inside the inked edge
SHADE_GAP = 2.0


def draw_lock(img, spine, wk, shade=None, hl=None, ink_wk=((0, 1.7), (0.6, 1.9), (1.0, 0.35)), top_taper=True,
              clip=None, fill=HAIR, inner_lines=()):
    """stage2.draw_lock, except that the shade strip stops SHADE_GAP px short of the inked edge (a hair-colour
    sliver between ink and shade, so every ink edge rises straight to the lock colour)."""
    C = catmull(spine, n_per=16)
    poly, left, right, D = lock_polygon(C, wk)
    cov = fill_cov(poly, SH)
    if clip is not None:
        cov = cov * clip
    img = put(img, fill, cov)
    if shade is not None:
        side, frac, col = shade
        wk_s = [(t, max(w * frac - SHADE_GAP * 0.5, 0.0)) for t, w in wk]
        off = [(t, side * (w / 2 - max(w * frac - SHADE_GAP * 0.5, 0.0) / 2 - SHADE_GAP)) for t, w in wk]
        ps, _, _, _ = lock_polygon(C, wk_s, offset_knots=off)
        img = put(img, col, fill_cov(ps, SH) * cov)
    if hl is not None:
        t0, t1, offf, wmax = hl
        Ds, s_ = resample(D, 0.25)
        L = s_[-1]
        sel = (s_ >= t0 * L) & (s_ <= t1 * L)
        N = normals(Ds)
        wloc = s2.profile(s_, L, wk)
        P = Ds[sel] + N[sel] * (offf * wloc[sel] / 2)[:, None]
        if len(P) > 3:
            a = stroke(P, [(0, 0.2), (0.3, wmax), (0.7, wmax * 0.8), (1, 0.15)], SH)
            img = put(img, HAIR_HL, a * cov)
    img = s2.edge_lines(img, left, right, ink_wk, top_taper=top_taper, clip=clip)
    return img, cov, poly


s2.draw_lock = draw_lock


# ------------------------------------------------------------------ crown geometry
CROWN_Y = 92.0
YJ = 250.0                 # join with r1's own outline (centre of its ink) on both sides
A_L, A_R = 154.0, 159.3    # r1 outline centre at y 250: x 646.0 and 959.3
P_D = 1.5                  # crown profile exponent (< 2: the narrow, slightly pointed cap of 7570699c)


def hw_side(y, A):
    t = np.clip((YJ - np.asarray(y, float)) / (YJ - CROWN_Y), 0, 1)
    return A * np.clip(1 - t ** P_D, 0, 1) ** (1 / P_D)


def x_at(theta, y):
    theta = np.asarray(theta, float)
    return np.where(theta < 0, AX + theta * hw_side(y, A_L), AX + theta * hw_side(y, A_R))


def sil_curve():
    """Outline centre line: up r1's left outline from y 262 to the join, over the new crown, down to the right."""
    u = np.linspace(1, 0, 260)
    t = 1 - u ** 1.5
    y = YJ - t * (YJ - CROWN_Y)
    left = np.stack([AX - hw_side(y, A_L), y], 1)           # join -> crown
    right = np.stack([AX + hw_side(y, A_R), y], 1)[::-1]    # crown -> join
    ye = np.linspace(262, YJ, 7)[:-1]
    l_ext = np.stack([646.0 - 0.10 * (ye - YJ), ye], 1)
    r_ext = np.stack([959.3 + 0.11 * (ye - YJ), ye], 1)[::-1]
    return np.vstack([l_ext, left, right[1:], r_ext])


def bang_tips():
    notches = [(718.0, 203.0), (752.0, 199.0), (786.0, 197.0), (814.0, 197.0), (848.0, 199.0), (880.0, 203.0)]
    tips = [(733.0, 225.0), (768.0, 219.0), (799.0, 213.0), (832.0, 221.0), (866.0, 216.0)]
    return notches, tips


def qbez(a, c, b, n=24):
    t = np.linspace(0, 1, n)[:, None]
    a, c, b = map(lambda p: np.asarray(p, float), (a, c, b))
    return (1 - t) ** 2 * a + 2 * (1 - t) * t * c + t * t * b


def lock_edge(a, tip, n=24):
    """Curve from a notch a to a tip: leaves the notch nearly straight down, bends toward the tip (convex lock)."""
    c = (a[0] + 0.62 * (tip[0] - a[0]), a[1] + 0.38 * (tip[1] - a[1]))
    return qbez(a, c, tip, n)


def y_slope(x):
    dx = np.abs(np.asarray(x, float) - AX)
    return 233.0 + (dx - 112.0) * 0.55


def bang_boundary():
    """The crown hair's lower edge, left to right: side slope, the zig-zag of pointed bang tips, side slope."""
    notches, tips = bang_tips()
    pts = [np.array([[600.0, float(y_slope(600.0))], [688.0, 233.0]])]
    pts.append(np.stack([np.linspace(688, notches[0][0], 12), np.linspace(233, notches[0][1], 12)], 1)[1:])
    for i, tp in enumerate(tips):
        a, b = notches[i], notches[i + 1]
        pts.append(lock_edge(a, tp)[1:])
        pts.append(lock_edge(b, tp)[::-1][1:])
    pts.append(np.stack([np.linspace(notches[-1][0], 912, 12), np.linspace(notches[-1][1], 233, 12)], 1)[1:])
    pts.append(np.array([[1000.0, float(y_slope(1000.0))]]))
    return np.vstack(pts)


def y_bound(x):
    B = bang_boundary()
    return np.interp(x, B[:, 0], B[:, 1])


# ------------------------------------------------------------------ visor geometry
VT_C, VB_C = 141.0, 212.0
V_HWT, V_HWB = 116.0, 120.5


def y_top(x):
    u = (np.asarray(x, float) - AX) / V_HWT
    return VT_C + 36.0 * u * u + 8.0 * u ** 6


def y_bot(x):
    u = (np.asarray(x, float) - AX) / V_HWB
    return VB_C + 10.0 * u * u


# ------------------------------------------------------------------ parts
def part_silhouette(img, bg, allowed):
    S = sil_curve()
    poly = np.vstack([S, [[S[-1, 0], 700.0], [S[0, 0], 700.0]]])
    scov = fill_cov(poly, SH)
    dist = s2.dist_inside(poly)
    top = allowed & (YY < YJ + 10)
    img = np.where(top[..., None], img * scov[..., None] + bg * (1 - scov[..., None]), img)
    yb = y_bound(XX)
    band = (dist > 0) & (dist < 8.5) & (YY > yb - 6) & allowed & (YY < YJ - 3)
    known = (dist >= 9) & (dist < 15) & (YY > yb - 6) & (YY < YJ + 4) & (luma(img) > 120)
    fill = s2.norm_fill(img, known, band, sigmas=(2, 3, 5, 8))
    img = np.where(band[..., None], fill, img)
    return img, S, poly, scov, dist


def part_dome(img, scov):
    B = bang_boundary()
    above = np.vstack([B, [[1000.0, 0.0], [600.0, 0.0]]])
    a_cov = fill_cov(above, SH)
    side = np.abs(XX - AX) > 112
    a_side = np.clip((y_slope(XX) - YY) / 3.0 + 0.5, 0, 1)
    T = scov * np.where(side, a_side, a_cov) * (YY < YJ + 12)
    img = put(img, HAIR, T)
    notches, tips = bang_tips()
    # separations: theta of each notch
    seps = []
    for (xn, yn), ya in zip(notches, (118, 104, 128, 110, 100, 120)):
        hw = hw_side(yn, A_L if xn < AX else A_R)
        seps.append(((xn - AX) / hw, ya, xn, yn))

    def sep_line(th, ya, yn, n=70, sway=0.03):
        ys = np.linspace(ya, yn, n)
        s = (ys - ya) / (yn - ya)
        thy = th + sway * np.sign(th) * np.sin(np.pi * s)
        return np.stack([x_at(thy, ys), ys], 1)

    # cel shade on the left side of each lock: a wedge right of each separation, continuing down the lock's left
    # edge toward its tip
    for i, (th, ya, xn, yn) in enumerate(seps):
        if i >= len(tips):
            break
        P = sep_line(th, ya + 26, yn)
        ys = P[:, 1]
        f = ((ys - ys[0]) / (ys[-1] - ys[0])) ** 0.9
        hw = hw_side(ys, A_R if th >= 0 else A_L)
        inner = P + np.stack([0.075 * f * hw, np.zeros_like(ys)], 1)
        edge = lock_edge(notches[i], tips[i])
        k = int(0.72 * len(edge))
        poly = np.vstack([P, edge[1:k], inner[::-1]])
        gap = np.maximum(stroke(P, [(0, 4.4), (1, 4.4)], SH), stroke(edge, [(0, 4.4), (1, 4.4)], SH))
        img = put(img, HAIR_SH, fill_cov(poly, SH) * T * (1 - gap))
    # broad shade along the left (shadow) side of the crown
    ys = np.linspace(CROWN_Y + 14, 262, 70)
    xl = AX - hw_side(ys, A_L) - 3
    xin = AX - hw_side(ys, A_L) * (0.88 - 0.05 * np.sin((ys - CROWN_Y) / (262 - CROWN_Y) * np.pi))
    poly = np.vstack([np.stack([xl, ys], 1), np.stack([xin, ys], 1)[::-1]])
    img = put(img, HAIR_SH, fill_cov(poly, SH) * T)
    # white sheen arcs, one per lock (broken at the separations), and glints
    def yring(th):
        return 121.0 + 13.0 * th * th
    for th0, th1, wmax in ((-0.82, -0.63, 2.6), (-0.57, -0.37, 3.8), (-0.33, -0.12, 4.6), (-0.08, 0.08, 5.0),
                           (0.12, 0.33, 4.8), (0.38, 0.56, 3.8), (0.62, 0.78, 2.8)):
        th = np.linspace(th0, th1, 30)
        ys = yring(th)
        a = stroke(np.stack([x_at(th, ys), ys], 1), [(0, 0.3), (0.3, wmax), (0.7, wmax * 0.85), (1, 0.3)], SH)
        img = put(img, HAIR_HL, a * T)
    for th, ya, yb_, wm in ((-0.24, 130, 146, 1.4), (0.20, 132, 150, 1.5), (0.47, 130, 143, 1.2)):
        P = sep_line(th, ya, yb_, 20, 0.0)
        img = put(img, HAIR_HL, stroke(P, [(0, 0.2), (0.4, wm), (1, 0.1)], SH) * T)
    # separation lines (ink, tapered at the top, full where they run into the notch)
    for th, ya, xn, yn in seps:
        P = sep_line(th, ya, yn)
        P[-1] = (xn, yn)
        img = put(img, INK, stroke(P, [(0, 0.1), (0.3, 1.3), (0.8, 1.5), (1, 1.6)], SH) * T)
    # side strands fading into r1's side hair, and short partial strands inside the locks
    for th, ya, wm in ((-0.84, 122, 1.5), (0.84, 126, 1.5), (-0.95, 160, 1.4), (0.95, 156, 1.4)):
        hw = hw_side(240, A_L if th < 0 else A_R)
        yb_ = float(y_slope(AX + th * hw)) + 2
        P = sep_line(th, ya, yb_, 60, 0.02)
        img = put(img, INK, stroke(P, [(0, 0.1), (0.3, wm), (0.8, wm), (1, 0.5)], SH) * T)
    for th, ya, yb_, wm in ((-0.47, 150, 190, 1.1), (-0.21, 140, 186, 1.1), (0.24, 145, 188, 1.1),
                            (0.48, 152, 192, 1.1), (0.70, 160, 205, 1.2), (-0.72, 162, 208, 1.2)):
        P = sep_line(th, ya, yb_, 30, 0.0)
        img = put(img, INK, stroke(P, [(0, 0.1), (0.35, wm), (0.7, wm), (1, 0.1)], SH) * T)
    return img, T


def part_hairline(img):
    """Ink along the pointed bang tips (the zig-zag), tapered where it runs under the temple locks."""
    B = bang_boundary()
    sel = (B[:, 0] >= 700) & (B[:, 0] <= 900)
    P = B[sel]
    return put(img, INK, stroke(P, [(0, 0.3), (0.05, 1.6), (0.95, 1.6), (1, 0.3)], SH))


def part_bang_shadow(img):
    """Cel cast shadow of the pointed bang tips on the forehead: the zig-zag edge shifted 2 px left and 5 px down
    (light from the upper right), v14's skin shadow multiplier, on skin only."""
    B = bang_boundary()
    sel = (B[:, 0] >= 700) & (B[:, 0] <= 900)
    P = B[sel]
    Q = P + np.array([-2.0, 5.5])
    P2 = P + np.array([0.0, 1.8])
    cov = fill_cov(np.vstack([P, Q[::-1]]), SH) * (1 - fill_cov(np.vstack([P, P2[::-1]]), SH))
    skinish = (img[..., 0] - img[..., 1] > 45) & (luma(img) > 60)
    a = (cov * skinish)[..., None]
    return img * (1 - a) + img * s2.SHAD_SKIN * a


def part_rim_outline(img, S, dist):
    side = np.tanh((XX - AX) / 55.0)
    wr = 3.4 + 1.2 * side
    col_t = ((side + 1) / 2)[..., None]
    col = s2.RIM_L * (1 - col_t) + s2.RIM_R * col_t
    a = np.clip(wr - dist + 0.5, 0, 1) * (dist > 0)
    a = a * np.clip((YJ + 6 - YY) / 12.0, 0, 1)
    img = put(img, col, a)
    wk = [(0.0, 0.8), (0.03, 2.8), (0.25, 2.8), (0.5, 2.5), (0.75, 2.7), (0.97, 2.9), (1.0, 0.8)]
    return put(img, INK, stroke(S, wk, SH))


def visor_shape():
    corner_L = [(679.5, float(y_bot(679.5))), (680.4, 207.0), (682.2, 195.5), (685.0, 187.6), (689.6, 181.6)]
    xt = np.linspace(697, 903, 15)
    top = corner_L + [(float(x), float(y_top(x))) for x in xt] + [(2 * AX - x, y) for x, y in corner_L[::-1]]
    top_c = catmull(top, n_per=10)
    xb = np.linspace(920.5, 679.5, 40)
    bot_c = np.stack([xb, y_bot(xb)], 1)
    bot_c[0] = top_c[-1]
    bot_c[-1] = top_c[0]
    return top_c, bot_c


def part_visor(img):
    top_c, bot_c = visor_shape()
    poly = np.vstack([top_c, bot_c[1:-1]])
    cov = fill_cov(poly, SH)
    out = put(img, V_RED, cov)
    # cel shadow on the left part
    ys = np.linspace(130, 230, 30)
    s = (ys - 130) / 100.0
    xb_sh = 748 - 11 * s + 3 * np.sin(s * np.pi)
    sh = np.vstack([[[640, 130]], np.stack([xb_sh, ys], 1), [[640, 230]]])
    out = put(out, V_SH, fill_cov(sh, SH) * cov)
    # narrow end faces (the band turning back around the head), parallel to the end edges
    ys = np.linspace(170, 228, 30)
    s = (ys - 170) / 58.0
    xl = 697.5 - 6.5 * s - 1.5 * np.sin(s * np.pi)
    endl = np.vstack([[[650, 170]], np.stack([xl, ys], 1), [[650, 228]]])
    out = put(out, V_END_L, fill_cov(endl, SH) * cov)
    xr = 2 * AX - xl
    endr = np.vstack([[[950, 170]], np.stack([xr, ys], 1), [[950, 228]]])
    out = put(out, V_END_R, fill_cov(endr, SH) * cov)
    # inner edge of each end face: a thin ink line (the fold where the band turns)
    for xs in (xl, xr):
        E = np.stack([xs, ys], 1)
        out = put(out, INK, stroke(E, [(0, 0.2), (0.2, 1.2), (0.8, 1.3), (1, 0.4)], SH) * cov)
    # crease at 0.60 of the height
    xc = np.linspace(698, 902, 60)
    yc = y_top(xc) + 0.60 * (y_bot(xc) - y_top(xc))
    out = put(out, INK, stroke(np.stack([xc, yc], 1), [(0, 0.3), (0.1, 1.7), (0.5, 1.9), (0.9, 1.7), (1, 0.3)], SH) * cov)
    xh = np.linspace(772, 896, 40)
    yh = y_top(xh) + 0.60 * (y_bot(xh) - y_top(xh)) + 2.6
    out = put(out, V_HL, stroke(np.stack([xh, yh], 1), [(0, 0.2), (0.3, 1.5), (0.8, 1.4), (1, 0.2)], SH) * cov)
    xh = np.linspace(800, 896, 40)
    yh = y_top(xh) + 4.0
    out = put(out, V_HL, stroke(np.stack([xh, yh], 1), [(0, 0.2), (0.4, 1.8), (0.8, 1.6), (1, 0.2)], SH) * cov)
    out = put(out, INK, stroke(top_c, [(0, 3.0), (0.1, 2.7), (0.5, 2.5), (0.9, 2.7), (1, 3.0)], SH))
    out = put(out, INK, stroke(bot_c, [(0, 3.0), (0.5, 3.2), (1, 3.0)], SH))
    return out, cov, poly


def part_visor_shadow(img, skinish):
    xs = XX.astype(float)
    dx = np.abs(xs - AX)
    yb = y_bot(xs) + 2.7
    depth = 10.0 - 4.0 * ((xs - AX) / 120.0) ** 2 + 0.9 * np.sin(xs / 9.0)
    a = np.clip(yb + depth - YY + 0.5, 0, 1) * np.clip(YY - yb + 1.5, 0, 1) * (dx < 122)
    mult = np.where(skinish[..., None], s2.SHAD_SKIN, s2.SHAD_HAIR)
    a3 = (a * (luma(img) > 40))[..., None]
    return img * (1 - a3) + img * mult * a3


def part_side_temple_locks(img):
    """stage2's side and temple locks, moved so the outer side locks stay inside the new crown outline, with their
    tops faded in over 14 px (no flat lock tops on the crown)."""
    fade = lambda y0: np.clip((YY - y0) / 14.0, 0, 1).astype(np.float32)
    img, _, _ = s2.draw_lock(img, [(677, 200), (665, 250), (655.5, 300), (655, 346), (661, 380)],
                             [(0, 22), (0.35, 20), (0.75, 11), (1, 0)], shade=(-1, 0.38, HAIR_SH2),
                             hl=(0.12, 0.45, 0.35, 2.0), ink_wk=((0, 2.0), (0.6, 2.2), (1, 0.4)), clip=fade(200))
    img, _, _ = s2.draw_lock(img, [(923, 200), (935, 250), (944.5, 300), (945, 346), (939, 380)],
                             [(0, 22), (0.35, 20), (0.75, 11), (1, 0)], shade=(1, 0.38, HAIR_SH2),
                             hl=(0.12, 0.45, -0.35, 2.0), ink_wk=((0, 2.0), (0.6, 2.2), (1, 0.4)), clip=fade(200))
    return img


def part_temple_locks(img):
    fade = np.clip((YY - 206) / 12.0, 0, 1).astype(np.float32)
    img, _, _ = s2.draw_lock(img, [(707, 206), (694, 236), (683, 270), (676.5, 305), (675.5, 340)],
                             [(0, 20), (0.3, 16), (0.72, 9), (1, 0)], shade=(-1, 0.42, HAIR_SH2),
                             hl=(0.12, 0.5, 0.3, 1.8), clip=fade)
    img, _, _ = s2.draw_lock(img, [(893, 206), (906, 236), (917, 270), (923.5, 305), (924.5, 340)],
                             [(0, 20), (0.3, 16), (0.72, 9), (1, 0)], shade=(1, 0.42, HAIR_SH2),
                             hl=(0.12, 0.5, -0.3, 1.8), clip=fade)
    return img


def part_left_lower_edge(img, bg, allowed):
    """r1's left outline flares out past the change mask below y 393 (it was cut there): a new outline from r1's at
    y 356 down to the shoulder line, staying 3 px inside the mask; background outside it, rim band inside."""
    E = catmull([(633.6, 350), (631.5, 366), (630.6, 382), (631.2, 398), (632.6, 414), (633.8, 428), (634.4, 440)],
                n_per=12)
    rows = (YY >= 352) & (YY <= 440) & allowed
    outside = np.vstack([E, [[560.0, 440.0], [560.0, 350.0]]])
    oc = fill_cov(outside, SH) * rows * np.clip((YY - 352) / 6.0, 0, 1)
    img = img * (1 - oc[..., None]) + bg * oc[..., None]
    inner = E + np.array([2.9, 0.0])
    img = put(img, s2.RIM_L, stroke(inner, [(0, 0.0), (0.12, 2.6), (1, 2.6)], SH) * rows)
    return put(img, INK, stroke(E, [(0, 2.3), (0.2, 2.8), (1, 2.9)], SH))


# ------------------------------------------------------------------ eyes as a multiply layer
def eye_ref_layer():
    """v16's local skin field around the eye (eye and lid area filled from the skin around it)."""
    img = load_rgb(eyemod.V16)
    Y = luma(img)
    r, b = img[..., 0], img[..., 2]
    L16 = eyemod.eye_layer_v16()
    core = ndi.binary_dilation(L16[..., 3] > 0, iterations=2)
    box = (YY > 215) & (YY < 315) & (XX > 790) & (XX < 935)
    known = (r - b > 40) & (Y > 120) & ~core & box
    ref = s2.norm_fill(img, known, box & ~known, sigmas=(4, 8, 16, 32))
    ref = cv2.GaussianBlur(ref.astype(np.float32), (0, 0), 2.0).astype(float)
    return np.dstack([ref, np.ones(SH)])


def eye_composite(img, lay, ref):
    col, a = lay[..., :3], lay[..., 3]
    r, g, b = col[..., 0], col[..., 1], col[..., 2]
    Yc = luma(col)
    skinlike = (r - b > 25)
    neutral_dark = (Yc < 50) & (np.abs(r - g) < 15) & (np.abs(g - b) < 15)
    m = ((skinlike | neutral_dark) & (a > 0))[..., None]
    ratio = np.clip(col / np.maximum(ref, 1.0), 0, 1.0)
    res = np.where(m, img * ratio, col)
    return img * (1 - a[..., None]) + res * a[..., None]


# ------------------------------------------------------------------ build
def build(kinds=('bare', 'clothed')):
    allowed = np.asarray(Image.open(os.path.join(F17, 'prep', 'allowed_mask_v16.png')).convert('L')) > 127
    bg = load_rgb(os.path.join(S1, 'bg.png'))
    v14 = {k: load_rgb(V14[k]) for k in ('clothed', 'bare')}
    Lb = np.asarray(Image.open(os.path.join(F17, 'maps', 'r1_bare_labels.png')))
    m1 = np.load(os.path.join(S1, 'masks.npz'))
    eyeR, eyeL = eyemod.layers()
    refl = eye_ref_layer()
    refR, refL = eyemod.place(refl, False)[..., :3], eyemod.place(refl, True)[..., :3]
    info = {}
    for kind in kinds:
        img = load_rgb(os.path.join(S1, 'base_%s.png' % kind))
        img, S, Spoly, scov, dist = part_silhouette(img, bg, allowed)
        img = s2.part_ahoge(img)
        img, T = part_dome(img, scov)
        img = part_bang_shadow(img)
        img = part_hairline(img)
        img = part_rim_outline(img, S, dist)
        img = part_left_lower_edge(img, bg, allowed)
        img = part_side_temple_locks(img)
        skin = np.isin(Lb, [3, 14]) | m1['unknown']
        skin &= (YY > 270) & (YY < 352) & (XX > 690) & (XX < 912)
        lum = luma(img)
        skin &= (img[..., 0] - img[..., 1] > 38) & (lum > 110)
        eyes_any = ndi.binary_dilation((eyeR[..., 3] > 0) | (eyeL[..., 3] > 0), iterations=2)
        lp, _, _, _ = lock_polygon(catmull(s2.LOCK_SPINE, n_per=16),
                                   [(0, 19), (0.25, 18), (0.45, 16), (0.7, 15.5), (1, 15.5)])
        lockm = ndi.binary_dilation(fill_cov(lp, SH) > 0.01, iterations=2)
        nosem = np.zeros(SH, np.uint8)
        cv2.fillPoly(nosem, [np.array([[786, 300], [800, 300], [806, 338], [788, 338]], np.int32)], 1)
        skin &= ~eyes_any & ~lockm & ~(nosem > 0)
        img, placed, flog = s2.part_freckles(img, skin)
        n_pl = int(sum(l['placed'] for l in flog))
        img, n_add = s2.top_up_freckles(img, skin, placed, flog, n_extra=max(0, 92 - n_pl))
        img = eye_composite(img, eyeR, refR)
        img = eye_composite(img, eyeL, refL)
        img, binfo = s2.part_brows(img)
        img = s2.part_nose_mouth(img)
        img = s2.part_chin_shadow(img)
        for E in (np.array([[898.0, 200.0], [893.0, 225.0], [888.0, 246.0], [884.6, 261.0]]),
                  np.array([[701.0, 200.0], [706.0, 225.0], [711.0, 246.0], [714.4, 261.0]])):
            img = put(img, INK, stroke(catmull(E, n_per=12), [(0, 0.2), (0.25, 1.5), (0.8, 1.5), (1, 0.2)], SH))
        img = part_temple_locks(img)
        img = s2.part_bangs(img)
        img = s2.part_signature_lock(img)
        if kind == 'clothed':
            skinish = (img[..., 0] - img[..., 1] > 45)
            img = part_visor_shadow(img, skinish)
            img, vcov, vpoly = part_visor(img)
        img = np.clip(np.rint(img), 0, 255)
        final = np.where(allowed[..., None], img, v14[kind])
        info[kind] = dict(freckles_mapped=n_pl, freckles_added=n_add, brow=binfo)
        save_rgb(os.path.join(OUTD, '%s_v17face.png' % kind), final)
    json.dump(info, open(os.path.join(WORK, 'build_info.json'), 'w'), indent=1)
    print(json.dumps(info))


if __name__ == '__main__':
    build(tuple(sys.argv[1:]) or ('bare', 'clothed'))
