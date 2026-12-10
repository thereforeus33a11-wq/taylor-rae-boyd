"""stage2.py - candidate A: the new front head drawn on the stage-1 base.

New, all crisp supersampled vector shapes in v14's ink and palette (no image-model pixels):
  silhouette (trimmed crown, symmetric), crown dome with cel shadow wedges, white sheen streaks and strand lines,
  rim light band, outline; ahoge; layered locks (side locks, temple locks, bangs, the signature lock, loose strands);
  thin brows with the notch in her LEFT (image-right) brow; nose ink hook; mouth line; thinner chin shadow;
  the visor (clothed): tall wide band worn down to the brows, maroon ends, crease, cast shadow.
Reused: v14's eyes (v16face pixels, rigid move + mirror, eyes.py), v14's own freckle dots (bank, re-placed
smaller and lighter), r1's face skin / jaw / neck / side hair (stage1.py, palette-transferred and re-inked).

Writes A/clothed_v17face.png and A/bare_v17face.png (full 1696x2528, v14 bytes outside the allowed mask).
"""
import json
import math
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
from geom import (INK, catmull, resample, arclen, normals, profile, lock_polygon, fill_cov, stroke,  # noqa: E402
                  over, EDGE_SIGMA)
import eyes as eyemod  # noqa: E402

S1 = os.path.join(F17, 'A', 'work', 's1')
OUTD = os.path.join(F17, 'A')
WORK = os.path.join(F17, 'A', 'work', 's2')
os.makedirs(WORK, exist_ok=True)
H, W = 2528, 1696
SH = (H, W)
YY, XX = np.mgrid[0:H, 0:W]
AX = 800.0

# ------------------------------------------------------------------ palette (v14)
HAIR = np.array([236., 214., 178.])
HAIR_SH = np.array([205., 178., 146.])     # strand shadow wedges
HAIR_SH2 = np.array([186., 157., 128.])    # lock shade side (v14 hair shadow cluster 183,153,125)
HAIR_HL = np.array([250., 247., 238.])
RIM_R = np.array([222., 247., 249.])
RIM_L = np.array([188., 199., 209.])
V_RED = np.array([203., 52., 49.])
V_SH = np.array([176., 41., 45.])
V_END_L = np.array([120., 29., 46.])
V_END_R = np.array([142., 34., 48.])
V_HL = np.array([221., 80., 72.])
V_UNDER = np.array([166., 86., 92.])
SHAD_HAIR = np.array([0.80, 0.74, 0.70])
SHAD_SKIN = np.array([0.83, 0.74, 0.67])
CHIN_INK = np.array([13., 9., 10.])

# ------------------------------------------------------------------ geometry (r1 frame)
CROWN_Y = 92.0


def hw_sil(y):
    """Half-width of the hair silhouette (outer edge of the fill) at row y."""
    y = np.asarray(y, float)
    t = np.clip((200.0 - y) / (200.0 - CROWN_Y), 0, 1)
    dome = 150.0 * np.clip(1 - t ** 1.7, 0, 1) ** (1 / 1.7)
    ky = np.array([200, 250, 300, 350, 400, 445.0])
    kw = np.array([150, 156, 160.5, 164, 166, 167.0])
    lower = np.interp(y, ky, kw)
    return np.where(y < 200, dome, lower)


def sil_curve():
    ys = np.concatenate([np.linspace(445, 200, 50), np.linspace(199, CROWN_Y + 6, 60),
                         CROWN_Y + 6 - (6 * (1 - np.cos(np.linspace(0, np.pi / 2, 12)))) ])
    ys = np.unique(np.round(ys, 3))[::-1]
    xr = AX + hw_sil(ys)
    right = np.stack([xr, ys], 1)                       # bottom-right up to near the crown
    # round top: a small arc through the crown
    top = np.array([[AX + 18, CROWN_Y + 1.6], [AX + 8, CROWN_Y + 0.3], [AX, CROWN_Y], [AX - 8, CROWN_Y + 0.3],
                    [AX - 18, CROWN_Y + 1.6]])
    right = right[right[:, 1] > CROWN_Y + 3]
    left = right[::-1].copy()
    left[:, 0] = 2 * AX - left[:, 0]
    P = np.vstack([right, top, left])
    return catmull(P[::2], n_per=6)


def y_bot(x):        # visor bottom edge
    u = (np.asarray(x, float) - AX) / 112.0
    return 217.0 + 15.0 * u * u


def y_top(x):        # visor top edge
    u = (np.asarray(x, float) - AX) / 112.0
    return 145.0 + 28.0 * u * u


def y_bound(x):
    """Lower edge of the drawn crown dome: the hairline (under the visor in clothed), with small up-notches
    between the bangs (bare shows them), sloping down at the sides where side locks cover the seam."""
    x = np.asarray(x, float)
    dx = np.abs(x - AX)
    yb = y_bot(x) - 0.8
    side = np.where(dx > 112, 233.0 - 0.8 + (dx - 112) * 0.55, yb)
    yb = np.where(dx > 112, side, yb)
    for gc, gw, d in ((761.0, 21.0, 9.0), (858.0, 19.0, 8.0)):
        yb = yb - d * np.clip(1 - np.abs(x - gc) / gw, 0, 1)
    return yb


# ------------------------------------------------------------------ helpers
def put(img, col, a, clip=None):
    if clip is not None:
        a = a * clip
    return over(img, col, a)


def edge_lines(img, left, right, wk, top_taper=True, clip=None, ink=INK):
    """Ink both edges of a lock (left/right edge polylines, top -> tip) with width knots wk."""
    for E in (left, right):
        knots = list(wk)
        if top_taper:
            knots = [(0.0, 0.0), (0.10, wk[0][1])] + [k for k in wk if k[0] > 0.10]
        a = stroke(E, knots, SH)
        img = put(img, ink, a, clip)
    return img


def draw_lock(img, spine, wk, shade=None, hl=None, ink_wk=((0, 1.7), (0.6, 1.9), (1.0, 0.35)), top_taper=True,
              clip=None, fill=HAIR, inner_lines=()):
    """A hair lock: fill + optional shade strip (offset knots, side) + optional white highlight streak + inked
    edges. spine: control points top -> tip. wk: width knots [(t, w)]."""
    C = catmull(spine, n_per=16)
    poly, left, right, D = lock_polygon(C, wk)
    cov = fill_cov(poly, SH)
    if clip is not None:
        cov = cov * clip
    img = put(img, fill, cov)
    if shade is not None:
        side, frac, col = shade        # side +1: the 'left' edge side (normal side), -1: the other side
        wk_s = [(t, w * frac) for t, w in wk]
        off = [(t, side * (w / 2 - w * frac / 2)) for t, w in wk]
        ps, _, _, _ = lock_polygon(C, wk_s, offset_knots=off)
        img = put(img, col, fill_cov(ps, SH) * cov)
    if hl is not None:
        t0, t1, offf, wmax = hl
        Ds, s = resample(D, 0.25)
        L = s[-1]
        sel = (s >= t0 * L) & (s <= t1 * L)
        N = normals(Ds)
        wloc = profile(s, L, wk)
        P = Ds[sel] + N[sel] * (offf * wloc[sel] / 2)[:, None]
        if len(P) > 3:
            a = stroke(P, [(0, 0.2), (0.3, wmax), (0.7, wmax * 0.8), (1, 0.15)], SH)
            img = put(img, HAIR_HL, a * cov)
    for (t0, t1, offf, wmax) in inner_lines:
        Ds, s = resample(D, 0.25)
        L = s[-1]
        sel = (s >= t0 * L) & (s <= t1 * L)
        N = normals(Ds)
        wloc = profile(s, L, wk)
        P = Ds[sel] + N[sel] * (offf * wloc[sel] / 2)[:, None]
        if len(P) > 3:
            a = stroke(P, [(0, 0.15), (0.3, wmax), (0.75, wmax), (1, 0.15)], SH)
            img = put(img, INK, a * cov)
    img = edge_lines(img, left, right, ink_wk, top_taper=top_taper, clip=clip)
    return img, cov, poly


def dist_inside(poly, ss=4, pad=4):
    """Distance (px) from the inside of polygon to its edge, supersampled."""
    P = np.asarray(poly, float)
    x0, y0 = int(P[:, 0].min()) - pad, max(int(P[:, 1].min()) - pad, 0)
    x1, y1 = int(P[:, 0].max()) + pad, min(int(P[:, 1].max()) + pad, H - 1)
    bw, bh = x1 - x0 + 1, y1 - y0 + 1
    m = np.zeros((bh * ss, bw * ss), np.uint8)
    hp = ((P - [x0, y0] + 0.5) * ss - 0.5) * 16
    cv2.fillPoly(m, [np.rint(hp).astype(np.int32)], 1, lineType=cv2.LINE_8, shift=4)
    d = cv2.distanceTransform(m, cv2.DIST_L2, 5) / ss
    d = cv2.resize(d, (bw, bh), interpolation=cv2.INTER_AREA)
    out = np.zeros(SH, np.float32)
    out[y0:y1 + 1, x0:x1 + 1] = d
    return out


def norm_fill(img, known, unknown, sigmas=(2, 4, 8, 16)):
    out = img.copy()
    todo = unknown.copy()
    for s in sigmas:
        k = known.astype(np.float32)
        num = np.stack([cv2.GaussianBlur((img[..., c] * k).astype(np.float32), (0, 0), s) for c in range(3)], -1)
        den = cv2.GaussianBlur(k, (0, 0), s)
        ok = todo & (den > 0.02)
        out[ok] = num[ok] / den[ok][:, None]
        todo &= ~ok
        if not todo.any():
            break
    return out


# ------------------------------------------------------------------ parts
def part_silhouette(img, bg, allowed):
    S = sil_curve()
    poly = np.vstack([S, [[S[-1, 0], 470], [S[0, 0], 470]]])
    scov = fill_cov(poly, SH)
    dist = dist_inside(poly)
    # 1) outside the new silhouette: v14 background texture (inside the allowed mask only)
    img = np.where(allowed[..., None], img * scov[..., None] + bg * (1 - scov[..., None]), img)
    # 2) inside, within 8 px of the edge below the dome: hair colour from deeper inside (removes r1's own outline
    #    and rim band wherever the new edge differs from r1's)
    yb = y_bound(XX)
    band = (dist > 0) & (dist < 8.5) & (YY > yb - 6) & allowed & (YY < 446)
    known = (dist >= 9) & (dist < 15) & (YY > yb - 6) & (YY < 446)
    lum = luma(img)
    known &= (lum > 120)                               # hair fill only (no ink lines)
    fill = norm_fill(img, known, band, sigmas=(2, 3, 5, 8))
    img = np.where(band[..., None], fill, img)
    return img, S, poly, scov, dist


def part_ahoge(img):
    # r1's ahoge (lines L000 / L001), moved down with the crown (r1 crown 70 -> 92: +22)
    J = json.load(open(os.path.join(F17, 'maps', 'r1_bare_lines.json')))
    lines = {l['id']: np.asarray(l['pts'], float) for l in J['lines']}
    e1 = lines['L001'].copy()            # crown (795,60) -> tip (937,48): inner/lower edge
    e2 = lines['L000'][::-1].copy()      # crown (796,59) -> tip (939,46): outer/upper edge
    dy = 22.0
    e1[:, 1] += dy
    e2[:, 1] += dy
    # spine = mean of the two edges (resampled to the same count)
    a1, s1 = resample(e1, 1.0)
    a2, s2 = resample(e2, 1.0)
    n = min(len(a1), len(a2))
    a1 = a1[np.linspace(0, len(a1) - 1, n).astype(int)]
    a2 = a2[np.linspace(0, len(a2) - 1, n).astype(int)]
    sp = (a1 + a2) / 2
    w = np.linalg.norm(a1 - a2, axis=1)
    # extend the base down into the dome (it is covered by the dome fill there)
    base_ext = np.array([[sp[0, 0] + 1.0, sp[0, 1] + 10.0]])
    sp = np.vstack([base_ext, sp])
    w = np.concatenate([[w[0]], w])
    sp_s = ndi.gaussian_filter1d(sp, 2.0, axis=0, mode='nearest')
    ws = ndi.gaussian_filter1d(np.clip(w, 0, None), 3.0, mode='nearest')
    s = arclen(sp_s)
    t = s / s[-1]
    ws = np.minimum(ws, np.interp(t, [0, 0.85, 1.0], [ws.max(), ws.max(), 0.4]))
    wk = list(zip(t[::4], ws[::4])) + [(1.0, 0.0)]
    img, cov, poly = draw_lock(img, sp_s[::4].tolist() + [sp_s[-1].tolist()], wk,
                               ink_wk=((0, 1.5), (0.5, 1.6), (0.92, 1.0), (1.0, 0.3)), top_taper=False,
                               hl=(0.12, 0.45, 0.25, 1.4))
    return img


def theta_curve(theta, ya, yb_, n=60):
    ys = np.linspace(ya, yb_, n)
    return np.stack([AX + theta * hw_sil(ys), ys], 1)


def part_dome(img, S):
    yb = y_bound(XX)
    Spoly = np.vstack([S, [[S[-1, 0], 470], [S[0, 0], 470]]])
    T = fill_cov(Spoly, SH) * np.clip(yb - YY + 0.5, 0, 1)
    # side seam: feather 2 px where the dome meets r1's side hair (|dx| > 112)
    side = np.abs(XX - AX) > 112
    T = np.where(side, fill_cov(Spoly, SH) * np.clip((yb - YY) / 3.0 + 0.5, 0, 1), T)
    img = put(img, HAIR, T)
    # strand shadow wedges: theta centre, theta half-width at the bottom, top y, bottom y
    wedges = [(-0.86, 0.10, 112, 260), (-0.62, 0.06, 128, 240), (-0.33, 0.05, 140, 232), (-0.05, 0.04, 150, 228),
              (0.30, 0.05, 136, 232), (0.58, 0.06, 122, 240), (0.84, 0.09, 112, 260)]
    for c, dw, ya, yb_ in wedges:
        ys = np.linspace(ya, yb_, 50)
        f = ((ys - ya) / (yb_ - ya)) ** 0.8
        hw_ = hw_sil(ys)
        xl = AX + (c - dw * f) * hw_
        xr = AX + (c + dw * f) * hw_
        poly = np.vstack([np.stack([xl, ys], 1), np.stack([xr, ys], 1)[::-1]])
        img = put(img, HAIR_SH, fill_cov(poly, SH) * T)
    # broad shade along the left (shadow) side of the dome
    ys = np.linspace(100, 262, 60)
    xl = AX - hw_sil(ys) - 3
    xin = AX - hw_sil(ys) * (0.90 - 0.04 * np.sin((ys - 100) / 162 * np.pi))
    poly = np.vstack([np.stack([xl, ys], 1), np.stack([xin, ys], 1)[::-1]])
    img = put(img, HAIR_SH, fill_cov(poly, SH) * T)
    # white sheen streaks (the ring): arcs at y_ring(theta)
    def yring(th):
        return 117.0 + 15.0 * th * th
    for th0, th1, wmax in ((-0.66, -0.47, 2.2), (-0.40, -0.13, 3.2), (-0.07, 0.22, 3.6), (0.28, 0.50, 3.0),
                           (0.56, 0.72, 2.2)):
        th = np.linspace(th0, th1, 30)
        ys = yring(th)
        xs = AX + th * hw_sil(ys)
        a = stroke(np.stack([xs, ys], 1), [(0, 0.2), (0.35, wmax), (0.65, wmax * 0.85), (1, 0.2)], SH)
        img = put(img, HAIR_HL, a * T)
    # short glints below the ring
    for th, ya, yb_, wm in ((-0.22, 125, 140, 1.4), (0.12, 127, 145, 1.5), (0.40, 126, 140, 1.2)):
        P = theta_curve(th, ya, yb_, 20)
        a = stroke(P, [(0, 0.2), (0.4, wm), (1, 0.1)], SH)
        img = put(img, HAIR_HL, a * T)
    # strand lines (ink, thin, tapered)
    strands = [(-0.80, 128, 262, 1.5), (-0.55, 108, 238, 1.4), (-0.30, 100, 200, 1.3), (-0.12, 133, 225, 1.2),
               (0.10, 98, 190, 1.3), (0.36, 104, 214, 1.4), (0.62, 112, 236, 1.4), (0.82, 132, 262, 1.5)]
    for th, ya, yb_, wm in strands:
        P = theta_curve(th, ya, yb_, 60)
        a = stroke(P, [(0, 0.1), (0.25, wm), (0.7, wm), (1, 0.2)], SH)
        img = put(img, INK, a * T)
    return img, T


def part_hairline(img):
    xs = np.linspace(683, 917, 120)
    P = np.stack([xs, y_bound(xs) + 0.2], 1)
    a = stroke(P, [(0, 0.6), (0.06, 1.7), (0.94, 1.7), (1, 0.6)], SH)
    return put(img, INK, a)


def part_rim_outline(img, S, Spoly, dist, allowed):
    side = np.tanh((XX - AX) / 55.0)
    wr = 3.4 + 1.2 * side
    col_t = ((side + 1) / 2)[..., None]
    col = RIM_L * (1 - col_t) + RIM_R * col_t
    a = np.clip(wr - dist + 0.5, 0, 1) * (dist > 0)
    a = a * (YY < 446)
    img = put(img, col, a)
    # outline: heavier on the shadow (left) side
    s = arclen(S)
    t = s / s[-1]
    wk = [(0.0, 2.9), (0.25, 2.7), (0.5, 2.5), (0.75, 2.8), (1.0, 3.1)]
    ao = stroke(S, wk, SH)
    img = put(img, INK, ao)
    return img


def part_side_locks(img):
    # outer side locks (their outer edge forms the silhouette over a stretch, tips layered over the curtain)
    img, _, _ = draw_lock(img, [(670, 196), (657, 248), (648.5, 300), (649.5, 346), (657, 380)],
                          [(0, 24), (0.35, 22), (0.75, 12), (1, 0)], shade=(-1, 0.38, HAIR_SH2),
                          hl=(0.10, 0.45, 0.35, 2.0), ink_wk=((0, 2.0), (0.6, 2.2), (1, 0.4)))
    img, _, _ = draw_lock(img, [(930, 196), (943, 248), (951.5, 300), (950.5, 346), (943, 380)],
                          [(0, 24), (0.35, 22), (0.75, 12), (1, 0)], shade=(1, 0.38, HAIR_SH2),
                          hl=(0.10, 0.45, -0.35, 2.0), ink_wk=((0, 2.0), (0.6, 2.2), (1, 0.4)))
    return img


def part_temple_locks(img):
    # temple locks framing the face, inner edges just outside the liner wings
    img, _, _ = draw_lock(img, [(707, 210), (694, 238), (683, 270), (676.5, 305), (675.5, 340)],
                          [(0, 20), (0.3, 16), (0.72, 9), (1, 0)], shade=(-1, 0.42, HAIR_SH2),
                          hl=(0.12, 0.5, 0.3, 1.8))
    img, _, _ = draw_lock(img, [(893, 210), (906, 238), (917, 270), (923.5, 305), (924.5, 340)],
                          [(0, 20), (0.3, 16), (0.72, 9), (1, 0)], shade=(1, 0.42, HAIR_SH2),
                          hl=(0.12, 0.5, -0.3, 1.8))
    return img


def part_bangs(img):
    # thin strand crossing the outer third of the L brow
    img, _, _ = draw_lock(img, [(729, 208), (725, 232), (718.5, 258)], [(0, 7), (0.5, 4.5), (1, 0)],
                          ink_wk=((0, 1.3), (0.6, 1.4), (1, 0.3)), shade=(-1, 0.4, HAIR_SH2))
    # centre strand: from under the visor down past the R brow's inner end to the R eye's inner corner
    img, _, _ = draw_lock(img, [(828, 208), (826, 236), (821.5, 263)], [(0, 9), (0.55, 6), (1, 0)],
                          ink_wk=((0, 1.5), (0.6, 1.6), (1, 0.3)), shade=(1, 0.42, HAIR_SH2),
                          hl=(0.15, 0.5, -0.2, 1.2))
    return img


LOCK_SPINE = [(815, 200), (808.5, 225), (801.5, 245), (793.5, 263), (782.5, 282), (771.5, 298), (760.5, 310),
              (749, 322), (737.5, 334), (727, 346), (717, 358)]


def part_signature_lock(img):
    """The signature lock over the image-left cheek, from under the visor between the eyes; its lower end
    fades into r1's own (re-inked) lock, which it is aligned with, over y 322-352."""
    fade = np.clip((352.0 - YY) / 30.0, 0, 1).astype(np.float32)
    wk = [(0, 19), (0.25, 18), (0.45, 16), (0.7, 15.5), (1, 15.5)]
    img, cov, poly = draw_lock(img, LOCK_SPINE, wk, shade=(-1, 0.33, HAIR_SH2), hl=(0.08, 0.62, 0.42, 2.4),
                               ink_wk=((0, 2.0), (0.5, 2.1), (1, 2.1)), top_taper=True, clip=fade)
    return img


def part_brows(img):
    """Thin arched brows (about 2.8 px, v14 ink), her LEFT (image-right) brow with the notch (DECISIONS V2):
    a clean slit perpendicular to the brow at 0.63-0.68 of its length from the inner end, both pieces at full
    weight up to the slit."""
    out = img
    # image-left brow (her right): outer end -> inner end
    L = catmull([(711.5, 233.0), (724, 227.2), (741, 224.4), (759, 225.0), (774, 228.0), (783, 231.4)], n_per=20)
    a = stroke(L, [(0, 0.5), (0.12, 2.2), (0.35, 2.8), (0.8, 3.1), (0.94, 2.9), (1, 1.6)], SH)
    out = put(out, INK, a)
    # image-right brow (her left): inner end -> outer end (mirror of the left one)
    R = L[::-1].copy()
    R[:, 0] = 2 * AX - R[:, 0]
    s = arclen(R)
    t = s / s[-1]
    a = stroke(R, [(0, 1.6), (0.06, 2.9), (0.2, 3.1), (0.65, 2.8), (0.88, 2.2), (1, 0.5)], SH)
    # notch: a slit perpendicular to the brow at t 0.63..0.68 (about 3 px), supersampled band
    i0 = np.searchsorted(t, 0.630)
    i1 = np.searchsorted(t, 0.675)
    pc = (R[i0] + R[i1]) / 2
    tang = R[i1] - R[i0]
    gap = np.linalg.norm(tang)
    tang /= np.linalg.norm(tang)
    nrm = np.array([-tang[1], tang[0]])
    hl, hw_ = gap / 2, 6.0
    band = np.array([pc - tang * hl - nrm * hw_, pc + tang * hl - nrm * hw_, pc + tang * hl + nrm * hw_,
                     pc - tang * hl + nrm * hw_])
    cut = fill_cov(band, SH, edge_sigma=0.25)
    a = a * (1 - cut)
    out = put(out, INK, a)
    return out, dict(notch_centre=pc.tolist(), notch_gap_px=float(gap), notch_t=(0.630, 0.675))


def part_nose_mouth(img):
    # nose: short tapered ink hook along the shaded side of r1's nose, ending at the tip with a small turn
    N = catmull([(791.2, 314.0), (793.6, 322.5), (796.2, 330.0), (798.2, 333.4), (801.6, 334.4)], n_per=16)
    img = put(img, INK, stroke(N, [(0, 0.2), (0.35, 1.4), (0.75, 1.9), (0.92, 1.5), (1, 0.4)], SH))
    # mouth: one thin closed line (N1), centred, very slight curve
    M = catmull([(782.0, 363.6), (790.5, 362.7), (800.5, 362.5), (810.5, 362.7), (819.0, 363.6)], n_per=16)
    img = put(img, INK, stroke(M, [(0, 0.5), (0.14, 1.6), (0.5, 2.0), (0.86, 1.6), (1, 0.5)], SH))
    return img


def part_chin_shadow(img):
    """r1's under-jaw shadow is 17 px at the middle (originals: thinner): refill its lower part with the neck tone
    below it and give it a new crisp lower edge (10 px at the middle)."""
    Y = luma(img)
    xs = np.arange(767, 834)
    tops, bots = [], []
    for x in xs:
        col = Y[370:440, x]
        dk = np.nonzero(col < 50)[0]
        if len(dk) == 0:
            tops.append(np.nan)
            bots.append(np.nan)
            continue
        # first dark run
        r0 = dk[0]
        r1_ = r0
        while r1_ + 1 < len(col) and col[r1_ + 1] < 50:
            r1_ += 1
        tops.append(370 + r0)
        bots.append(370 + r1_)
    tops = np.array(tops, float)
    bots = np.array(bots, float)
    ok = np.isfinite(tops)
    tops = np.interp(xs, xs[ok], tops[ok])
    bots = np.interp(xs, xs[ok], bots[ok])
    bots = np.minimum(bots, tops + 19)
    tops_s = ndi.gaussian_filter1d(tops, 2.0)
    dxn = (xs - AX) / 44.0
    thick = 10.5 - 4.5 * dxn * dxn
    newb = tops_s + np.maximum(thick, 3.0)
    newb = np.minimum(newb, bots)
    out = img.copy()
    for i, x in enumerate(xs):
        y0 = int(math.floor(newb[i])) - 1
        y1 = int(bots[i]) + 1
        if y1 <= y0:
            continue
        ref = img[min(y1 + 3, 445), x]
        ref2 = img[min(y1 + 7, 447), x]
        for yy in range(y0, y1 + 1):
            out[yy, x] = (ref * 0.6 + ref2 * 0.4)
    # smooth that refill a little along x (neck tone is flat)
    # new shadow polygon: from 3 px above the old top (already dark) to the new bottom
    poly = np.vstack([np.stack([xs, tops_s - 3], 1), np.stack([xs, newb], 1)[::-1]])
    a = fill_cov(poly, SH)
    out = put(out, CHIN_INK, a)
    return out


def part_freckles(img, skin, seed=7, k_contrast=0.62, tint=0.6, shrink=0.50):
    """v14's own dots (freckle bank sprites), mapped into the band by the registration transforms, made smaller
    (only the darker core pixels of each sprite) and lighter / redder (DECISIONS V4)."""
    bank = np.load(os.path.join(F17, 'work', 'frk', 'v14bank.npz'))
    sprites = bank['sprites']
    R = int(bank['R'])
    meta = json.load(open(os.path.join(F17, 'work', 'frk', 'v14bank.json')))['dots']
    reg = json.load(open(os.path.join(F17, 'maps', 'registration_r1.json')))['features']
    Y = luma(img)
    u8 = np.clip(img, 0, 255).astype(np.uint8)
    src = skin.copy()
    _, (iy, ix) = ndi.distance_transform_edt(~src, return_indices=True)
    filled = u8[iy, ix]
    med = np.stack([cv2.medianBlur(np.ascontiguousarray(filled[..., c]), 11) for c in range(3)], -1).astype(float)
    allowed = ndi.binary_erosion(skin, iterations=2)
    placed = np.zeros(SH, bool)
    out = img.copy()
    rng = np.random.default_rng(seed)
    log = []
    target = np.array([188.0, 106.0, 82.0])

    def try_place(sp_id, tx, ty):
        sp = sprites[sp_id]
        ratio, m = sp[..., :3], sp[..., 3] > 0.5
        dark = 1 - (ratio @ [0.299, 0.587, 0.114])
        dark = np.where(m, dark, 0)
        if dark.max() <= 0.02:
            return False
        core = m & (dark >= shrink * dark.max())
        if core.sum() == 0:
            return False
        for dx, dy in [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1), (2, 0), (-2, 0),
                       (0, 2), (0, -2)]:
            x, y = int(round(tx)) + dx, int(round(ty)) + dy
            win = (slice(y - R, y + R + 1), slice(x - R, x + R + 1))
            if not allowed[win][core].all():
                continue
            if (ndi.binary_dilation(placed[win], iterations=1) & core).any():
                continue
            sk = skin[win]
            if sk.sum() >= 10 and Y[win][sk].std() > 8:
                continue
            rr = 1 - k_contrast * (1 - ratio)
            newpx = med[win] * rr
            Yp = luma(newpx)[..., None]
            Yb = luma(med[win])[..., None]
            tgt = target / luma(target) * Yp
            w = tint * np.clip((Yb - Yp) / 25.0, 0, 1)
            newpx = newpx * (1 - w) + tgt * w
            o = out[win]
            o[core] = newpx[core]
            out[win] = o
            placed[win] |= core
            return (x, y)
        return False
    for m_ in meta:
        if m_['area'] >= 6 and m_.get('elong', 1) > 3.0:
            continue
        key = {'L': 'freckle_L', 'R': 'freckle_R', 'nose': 'freckle_nose'}[m_['side']]
        A = np.asarray(reg[key]['A'], float)
        tx = A[0, 0] * m_['x'] + A[0, 1] * m_['y'] + A[0, 2]
        ty = A[1, 0] * m_['x'] + A[1, 1] * m_['y'] + A[1, 2]
        r = try_place(m_['id'], tx, ty)
        log.append(dict(id=m_['id'], target=[tx, ty], placed=bool(r), at=r if r else None))
    return out, placed, log


def top_up_freckles(img, skin, placed, log, n_extra, seed=11, k_contrast=0.62, tint=0.6, shrink=0.5):
    """Extra dots (each a different v14 sprite, at free skin spots inside the band's density) so the dot count
    stays at v14's while the dots are smaller and lighter."""
    bank = np.load(os.path.join(F17, 'work', 'frk', 'v14bank.npz'))
    sprites = bank['sprites']
    R = int(bank['R'])
    meta = json.load(open(os.path.join(F17, 'work', 'frk', 'v14bank.json')))['dots']
    rng = np.random.default_rng(seed)
    pts = np.array([l['at'] for l in log if l['placed']], float)
    # density: sample near existing dots (within the cheek bands), avoid the nose bridge centre
    Y = luma(img)
    u8 = np.clip(img, 0, 255).astype(np.uint8)
    _, (iy, ix) = ndi.distance_transform_edt(~skin, return_indices=True)
    filled = u8[iy, ix]
    med = np.stack([cv2.medianBlur(np.ascontiguousarray(filled[..., c]), 11) for c in range(3)], -1).astype(float)
    allowed = ndi.binary_erosion(skin, iterations=2)
    out = img.copy()
    target = np.array([188.0, 106.0, 82.0])
    usable = [m for m in meta if not (m['area'] >= 6 and m.get('elong', 1) > 3.0) and m['area'] <= 9]
    added = 0
    tries = 0
    while added < n_extra and tries < 4000:
        tries += 1
        base = pts[rng.integers(len(pts))]
        tx, ty = base + rng.normal(0, 7, 2)
        if not (700 <= tx <= 900 and 282 <= ty <= 345):
            continue
        sp_id = usable[rng.integers(len(usable))]['id']
        sp = sprites[sp_id]
        ratio, m = sp[..., :3], sp[..., 3] > 0.5
        dark = np.where(m, 1 - (ratio @ [0.299, 0.587, 0.114]), 0)
        if dark.max() <= 0.05:
            continue
        core = m & (dark >= shrink * dark.max())
        x, y = int(round(tx)), int(round(ty))
        win = (slice(y - R, y + R + 1), slice(x - R, x + R + 1))
        if not allowed[win][core].all():
            continue
        if (ndi.binary_dilation(placed[win], iterations=2) & core).any():
            continue
        sk = skin[win]
        if sk.sum() >= 10 and Y[win][sk].std() > 8:
            continue
        rr = 1 - k_contrast * (1 - ratio)
        newpx = med[win] * rr
        Yp = luma(newpx)[..., None]
        Yb = luma(med[win])[..., None]
        w = tint * np.clip((Yb - Yp) / 25.0, 0, 1)
        newpx = newpx * (1 - w) + (target / luma(target) * Yp) * w
        o = out[win]
        o[core] = newpx[core]
        out[win] = o
        placed[win] |= core
        added += 1
    return out, added


def part_visor(img):
    """Tall wide visor band worn down to the brows (DECISIONS V1): symmetric shape, maroon ends, crease,
    lighting from the upper right (left part in shadow, as the hair's rim light), crisp outline."""
    xt = np.linspace(694, 906, 23)
    top_pts = [(684.5, 233.0), (683.4, 214), (685.2, 194), (689.5, 180)] + [(x, float(y_top(x))) for x in xt] + \
              [(910.5, 180), (914.8, 194), (916.6, 214), (915.5, 233.0)]
    top_c = catmull(top_pts, n_per=10)
    xb = np.linspace(915.5, 684.5, 25)
    bot_c = np.stack([xb, y_bot(xb)], 1)
    bot_c[0] = top_c[-1]
    bot_c[-1] = top_c[0]
    poly = np.vstack([top_c, bot_c[1:-1]])
    cov = fill_cov(poly, SH)
    out = put(img, V_RED, cov)
    # shadow on the left part (cel boundary curve)
    ys = np.linspace(140, 240, 30)
    xb_sh = 757 - 16 * ((ys - 140) / 100.0) + 3 * np.sin((ys - 140) / 100 * np.pi)
    sh = np.vstack([[[640, 140]], np.stack([xb_sh, ys], 1), [[640, 240]]])
    out = put(out, V_SH, fill_cov(sh, SH) * cov)
    # maroon ends (the band turning back around the head)
    ys = np.linspace(170, 236, 30)
    xl_end = 707.5 - 3.5 * np.sin((ys - 170) / 66 * np.pi)
    endl = np.vstack([[[650, 170]], np.stack([xl_end, ys], 1), [[650, 236]]])
    out = put(out, V_END_L, fill_cov(endl, SH) * cov)
    xr_end = 897.0 + 3.0 * np.sin((ys - 170) / 66 * np.pi)
    endr = np.vstack([[[950, 170]], np.stack([xr_end, ys], 1), [[950, 236]]])
    out = put(out, V_END_R, fill_cov(endr, SH) * cov)
    # underside sliver on the far left edge (pinkish rim, as r1 / 682ff3a1)
    ys = np.linspace(186, 232, 20)
    x_out = 684.0 + (ys - 186) * 0.0
    sl = np.vstack([np.stack([np.full_like(ys, 682.0), ys], 1), np.stack([np.full_like(ys, 688.6) - 0.6 * np.sin((ys - 186) / 46 * np.pi), ys], 1)[::-1]])
    out = put(out, V_UNDER, fill_cov(sl, SH) * cov)
    # crease line at 0.63 of the height, tapered at both ends
    xc = np.linspace(693, 907, 60)
    yc = y_top(xc) + 0.63 * (y_bot(xc) - y_top(xc))
    C = np.stack([xc, yc], 1)
    out = put(out, INK, stroke(C, [(0, 0.3), (0.12, 1.7), (0.5, 1.9), (0.88, 1.7), (1, 0.3)], SH) * cov)
    # thin light edge just below the crease on the lit side, and along the top edge (fold sheen)
    xh = np.linspace(778, 896, 40)
    yh = y_top(xh) + 0.63 * (y_bot(xh) - y_top(xh)) + 2.6
    out = put(out, V_HL, stroke(np.stack([xh, yh], 1), [(0, 0.2), (0.3, 1.5), (0.8, 1.4), (1, 0.2)], SH) * cov)
    xh = np.linspace(805, 893, 40)
    yh = y_top(xh) + 4.2
    out = put(out, V_HL, stroke(np.stack([xh, yh], 1), [(0, 0.2), (0.4, 1.8), (0.8, 1.6), (1, 0.2)], SH) * cov)
    # outline: closed, heavier along the bottom edge
    s_top = arclen(top_c)
    out = put(out, INK, stroke(top_c, [(0, 3.1), (0.12, 2.6), (0.5, 2.5), (0.88, 2.6), (1, 3.1)], SH))
    out = put(out, INK, stroke(bot_c, [(0, 3.1), (0.5, 3.2), (1, 3.1)], SH))
    return out, cov, poly


def part_visor_shadow(img, skinish):
    """Cast shadow of the visor on the bangs and forehead below it (v14's own clothed/bare multipliers)."""
    xs = XX.astype(float)
    dx = np.abs(xs - AX)
    yb = y_bot(xs) + 1.0
    depth = 11.5 - 4.5 * ((xs - AX) / 116.0) ** 2 + 0.9 * np.sin(xs / 9.0)
    a = np.clip(yb + depth - YY + 0.5, 0, 1) * np.clip(YY - yb + 1.5, 0, 1) * (dx < 118)
    mult = np.where(skinish[..., None], SHAD_SKIN, SHAD_HAIR)
    shaded = img * mult
    a3 = a[..., None]
    lum = luma(img)[..., None]
    a3 = a3 * (lum > 40)          # ink stays ink
    return img * (1 - a3) + shaded * a3


# ------------------------------------------------------------------ build
def build():
    allowed = np.asarray(Image.open(os.path.join(F17, 'prep', 'allowed_mask_v16.png')).convert('L')) > 127
    bg = load_rgb(os.path.join(S1, 'bg.png'))
    v14 = {k: load_rgb(V14[k]) for k in ('clothed', 'bare')}
    Lb = np.asarray(Image.open(os.path.join(F17, 'maps', 'r1_bare_labels.png')))
    m1 = np.load(os.path.join(S1, 'masks.npz'))
    results = {}
    info = {}
    eyeR, eyeL = eyemod.layers()
    for kind in ('bare', 'clothed'):
        img = load_rgb(os.path.join(S1, 'base_%s.png' % kind))
        img, S, Spoly, scov, dist = part_silhouette(img, bg, allowed)
        img = part_ahoge(img)
        img, T = part_dome(img, S)
        img = part_hairline(img)
        img = part_rim_outline(img, S, Spoly, dist, allowed)
        img = part_side_locks(img)
        # face: freckles, eyes, brows, nose, mouth, chin shadow
        skin = np.isin(Lb, [3, 14]) | m1['unknown']
        skin &= (YY > 270) & (YY < 352) & (XX > 690) & (XX < 912)
        lum = luma(img)
        r_, g_ = img[..., 0], img[..., 1]
        skin &= (r_ - g_ > 38) & (lum > 110)
        eyes_any = ndi.binary_dilation((eyeR[..., 3] > 0) | (eyeL[..., 3] > 0), iterations=2)
        lp, _, _, _ = lock_polygon(catmull(LOCK_SPINE, n_per=16), [(0, 19), (0.25, 18), (0.45, 16), (0.7, 15.5), (1, 15.5)])
        lockm = ndi.binary_dilation(fill_cov(lp, SH) > 0.01, iterations=2)
        nosem = np.zeros(SH, np.uint8)
        cv2.fillPoly(nosem, [np.array([[786, 300], [800, 300], [806, 338], [788, 338]], np.int32)], 1)
        skin &= ~eyes_any & ~lockm & ~(nosem > 0)
        img, placed, flog = part_freckles(img, skin)
        n_pl = int(sum(l['placed'] for l in flog))
        img, n_add = top_up_freckles(img, skin, placed, flog, n_extra=max(0, 92 - n_pl))
        for lay in (eyeR, eyeL):
            img = over(img, lay[..., :3], lay[..., 3])
        img, binfo = part_brows(img)
        img = part_nose_mouth(img)
        img = part_chin_shadow(img)
        img = part_temple_locks(img)
        img = part_bangs(img)
        img = part_signature_lock(img)
        if kind == 'clothed':
            lum = luma(img)
            skinish = (img[..., 0] - img[..., 1] > 45)
            img = part_visor_shadow(img, skinish)
            img, vcov, vpoly = part_visor(img)
        img = np.clip(np.rint(img), 0, 255)
        final = np.where(allowed[..., None], img, v14[kind])
        results[kind] = final
        info[kind] = dict(freckles_mapped=n_pl, freckles_added=n_add, brow=binfo)
        save_rgb(os.path.join(OUTD, '%s_v17face.png' % kind), final)
    json.dump(info, open(os.path.join(WORK, 'build_info.json'), 'w'), indent=1)
    print(json.dumps(info, indent=1))


if __name__ == '__main__':
    build()
