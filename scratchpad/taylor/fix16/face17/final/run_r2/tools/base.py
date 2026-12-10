"""base.py - the common lower-head base for candidate A run 2.

v15face r1 clothed, palette-transferred to v14's colours (A/work/pal/r1c_result.png, palette.py 'shift'), cropped to
the head box, then:
  * r1's eyes, brows, mouth and freckles erased (skin refilled from the surrounding skin by normalised convolution;
    eye-wing pixels over the hair refilled from the hair);
  * the forehead under the old visor (y 186-252 between the temple hair edges, except the signature lock) refilled as
    smooth lit skin, so no old visor shadow band survives;
  * the neck slimmed (horizontal supersampled warp, 88 -> 74 px under the jaw, back to v14's width at y 447);
  * r1's kept soft grey lines re-inked crisp and black (ink coverage steepened against the local fill and recomposited
    with v14's ink), only near real ink cores.
Writes work/base.npy (float crop) and look/base_*.png.
"""
import os
import sys

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from a2 import (F17, RUN, OX, OY, CW, CH, SH, AX, XX, YY, INK, crop, load_rgb, luma, ink_coverage, norm_fill,  # noqa
                save_crop_png, poly_mask)

WORK = os.path.join(RUN, 'work')
LOOK = os.path.join(RUN, 'look')
os.makedirs(WORK, exist_ok=True)


def labels(name):
    return crop(np.asarray(Image.open(os.path.join(F17, 'maps', name))))


def neck_warp(img, top=396, full0=404, full1=428, bot=447, src=(755.0, 844.5), dst=(763.0, 836.0)):
    """Slim the neck: horizontal piecewise-linear warp (dst x -> src x), full strength for y in [full0, full1], fading
    to 0 at `top` and `bot`. Supersampled 4x cubic."""
    s = 4
    x0, x1 = 700 - OX, 900 - OX
    y0, y1 = top - 4 - OY, bot + 4 - OY
    sub = img[y0:y1, x0:x1].astype(np.float32)
    big = cv2.resize(sub, ((x1 - x0) * s, (y1 - y0) * s), interpolation=cv2.INTER_CUBIC)
    gy, gx = np.mgrid[0:big.shape[0], 0:big.shape[1]].astype(np.float32)
    X = (x0 + OX) - 0.5 + (gx + 0.5) / s
    Y = (y0 + OY) - 0.5 + (gy + 0.5) / s
    st = np.clip((Y - top) / (full0 - top), 0, 1) * np.clip((bot - Y) / (bot - full1), 0, 1)
    st = st * st * (3 - 2 * st)
    xs = X.copy()
    knots = [(718.0, 718.0), (dst[0], src[0]), (AX, AX), (dst[1], src[1]), (881.0, 881.0)]
    for (a_d, a_s), (b_d, b_s) in zip(knots[:-1], knots[1:]):
        m = (X >= a_d) & (X < b_d)
        xs[m] = a_s + (X[m] - a_d) * (b_s - a_s) / (b_d - a_d)
    xs = X + (xs - X) * st
    mapx = (xs - ((x0 + OX) - 0.5)) * s - 0.5
    warped = cv2.remap(big, mapx.astype(np.float32), gy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    small = cv2.resize(warped, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
    out = img.copy()
    rows = np.nonzero((np.arange(y0, y1) + OY > top) & (np.arange(y0, y1) + OY < bot))[0]
    out[y0 + rows, x0:x1] = np.clip(small[rows], 0, 255)
    return out


def quad_patch(img, known, region, feather=1.2):
    """Fill region with a per-channel quadratic surface least-squares fitted to the known pixels (smooth, no
    blotches); the region edge is feathered by `feather` px."""
    ky, kx = np.nonzero(known)
    X = (kx - kx.mean()) / 50.0
    Yv = (ky - ky.mean()) / 50.0
    A = np.stack([np.ones_like(X), X, Yv, X * X, X * Yv, Yv * Yv], 1)
    ry, rx = np.mgrid[0:img.shape[0], 0:img.shape[1]]
    Xr = (rx - kx.mean()) / 50.0
    Yr = (ry - ky.mean()) / 50.0
    Ar = np.stack([np.ones_like(Xr), Xr, Yr, Xr * Xr, Xr * Yr, Yr * Yr], -1)
    out = img.copy()
    fit = np.zeros_like(img)
    for c in range(3):
        coef, *_ = np.linalg.lstsq(A, img[ky, kx, c], rcond=None)
        fit[..., c] = Ar @ coef
    a = cv2.GaussianBlur(region.astype(np.float32), (0, 0), feather)
    a = np.maximum(a, region.astype(np.float32) * 0.0)
    a = np.where(region, np.maximum(a, 0.5), a) if feather > 0 else region.astype(float)
    a = np.clip(a * 2.0, 0, 1)
    out = img * (1 - a[..., None]) + fit * a[..., None]
    return out


def remap_ink(img, zone, r=4, lo=0.30, hi=0.70, core_luma=80.0):
    """Re-ink soft grey lines crisp and black: coverage c against the local fill (grey closing), steepened and
    recomposited with v14's ink. Only near ink cores (luma < core_luma) inside zone."""
    c, Y, F = ink_coverage(img, r=r, ink_level=12.0)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    fill = np.stack([cv2.morphologyEx(img[..., i].astype(np.float32), cv2.MORPH_CLOSE, k) for i in range(3)],
                    -1).astype(float)
    # the fill under a line is the local average of the non-ink pixels on the pixel's own side (normalised
    # convolution, sigma 1.5): a grey closing alone takes the lighter tone across a line that borders a darker
    # shade band, which left light specks along such lines
    nonink = (c < 0.12).astype(np.float32)
    wgt = cv2.GaussianBlur(nonink, (0, 0), 1.5)
    num = np.stack([cv2.GaussianBlur((img[..., i] * nonink).astype(np.float32), (0, 0), 1.5) for i in range(3)], -1)
    fnc = num / np.maximum(wgt, 1e-3)[..., None]
    fill = np.where((wgt > 0.08)[..., None], np.minimum(fnc, fill), fill)
    core = (Y < core_luma) & zone
    near = ndi.binary_dilation(core, iterations=3) & zone
    # final: the steepening runs on the 4x cubic-upsampled coverage and is area-downsampled, so the crisp edge is
    # anti-aliased ALONG the line too (A's 1x steepening left stair-steps on diagonal strand lines, judges' defect)
    ss = 4
    Hh, Ww = c.shape
    cb = cv2.resize(c.astype(np.float32), (Ww * ss, Hh * ss), interpolation=cv2.INTER_CUBIC)
    c2b = np.clip((cb - lo) / (hi - lo), 0, 1)
    c2b = c2b * c2b * (3 - 2 * c2b)
    c2 = cv2.resize(c2b, (Ww, Hh), interpolation=cv2.INTER_AREA).astype(float)
    out = fill * (1 - c2[..., None]) + INK * c2[..., None]
    sel = near & (c > 0.05)
    res = img.copy()
    res[sel] = out[sel]
    return res, sel


def build():
    pal = crop(load_rgb(os.path.join(F17, 'A', 'work', 'pal', 'r1c_result.png')))
    L = labels('r1_clothed_labels.png')
    img = pal.copy()
    # ---- erase features
    eyes = np.isin(L, [5, 6, 7])
    eyes_d = ndi.binary_dilation(eyes, iterations=3) & (YY > 244) & (YY < 300)
    brows = ndi.binary_dilation(L == 8, iterations=2) & (YY < 252)
    mouth = ndi.binary_dilation(L == 9, iterations=2)
    freck = ndi.binary_dilation(L == 14, iterations=1)
    # forehead under the old visor: between the temple hair edges, y 186..252, minus the signature lock
    fz = poly_mask([[722, 186], [878, 186], [870, 206], [878, 236], [883, 254], [716, 254], [722, 236],
                    [726, 214]])
    lock = poly_mask([[800, 184], [846, 184], [841, 206], [832, 232], [826, 250], [818, 268], [782, 268],
                      [792, 240], [795, 232], [802, 210]])
    fz &= ~lock
    # r1's thin strand over the forehead (L016) and small hair ticks inside fz are erased too (redrawn)
    skin = (L == 3)
    unknown = eyes_d | brows | mouth | fz
    # wing pixels over hair beside the eyes: refill from the hair
    edge_r = 881.0 + (YY - 252) * 0.17
    eyes_hair = eyes_d & ((XX > edge_r) | (XX < 1599 - edge_r)) & ~fz & ~brows
    hair_known = (L == 2) & ~ndi.binary_dilation(unknown, iterations=1) & (YY > 225) & (YY < 315)
    known_fr = skin & ~ndi.binary_dilation(L == 14, iterations=2) & ~unknown
    img = norm_fill(img, known_fr, freck & ~unknown, sigmas=(2, 4, 8))
    # forehead refill: lit forehead skin sampled from the clean skin just above the brows and between the eyes
    known2 = skin & ~ndi.binary_dilation(np.isin(L, [5, 6, 7, 8, 9, 11, 14]), iterations=2) & ~unknown
    known2 &= (YY > 236) & (YY < 330) & (XX > 690) & (XX < 910)
    img = norm_fill(img, known2, unknown & ~eyes_hair, sigmas=(4, 8, 16, 32, 64, 128))
    img = norm_fill(img, hair_known, eyes_hair, sigmas=(2, 4, 8, 16))
    # ---- final: the mouth zone (r1's erased mouth refill left a flat darker block 785..817 x 360..366, and r1's pink
    # lower-lip highlight sat under it): one smooth quadratic skin patch fitted to the clean skin ring around it
    mz = poly_mask([[772, 353], [827, 353], [831, 364], [827, 376], [772, 376], [768, 364]])
    ring = ndi.binary_dilation(mz, iterations=9) & ~mz & (L == 3) & (luma(img) > 150)
    img = quad_patch(img, ring, mz)
    # ---- neck
    img = neck_warp(img)
    # ---- re-ink kept lines (everything below the redrawn top that is not a redrawn feature)
    allowed = crop(np.asarray(Image.open(os.path.join(F17, 'prep', 'allowed_mask_v16.png')).convert('L')) > 127)
    zone = ~ndi.binary_dilation(unknown, iterations=1) & (YY > 186)
    zone &= ~((YY > 398) & (YY < 452) & (np.abs(XX - AX) < 52))      # neck lines + chin shadow: redrawn
    img2, sel = remap_ink(img, zone)
    np.save(os.path.join(WORK, 'base.npy'), img2.astype(np.float32))
    np.savez_compressed(os.path.join(WORK, 'base_masks.npz'), unknown=unknown, fz=fz, eyes_d=eyes_d, sel=sel)
    save_crop_png(os.path.join(LOOK, 'base_1x.png'), img2)
    save_crop_png(os.path.join(LOOK, 'base_3x_mid.png'), img2, box=(680, 180, 920, 340), scale=3)
    print('base done')


if __name__ == '__main__':
    build()
