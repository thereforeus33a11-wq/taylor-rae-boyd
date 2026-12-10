"""Vampire-bite fix for the two profile views (PIL/numpy/cv2 only, no generation).

For each side view:
  1. remove the black ball that sits ON the profile outline under the lower lip
     (it reads as a centre labret / chin stud, which he does not have), by rebuilding
     the outline from its own pixels a few rows below (perpendicular-distance template);
  2. (his-left only) inpaint the old near-side stud (6 px, no glint, weak halo);
  3. paste the canon's own stud pixels (delta over skin) as the near-side stud just under
     the lower lip near the mouth corner: his LEFT stud (grey-white glint upper right)
     in the his-left view, his RIGHT stud (dim grey sheen only) in the his-right view.

usage: fix_studs.py SRC_HISLEFT SRC_HISRIGHT OUT_HISLEFT OUT_HISRIGHT [dx dy]
  dx dy: optional offset applied to every coordinate (for the un-aligned FINAL.png sources).
"""
import sys
import numpy as np
import cv2
from PIL import Image

VH = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help'
CANON = VH + '/him/him_front_Apose.png'

# canon studs: integer window centre, measured darkness centroid (823.2,471.7) and (856.6,468.7)
CANON_STUD = {'right': (823, 472), 'left': (857, 469)}


def canon_delta(which):
    a = np.asarray(Image.open(CANON).convert('RGB')).astype(np.float32)
    cx, cy = CANON_STUD[which]
    R = 7
    win = a[cy - R:cy + R + 1, cx - R:cx + R + 1]
    ys, xs = np.mgrid[-R:R + 1, -R:R + 1]
    r = np.hypot(xs, ys)
    L = win.mean(2)
    ring = (r >= 6) & (L > 190)
    bg = np.median(win[ring], axis=0)
    delta = win - bg
    # keep stud + its pale halo (r <= 5), feather to 0 by r = 6
    w = np.clip((6.0 - r) / 1.0, 0, 1)[..., None]
    return delta * w, R


def paste_stud(img, which, cx, cy):
    d, R = canon_delta(which)
    reg = img[cy - R:cy + R + 1, cx - R:cx + R + 1]
    img[cy - R:cy + R + 1, cx - R:cx + R + 1] = np.clip(reg + d, 0, 255)


def outline_center(L, y, xa, xb):
    """darkness-weighted x of the outline in row y between xa and xb"""
    row = L[y, xa:xb]
    w = np.clip(110 - row, 0, None) ** 2
    return (w * np.arange(xa, xb)).sum() / w.sum()


def rebuild_outline(img, rows_fit, window, box, face_sign, tmpl_rows, blob_thr=135, grow=2, rim_taper=None):
    """rows_fit: rows (outside the blob) whose outline centre defines the curve.
    window: (xa, xb) search range per row as a function of y -> callable.
    box: (x0, y0, x1, y1) area holding the blob.  face_sign: +1 if the face is on the +x side.
    tmpl_rows: rows used to learn the outline's colour profile across it.
    rim_taper: (ya, yb) fade the face-side rim light in from row ya (none) to yb (full), so it
    does not start as a bright dot where the original rim was hidden behind the ball."""
    L = img.mean(2)
    pts = [(y, outline_center(L, y, *window(y))) for y in rows_fit]
    yy = np.array([p[0] for p in pts], float); xx = np.array([p[1] for p in pts], float)
    from scipy.interpolate import PchipInterpolator
    # monotone cubic through the measured centres (no smoothing across the gap)
    xs_s = xx
    f = PchipInterpolator(yy, xs_s); fp = f.derivative()
    coef = [(int(y), round(float(x), 2)) for y, x in zip(yy, xs_s)]

    def sdist(x, y):
        return face_sign * (x - f(y)) / np.sqrt(1 + fp(y) ** 2)

    # colour template T(s) from tmpl_rows, 0.25 px bins over s in [-10, 10]
    bins = np.arange(-10, 10.01, 0.25)
    acc = np.zeros((len(bins), 3)); cnt = np.zeros(len(bins))
    for y in tmpl_rows:
        for x in range(int(f(y)) - 12, int(f(y)) + 13):
            s = sdist(x, y)
            k = int(round((s + 10) / 0.25))
            if 0 <= k < len(bins):
                acc[k] += img[y, x]; cnt[k] += 1
    good = cnt > 0
    T = np.zeros_like(acc)
    for c in range(3):
        T[:, c] = np.interp(bins, bins[good], acc[good, c] / cnt[good])

    x0, y0, x1, y1 = box
    sub = L[y0:y1, x0:x1]
    blob = (sub < blob_thr).astype(np.uint8)
    blob = cv2.dilate(blob, np.ones((2 * grow + 1, 2 * grow + 1), np.uint8))
    out = img.copy()
    for j in range(y1 - y0):
        for i in range(x1 - x0):
            if blob[j, i]:
                s = sdist(x0 + i, y0 + j)
                v = np.array([np.interp(s, bins, T[:, c]) for c in range(3)])
                if rim_taper and s > 1.5:
                    ya, yb = rim_taper
                    w = float(np.clip((y0 + j - ya) / (yb - ya), 0, 1))
                    skin = T[-1]  # far face-side skin, no rim
                    v = (1 - w) * skin + w * v
                out[y0 + j, x0 + i] = v
    return out, coef


def inpaint(img, box, thr=140, grow=2):
    x0, y0, x1, y1 = box
    L = img.mean(2)
    m = np.zeros(L.shape, np.uint8)
    m[y0:y1, x0:x1] = (L[y0:y1, x0:x1] < thr)
    m = cv2.dilate(m, np.ones((2 * grow + 1, 2 * grow + 1), np.uint8))
    u8 = np.clip(img, 0, 255).astype(np.uint8)
    res = cv2.inpaint(u8, m, 4, cv2.INPAINT_TELEA)
    return res.astype(np.float32)


def fix_hisleft(img, dx=0, dy=0):
    # 1. far-side ball on the outline at about x 693-701, y 466-472 -> rebuild the outline
    rows_fit = [y + dy for y in (458, 459, 460, 461, 462, 463, 464, 465, 466, 473, 474, 475, 476, 477, 478, 479, 480)]
    g = lambda y: np.interp(y - dy, [452, 466, 473, 480], [690, 697.5, 702, 706.5]) + dx
    win = lambda y: (int(g(y)) - 5, int(g(y)) + 6)
    img, coef = rebuild_outline(img, rows_fit, win, (692 + dx, 465 + dy, 702 + dx, 474 + dy), +1,
                                [y + dy for y in range(474, 484)], rim_taper=(465 + dy, 472 + dy))
    # 2. old near stud (x 706-713, y 465-474) -> inpaint skin
    img = inpaint(img, (705 + dx, 464 + dy, 714 + dx, 475 + dy))
    # 3. canon his-LEFT stud just under the lower lip near the corner (corner about 708, 457)
    paste_stud(img, 'left', 707 + dx, 468 + dy)
    return img, coef


def fix_hisright(img, dx=0, dy=0):
    # 1. ball on the outline at about x 945-955, y 445-454 -> rebuild the outline
    rows_fit = [y + dy for y in (438, 439, 440, 441, 442, 443, 444, 445, 454, 455, 456, 457, 458, 459, 460, 461, 462)]
    g = lambda y: np.interp(y - dy, [438, 446, 454, 462], [960.5, 955.3, 946.3, 941.5]) + dx
    win = lambda y: (int(g(y)) - 5, int(g(y)) + 6)
    img, coef = rebuild_outline(img, rows_fit, win, (944 + dx, 444 + dy, 957 + dx, 455 + dy), -1,
                                [y + dy for y in range(455, 465)])
    # 2. canon his-RIGHT stud just under the lower lip near the corner (corner about 944, 435): centre (944, 446)
    paste_stud(img, 'right', 944 + dx, 446 + dy)
    return img, coef


if __name__ == '__main__':
    sl, sr, ol, orr = sys.argv[1:5]
    dx = int(sys.argv[5]) if len(sys.argv) > 5 else 0
    dy = int(sys.argv[6]) if len(sys.argv) > 6 else 0
    a = np.asarray(Image.open(sl).convert('RGB')).astype(np.float32)
    a, c1 = fix_hisleft(a, dx, dy)
    Image.fromarray(np.clip(a + 0.5, 0, 255).astype(np.uint8)).save(ol)
    b = np.asarray(Image.open(sr).convert('RGB')).astype(np.float32)
    b, c2 = fix_hisright(b, dx, dy)
    Image.fromarray(np.clip(b + 0.5, 0, 255).astype(np.uint8)).save(orr)
    print('outline fits', c1, c2)
