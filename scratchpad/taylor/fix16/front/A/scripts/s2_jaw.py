"""Step 2: symmetric jaw. The image-left (L) outline is the clean thin stroke.
The image-right (R) side is rebuilt as the exact pixel mirror (x -> 1599 - x)
of the L side for everything OUTSIDE the face (outline stroke, rim light,
neck shadow, neck line, hair behind the neck). Inside the face, R keeps its
own original skin and freckles. The black wedge is gone.

The L outline is hidden under the hair lock from y 336 to 360. That piece is
redrawn as a fitted stroke (profile measured from the visible L outline) on an
auxiliary copy of L, so its mirror on R is complete. L itself keeps the lock.
The chin bottom gets a short fitted flat (blunt chin, as in v14) on both sides.

Output: work/jaw_<v>.png, work/jaw_facemask.png (new face region, 1 = face).
"""
import sys
import json
import numpy as np
from common import *
from stroke import hermite, densify, field, measure_profile, render

LM = json.load(open(os.path.join(FRONT, 'measure', 'v14_landmarks.json')))
FL = [p for p in LM['face_L']]


def outline_L():
    """Skin-side edge of the L face outline, top (y 282) to the chin (x 800)."""
    top = [[712.2, 282.0], [712.8, 287.0]] + [p for p in FL if p[1] <= 336]
    hid = hermite([723.8, 336.0], [742.3, 360.0], 0.30, 1.0, n=60).tolist()[1:-1]
    jaw = [p for p in FL if 360 <= p[1] <= 399.5]
    # blunt chin: round into a short flat bottom at y 405.4 (v14 chin level)
    chin = [[792.0, 401.0], [794.4, 402.9], [796.6, 404.4], [798.4, 405.2], [800.0, 405.4]]
    return top + hid + jaw + chin


def main(v):
    a = load(V14[v])
    H, W = a.shape[:2]
    cL = np.array(outline_L())
    cR = cL.copy()
    cR[:, 0] = 1600.0 - cL[:, 0]          # mirror of a continuous x about 800
    # ---- 1. auxiliary L with the hidden outline segment and the chin redrawn
    aux = a.copy()
    # profile of the L cheek outline (visible, y 300-334) and of the jaw (365-398)
    pc_cen, pc = measure_profile(a, np.array([p for p in FL if 296 <= p[1] <= 336]),
                                 (700, 290, 740, 340), face_sign=+1, dmin=-6, dmax=6)
    pj_cen, pj = measure_profile(a, np.array([p for p in FL if 375 <= p[1] <= 396]),
                                 (755, 370, 800, 400), face_sign=+1, dmin=-6, dmax=6)
    # profile of the jaw where the hair (not the neck) is outside: y 362-372
    ph_cen, ph = measure_profile(a, np.array([p for p in FL if 360 <= p[1] <= 375]),
                                 (738, 356, 762, 378), face_sign=+1, dmin=-6, dmax=6)
    # the hidden piece: blend the two profiles along it (cheek -> jaw)
    hid = hermite([723.8, 336.0], [742.3, 360.0], 0.30, 1.0, n=60)
    seg = np.vstack([[[722.5, 332.0]], hid, [[745.3, 363.0]]])
    box = (700, 326, 760, 372)
    d, s, end, Ls = field(seg, box, +1)
    w = np.clip(s / Ls, 0, 1)[..., None]
    colc = np.stack([np.interp(d, pc_cen, pc[:, c]) for c in range(3)], -1)
    colj = np.stack([np.interp(d, ph_cen, ph[:, c]) for c in range(3)], -1)
    col = colc * (1 - w) + colj * w
    al = np.clip(np.minimum((d + 5.0) / 1.5 + 1, (5.0 - d) / 1.5 + 1), 0, 1)
    al[end] = 0
    x0, y0, x1, y1 = box
    aux[y0:y1, x0:x1] = aux[y0:y1, x0:x1] * (1 - al[..., None]) + col * al[..., None]
    # chin: sweep the jaw profile along the rounded chin (L half only)
    chin = np.array([[783.0, 394.2], [785.4, 396.0], [789.5, 399.0]] + outline_L()[-5:]
                    + [[801.6, 405.2], [803.4, 404.4], [805.6, 402.9]])
    aux, _ = render(aux, chin, (778, 390, 800, 416), pj_cen, pj, +1, dlo=-6.0, dhi=4.5, soft=1.2)
    # ---- 2. face masks (continuous outline, 4x supersampled polygon)
    poly_face = [[800.0, 250.0]] + cL.tolist() + [[800.0, 405.4]]
    faceL = supersample_poly((H, W), poly_face)
    faceR = supersample_poly((H, W), [[1600 - x, y] for x, y in poly_face])
    face = np.maximum(faceL, faceR)
    # ---- 3. the R side
    m = mirror_x(aux)
    out = a.copy()
    # distance from the new R outline (positive inside the face)
    box = (790, 276, 905, 450)
    dR, sR, endR, _ = field(cR, box, face_sign=-1)
    D = np.full((H, W), 99.0, np.float32)
    D[box[1]:box[3], box[0]:box[2]] = dR
    # inside the face beyond 5 px: R original. Outline band (d < 5): mirror.
    # Blend 3.5 -> 6 px.
    w_in = np.clip((D - 3.5) / 2.5, 0, 1)
    # seam with R's original hair: just left of line A / the old outline ink
    seam = np.zeros((H, W), np.float32)
    yy, xx = np.mgrid[0:H, 0:W]
    sx = seam_x(yy[:, 0].astype(float))
    seam_w = np.clip((sx[:, None] - xx) / 2.0 + 0.5, 0, 1)   # 1 = left of seam
    # bottom: stay above R's own hair-bottom line and above y 440 on the neck
    bot = bottom_y(xx[0].astype(float))
    bot_w = np.clip((bot[None, :] - yy) / 1.5 + 0.5, 0, 1)
    region = (xx >= 800) & (yy >= 276) & (yy < 450)
    w_m = region * seam_w * bot_w * (1 - w_in)
    # keep the old R outline ink above y 330 (it becomes a hair strand line):
    out = out * (1 - w_m[..., None]) + m * w_m[..., None]
    # L chin from the auxiliary (the fitted blunt chin)
    out[390:416, 778:800] = aux[390:416, 778:800]
    save(out, f'{WORK}/jaw_{v}.png')
    save(np.stack([face * 255] * 3, -1), f'{WORK}/jaw_facemask.png')
    np.save(f'{WORK}/jaw_wm.npy', w_m.astype(np.float32))
    zoom(out, (700, 270, 920, 455), 3, f'{WORK}/jaw_{v}_zoom.png')
    zoom(out, (830, 300, 910, 450), 6, f'{WORK}/jaw_{v}_zoomR.png', step=5)
    print('jaw', v, 'done')


def seam_x(y):
    """x of the seam between mirrored-L content (left) and R's own hair (right):
    above y 330 the inner edge of the old R outline ink; below, the inner edge
    of the strand line A from (893, 330) to (898, 420)."""
    oldR = np.array(LM['face_R'])
    top_y = oldR[oldR[:, 1] <= 330][:, 1]
    top_x = oldR[oldR[:, 1] <= 330][:, 0]
    sx = np.interp(y, top_y, top_x + 1.0)
    low = 892.0 + (y - 330.0) * 5.0 / 90.0
    return np.where(y <= 330, sx, low)


def bottom_y(x):
    """Lower limit of the mirrored region: the neck down to y 438, and just
    above R's own hair-bottom line (846, 434) -> (882, 444) beside it."""
    return np.where(x < 845, 438.0, np.interp(x, [845, 882, 900], [433.0, 442.5, 445.0]))


def supersample_poly(shape, pts, ss=4):
    H, W = shape
    from PIL import Image, ImageDraw
    im = Image.new('L', (W * ss, H * ss), 0)
    ImageDraw.Draw(im).polygon([((x + 0.5) * ss - 0.5, (y + 0.5) * ss - 0.5) for x, y in pts], fill=255)
    return np.asarray(im.resize((W, H), Image.BOX)).astype(np.float32) / 255.0


if __name__ == '__main__':
    for v in (sys.argv[1:] or ['clothed', 'bare']):
        main(v)
