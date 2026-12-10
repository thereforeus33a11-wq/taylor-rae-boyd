"""s7_chin_neck.py KIND SRC OUT - candidate C: thinner chin shadow (r2's weight, the originals' thin under-jaw
shadow) and a slimmer neck (DECISIONS V-5): the hair edges beside the neck move in by NECK_IN px (a local
horizontal warp, Lanczos clamped to the 3x3 range, no ringing)."""
import os, sys
import cv2
import numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cl, geom_c as g

INK = np.array([6.0, 4.0, 4.0])
NECK_IN = 7.0


def chin(img):
    Y = cl.luma(img)
    xs = np.arange(752, 849)
    top = np.full(len(xs), np.nan)
    bot = np.full(len(xs), np.nan)
    for i, x in enumerate(xs):
        col = Y[370:440, x]
        d = np.nonzero(col < 70)[0]
        if len(d):
            # the black band: the longest run of dark rows
            runs = np.split(d, np.nonzero(np.diff(d) > 1)[0] + 1)
            r = max(runs, key=len)
            top[i], bot[i] = 370 + r[0], 370 + r[-1]
    ok = np.isfinite(top)
    xs, top, bot = xs[ok], top[ok], bot[ok]
    tops = ndi.gaussian_filter1d(top, 1.5)
    u = np.abs(xs - g.AX) / 48.0
    t = 10.0 - 5.0 * np.clip(u, 0, 1) ** 1.6                    # band thickness: 10 at the chin, 5 at the corners
    newbot = tops + t
    newbot = np.minimum(newbot, bot + 0.5)
    # remove the old band below the new bottom: neck skin from below
    hole = np.zeros(img.shape[:2], bool)
    for x, nb, ob in zip(xs, newbot, bot):
        y0 = int(np.floor(nb)) + 1
        hole[y0:int(ob) + 3, x] = True
    hole = ndi.binary_dilation(hole, structure=np.array([[0, 0, 0], [1, 1, 1], [0, 0, 0]]))
    R, G, B = img[..., 0], img[..., 1], img[..., 2]
    skin = (R - B > 40) & (Y > 100) & ~hole
    out = cl.fill_from(img, hole, skin, iters=600, pad=8)
    # new band: polygon between the jaw line (top, already inked) and the new bottom, AA
    poly = np.vstack([np.stack([xs, tops - 1.0], 1), np.stack([xs[::-1], newbot[::-1]], 1)])
    a = cl.poly_alpha(poly)
    out = cl.over(out, a, INK)
    return out, hole


def neck(img):
    """move the hair edges beside the neck inward (left side to the right, right side to the left)."""
    H, W = img.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float64)
    sy = np.clip((yy - 398.0) / 12.0, 0, 1) * np.clip((452.0 - yy) / 10.0, 0, 1)
    sy = 0.5 - 0.5 * np.cos(np.pi * sy)
    dl = 755.0 - xx                       # left edge at ~753
    wl = np.where(xx <= 757, np.clip((xx - 715.0) / 40.0, 0, 1), np.clip((780.0 - xx) / 23.0, 0, 1))
    dr_ = xx - 845.0
    wr = np.where(xx >= 843, np.clip((885.0 - xx) / 40.0, 0, 1), np.clip((xx - 820.0) / 23.0, 0, 1))
    shift = NECK_IN * sy * (wl * (xx < 800) - wr * (xx >= 800))
    mapx = (xx - shift).astype(np.float32)
    mapy = yy.astype(np.float32)
    out = img.copy()
    box = (slice(380, 460), slice(700, 900))
    for c in range(3):
        ch = img[..., c].astype(np.float32)
        w = cv2.remap(ch, mapx, mapy, cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
        lo = cv2.remap(cv2.erode(ch, np.ones((3, 3))), mapx, mapy, cv2.INTER_NEAREST)
        hi = cv2.remap(cv2.dilate(ch, np.ones((3, 3))), mapx, mapy, cv2.INTER_NEAREST)
        out[box + (c,)] = np.clip(w, lo, hi)[box]
    return out


if __name__ == '__main__':
    kind, src, dst = sys.argv[1:4]
    img = cl.load_rgb(src)
    img, hole = chin(img)
    # neck(): tried, left kinks in the hair edges beside the neck; not used (see notes)
    cl.save_rgb(dst, img)
