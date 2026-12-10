"""stage1.py - candidate A base: v15face r1 (palette-transferred to v14's colours) with the parts that get redrawn
erased, the neck slimmed, and r1's kept ink lines (side hair strands, jaw, face outline, neck) re-inked crisp.

Outputs (A/work/s1/): base_bare.png, base_clothed.png (the common head on the per-kind neck/collar),
bg.png (v14 background texture for the whole head region), masks.npz.
"""
import os
import sys

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
F17 = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(F17, 'tools'))
from f17lib import V14, V15, V14_INK, load_rgb, save_rgb, luma, ink_coverage, save_mask  # noqa: E402

OUT = os.path.join(F17, 'A', 'work', 's1')
os.makedirs(OUT, exist_ok=True)
ALLOWED = os.path.join(F17, 'prep', 'allowed_mask_v16.png')
H, W = 2528, 1696
YY, XX = np.mgrid[0:H, 0:W]


def lab(name):
    return np.asarray(Image.open(os.path.join(F17, 'maps', name)))


def norm_conv_fill(img, known, unknown, sigmas=(3, 6, 12, 24)):
    """Fill `unknown` pixels from `known` ones by normalised Gaussian convolution, fine to coarse (smooth skin)."""
    out = img.copy()
    todo = unknown.copy()
    acc = np.zeros(img.shape, float)
    wacc = np.zeros(img.shape[:2], float)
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


def neck_warp(img, top=392, full0=402, full1=432, bot=447, edge_src=(755.0, 843.0), edge_dst=(762.0, 836.0)):
    """Slim the neck: horizontal piecewise-linear warp (src x = f(dst x)) that moves the neck sides inward,
    stretching the back hair strip beside the neck; full strength for y in [full0, full1], fading to 0 at top / bot
    (the base flares back into the fixed shoulder junction). Supersampled 4x cubic remap."""
    s = 4
    y0, y1, x0, x1 = top - 4, bot + 4, 700, 900
    sub = img[y0:y1, x0:x1].astype(np.float32)
    big = cv2.resize(sub, ((x1 - x0) * s, (y1 - y0) * s), interpolation=cv2.INTER_CUBIC)
    gy, gx = np.mgrid[0:big.shape[0], 0:big.shape[1]].astype(np.float32)
    X = x0 - 0.5 + (gx + 0.5) / s
    Y = y0 - 0.5 + (gy + 0.5) / s
    # strength per row
    st = np.clip((Y - top) / (full0 - top), 0, 1) * np.clip((bot - Y) / (bot - full1), 0, 1)
    st = st * st * (3 - 2 * st)
    lo_d, hi_d = edge_dst
    lo_s, hi_s = edge_src
    xs = X.copy()
    # left: [722, 800] dst -> src, knots (722 -> 722), (lo_d -> lo_s), (800 -> 800)
    for (a_d, a_s), (b_d, b_s) in [((722.0, 722.0), (lo_d, lo_s)), ((lo_d, lo_s), (800.0, 800.0)),
                                   ((800.0, 800.0), (hi_d, hi_s)), ((hi_d, hi_s), (878.0, 878.0))]:
        m = (X >= a_d) & (X < b_d)
        xs[m] = a_s + (X[m] - a_d) * (b_s - a_s) / (b_d - a_d)
    xs = X + (xs - X) * st
    mapx = (xs - (x0 - 0.5)) * s - 0.5
    mapy = gy
    warped = cv2.remap(big, mapx.astype(np.float32), mapy.astype(np.float32), cv2.INTER_CUBIC,
                       borderMode=cv2.BORDER_REPLICATE)
    small = cv2.resize(warped, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
    out = img.copy()
    small = np.clip(small, 0, 255)
    rows = np.nonzero((np.arange(y0, y1) > top) & (np.arange(y0, y1) < bot))[0]
    out[y0 + rows, x0:x1] = small[rows]
    return out


def remap_ink(img, zone, r=4, lo=0.22, hi=0.78, core_luma=78.0):
    """Re-ink r1's soft grey lines crisp and black: ink coverage c against the local fill (grey closing), steepened
    (c - lo) / (hi - lo) and recomposited with v14's ink over the fill. Only near real ink cores (luma < core_luma)
    inside `zone`, so soft shading bands are not touched."""
    c, Y, F = ink_coverage(img, r=r, ink_level=12.0)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    fill = np.stack([cv2.morphologyEx(img[..., i].astype(np.float32), cv2.MORPH_CLOSE, k) for i in range(3)], -1).astype(float)
    core = (Y < core_luma) & zone
    near = ndi.binary_dilation(core, iterations=3) & zone
    c2 = np.clip((c - lo) / (hi - lo), 0, 1)
    c2 = c2 * c2 * (3 - 2 * c2) * 0.35 + c2 * 0.65
    out = fill * (1 - c2[..., None]) + np.asarray(V14_INK) * c2[..., None]
    sel = near & (c > 0.05)
    res = img.copy()
    res[sel] = out[sel]
    return res, sel


def main():
    allowed = np.asarray(Image.open(ALLOWED).convert('L')) > 127
    v14 = {k: load_rgb(V14[k]) for k in ('clothed', 'bare')}
    pal = {'bare': load_rgb(os.path.join(F17, 'A/work/pal/r1b_result.png')),
           'clothed': load_rgb(os.path.join(F17, 'A/work/pal/r1c_result.png'))}
    Lb = lab('r1_bare_labels.png')
    # common head: r1 bare above y 300 (r1 clothed differs there only by its visor and visor shadow)
    top = YY < 300
    base = {'bare': pal['bare'].copy(), 'clothed': np.where(top[..., None], pal['bare'], pal['clothed'])}

    # ---- background texture: v14 where v14 is background, else v14 background 480 px to the left (pure bg)
    Lv = lab('v14_clothed_labels.png')
    bg = v14['clothed'].copy()
    src = np.roll(v14['clothed'], 480, axis=1)
    # the whole head region from the clean copy (v14 itself carries a faint ghost arc above the crown)
    bg[allowed] = src[allowed]
    save_rgb(os.path.join(OUT, 'bg.png'), bg)

    # ---- erase: r1 eyes, brows, mouth, freckles; forehead zone (redrawn: bangs, brows, lock, skin)
    eyes = np.isin(Lb, [5, 6, 7])
    eyes_d = ndi.binary_dilation(eyes, iterations=3) & (YY > 240) & (YY < 300)
    brows = ndi.binary_dilation(Lb == 8, iterations=2)
    mouth = ndi.binary_dilation(Lb == 9, iterations=2)
    freck = ndi.binary_dilation(Lb == 14, iterations=1)
    # forehead zone: between the temples, from above the new visor line down to the eyes
    fz = np.zeros((H, W), np.uint8)
    # (its sides follow r1's face edge at the temples: x 899 -> 884 on the right, mirrored on the left, so no skin is
    # painted over r1's temple hair)
    poly = np.array([[700, 196], [899, 196], [884, 262], [870, 252], [830, 252], [818, 262],
                     [782, 262], [770, 252], [730, 252], [715, 262]], np.float64)
    cv2.fillPoly(fz, [np.rint(poly * 4).astype(np.int32)], 1, lineType=cv2.LINE_8, shift=2)
    # between the eyes: r1's broad lock top and the strand beside it (redrawn as the vector lock B1 and strand B2)
    poly2 = np.array([[780, 258], [824, 258], [826, 276], [801, 296], [798, 309], [786, 309], [781, 290]], np.int32)
    cv2.fillPoly(fz, [poly2], 1)
    fz = fz > 0
    skin = (Lb == 3)
    unknown = (eyes_d | brows | mouth | fz)
    # r1's liner wings reach over the hair beside the eyes: those erased pixels are refilled from the hair, not the
    # skin (split by the class of the nearest kept pixel)
    # (r1's face edge beside the eyes runs from x 880 at y 252 to 886 at y 282 on the right, mirrored on the left)
    edge_r = 881.0 + (YY - 252) * 0.17
    eyes_hair = eyes_d & ((XX > edge_r) | (XX < 1599 - edge_r)) & ~fz & ~brows
    hair_known = (Lb == 2) & ~ndi.binary_dilation(unknown, iterations=1) & (YY > 225) & (YY < 315)
    for kind in ('bare', 'clothed'):
        img = base[kind]
        # freckles: local skin median refill (dots are re-placed from v14 later)
        known = skin & ~ndi.binary_dilation(Lb == 14, iterations=2) & ~unknown
        img = norm_conv_fill(img, known, freck & ~unknown, sigmas=(2, 4, 8))
        known2 = skin & ~ndi.binary_dilation(np.isin(Lb, [5, 6, 7, 8, 9, 11, 14]), iterations=2) & ~unknown
        known2 &= (YY > 200) & (YY < 330) & (XX > 690) & (XX < 910)
        img = norm_conv_fill(img, known2, unknown & ~eyes_hair, sigmas=(4, 8, 16, 32, 64, 128))
        img = norm_conv_fill(img, hair_known, eyes_hair, sigmas=(2, 4, 8, 16))
        # mouth: refill from the surrounding skin only
        base[kind] = img

    # ---- neck slimming (both kinds share the same neck geometry)
    for kind in ('bare', 'clothed'):
        base[kind] = neck_warp(base[kind])

    # ---- re-ink r1's kept lines crisp: everything in the allowed mask below the new visor line that is not
    # redrawn (side hair strands, face and jaw outline, neck lines, ear lines)
    zone = allowed & ~unknown & (YY > 150)
    for kind in ('bare', 'clothed'):
        base[kind], sel = remap_ink(base[kind], zone)
        save_rgb(os.path.join(OUT, 'base_%s.png' % kind), base[kind])
    np.savez_compressed(os.path.join(OUT, 'masks.npz'), unknown=unknown, fz=fz, eyes_d=eyes_d, zone=zone)
    print('stage1 done')


if __name__ == '__main__':
    main()
