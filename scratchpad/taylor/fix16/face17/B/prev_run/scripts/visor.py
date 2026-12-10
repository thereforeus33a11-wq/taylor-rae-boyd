#!/usr/bin/env python3
"""visor.py - the new visor for the clothed front head (DECISIONS V point 1, from 7570699c / 682ff3a1 / 33a7fbe2):
a TALL, WIDE band worn high (top 140 at the axis, small crown cap above), its brim edge just above the brows
(216 at the axis), symmetric about x 800; bright red front, maroon shadowed image-left end with a pink edge light,
darker crimson image-right end, a crease line across the band (band / bill), crisp black outline in v14's ink,
and a cel cast shadow on the hair and forehead under the brim (v14's own shadow multipliers).
Usage as a module: add_visor(img, labels) -> (img, visor_mask, shadow_cov)
"""
import os, sys
import numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from draw import spline, taper_w, stroke, fill, comp, mult, INK

AX = 800.0
RED = np.array([203, 52, 49.])
RED_LIT = np.array([210, 62, 58.])
MAROON = np.array([122, 30, 49.])
CRIMSON = np.array([156, 38, 44.])
PINK = np.array([171, 92, 110.])
SH_HAIR = np.array([0.779, 0.720, 0.674])
SH_SKIN = np.array([0.817, 0.723, 0.657])

TOP_Y, TOP_C = 140.0, 0.0026      # top edge y = TOP_Y + TOP_C dx^2
BOT_Y, BOT_C = 216.0, 0.00075     # brim edge
CR_Y, CR_C = 192.5, 0.0017        # crease
TOP_HW, BOT_HW = 107.0, 119.0     # half widths at the top and bottom corners


def ytop(x):
    return TOP_Y + TOP_C * (x - AX) ** 2


def ybot(x):
    return BOT_Y + BOT_C * (x - AX) ** 2


def ycr(x):
    return CR_Y + CR_C * (x - AX) ** 2


def outline_poly():
    xs = np.linspace(AX - TOP_HW, AX + TOP_HW, 120)
    top = np.stack([xs, ytop(xs)], 1)
    # right end: slightly convex edge from the top corner out to the bottom corner
    re = spline([(AX + TOP_HW, ytop(AX + TOP_HW)), (AX + TOP_HW + 7.5, 197.0), (AX + BOT_HW, ybot(AX + BOT_HW))])
    xb = np.linspace(AX + BOT_HW, AX - BOT_HW, 140)
    bot = np.stack([xb, ybot(xb)], 1)
    le = re[::-1].copy(); le[:, 0] = 2 * AX - le[:, 0]
    le = le[::-1][::-1]
    # left end mirrors the right end, traversed bottom -> top
    le = re.copy(); le[:, 0] = 2 * AX - le[:, 0]; le = le[::-1]
    return np.vstack([top, re[1:], bot[1:], le[1:]]), top, re, bot, le


def add_visor(img, lab):
    H, W = img.shape[:2]
    out = img.copy()
    poly, top, re, bot, le = outline_poly()
    # --- cast shadow under the brim (on hair and skin), a cel band with a gently waving lower edge
    xs = np.linspace(AX - BOT_HW - 6, AX + BOT_HW + 6, 200)
    depth = 9.0 + 2.5 * np.sin((xs - AX) / 23.0) + 1.5 * np.cos((xs - AX) / 9.0) + 0.012 * np.abs(xs - AX)
    sh_top = np.stack([xs, ybot(np.clip(xs, AX - BOT_HW, AX + BOT_HW)) - 4], 1)
    sh_bot = np.stack([xs[::-1], (ybot(np.clip(xs, AX - BOT_HW, AX + BOT_HW)) + depth)[::-1]], 1)
    shc = fill((H, W), np.vstack([sh_top, sh_bot]))
    # taper the shadow off at the two ends
    yy, xx = np.mgrid[0:H, 0:W]
    endf = np.clip((BOT_HW + 4 - np.abs(xx - AX)) / 10.0, 0, 1)
    shc = shc * endf
    is_skin = np.isin(lab, [3, 14, 10, 9, 12])
    is_hair = np.isin(lab, [2, 13, 11])
    m = np.where(is_skin[..., None], SH_SKIN, SH_HAIR)
    ok = (is_skin | is_hair)
    out = mult(out, shc * ok, m)
    # --- body fills
    body = fill((H, W), poly)
    # base red with a slight lit zone right of centre (soft, like the comic's airbrushed band)
    g = np.exp(-(((xx - 840) / 70.0) ** 2 + ((yy - 165) / 25.0) ** 2))
    base = RED[None, None, :] * (1 - 0.35 * g[..., None]) + RED_LIT[None, None, :] * 0.35 * g[..., None]
    out = comp(out, body, base)
    # maroon shadow zone on the image-left part (cel boundary slanting from x 734 at the top to 722 at the brim)
    zl = np.vstack([le, [(AX - BOT_HW - 2, ybot(AX - BOT_HW) + 2)],
                    spline([(722.0, ybot(722) + 3), (727.0, 185.0), (735.0, ytop(735) - 3)])[::-1][::-1]])
    zl_poly = np.vstack([[(AX - TOP_HW - 3, ytop(AX - TOP_HW) - 3)], [(735.0, ytop(735) - 4)],
                         spline([(735.0, ytop(735) - 4), (728.5, 184.0), (722.0, ybot(722) + 4)]),
                         [(AX - BOT_HW - 4, ybot(AX - BOT_HW) + 4)]])
    out = comp(out, fill((H, W), zl_poly) * body, MAROON)
    # pink edge light along the image-left end (lower two thirds, tapering upward)
    pk = np.vstack([spline([(AX - BOT_HW + 1.0, ybot(AX - BOT_HW) - 1), (AX - TOP_HW - 3.2, 192.0),
                            (AX - TOP_HW + 1.0, 176.0)]),
                    spline([(AX - TOP_HW + 3.5, 178.0), (AX - TOP_HW + 1.5, 195.0),
                            (AX - BOT_HW + 9.0, ybot(AX - BOT_HW + 9) - 1.5)])])
    out = comp(out, fill((H, W), pk) * body, PINK)
    # darker crimson end on the image right
    zr_poly = np.vstack([[(AX + TOP_HW + 3, ytop(AX + TOP_HW) - 3)], [(889.0, ytop(889) - 4)],
                         spline([(889.0, ytop(889) - 4), (893.0, 188.0), (899.0, ybot(899) + 4)]),
                         [(AX + BOT_HW + 4, ybot(AX + BOT_HW) + 4)]])
    out = comp(out, fill((H, W), zr_poly) * body, CRIMSON)
    # thin pinkish rim light just inside the brim edge on the bill (as 682ff3a1's lower edge)
    # --- ink
    ink = np.zeros((H, W), np.float32)
    C = np.vstack([top, re[1:], bot[1:], le[1:], top[:1]])
    # outline width: 2.3 px on the top, 2.8 px on the brim edge (heavier under the form), 2.4 px on the ends
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])
    nT, nR, nB = len(top), len(re) - 1, len(bot) - 1
    w = np.concatenate([np.full(nT, 2.3), np.linspace(2.3, 2.7, nR), np.full(nB, 2.8), np.linspace(2.7, 2.3, len(le) - 1),
                        [2.3]])
    ink = np.maximum(ink, stroke((H, W), C, w))
    # crease (band / bill), tapered ends, inside the body
    xc = np.linspace(AX - BOT_HW + 9, AX + BOT_HW - 9, 160)
    Cc = np.stack([xc, ycr(xc)], 1)
    ink = np.maximum(ink, stroke((H, W), Cc, taper_w(Cc, 1.9, 22, 18, 0.4)))
    # end seams: short lines where the band turns (from the crease down to the brim at each end)
    for sgn in (-1, 1):
        x0 = AX + sgn * (BOT_HW - 15)
        Cs = spline([(AX + sgn * (TOP_HW - 6), ycr(AX + sgn * (TOP_HW - 6)) - 2), (x0 + sgn * 2, 214.0), (x0 + sgn * 4, ybot(x0 + sgn * 4))])
        ink = np.maximum(ink, stroke((H, W), Cs, taper_w(Cs, 1.6, 8, 0, 0.4)))
    out = comp(out, ink, INK)
    vm = np.maximum(body, ink)
    return out, vm, shc * ok


if __name__ == '__main__':
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools'))
    from f17lib import load_rgb, save_rgb
    from PIL import Image
    src, labp, dst = sys.argv[1:4]
    img = load_rgb(src)
    lab = np.asarray(Image.open(labp))
    out, vm, sh = add_visor(img, lab)
    save_rgb(dst, out)
