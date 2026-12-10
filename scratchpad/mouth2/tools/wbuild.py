"""Build W1-W4 (mouth2/PLAN.md) by warping his own lips onto the planned curves, then repainting the line,
highlight, teeth, creases and moving the bites by whole pixels. Pixel / vector work only ($0).
usage: python3 wbuild.py [preview]   (preview writes 8x crops to /dev/shm/mouth2_w only)"""
import sys, os, json
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
import mouthlib as M, wlib as W
import wpost as P

OUT = M.MOUTH + '/options'
SHM = '/dev/shm/mouth2_w'
KEYS = ['W1', 'W2', 'W3', 'W4']


def build(base, clean, m, k, allowed):
    g = W.PLAN[k]
    C = W.Curves(g)
    mx, my, info = W.build_map(m, C)
    # keep the warp off the clamps: blend displacement to zero where not allowed (smoothly)
    x0, y0, x1, y1 = W.ROI
    al = cv2.GaussianBlur(cv2.erode(allowed[y0:y1, x0:x1].astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 1.0)
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    mx = xx + (mx - xx) * al; my = yy + (my - yy) * al
    w = M.remap(clean, mx, my)
    f = base.astype(np.float32).copy()
    f[y0:y1, x0:x1] = w
    P.POST[k](f, C, info, g)
    bites = {}
    for s in 'RL':
        patch, a_, xy = M.cut_bite(base, M.BITES0[s])
        nb = g['bites'][s]
        d = (int(round(nb[0] - M.BITES0[s][0])), int(round(nb[1] - M.BITES0[s][1])))
        M.paste_bite(f, patch, a_, xy, d)
        bites[s] = dict(to=[M.BITES0[s][0] + d[0], M.BITES0[s][1] + d[1]], move=d)
    edited = np.clip(np.rint(f), 0, 255).astype(np.uint8)
    # mask: lip polygon grown 6 px, creases, old and new bite discs (r 7); clamped; feathered 2 px inside
    hard = W.poly_mask(C, base.shape[:2], grow=6)
    for s in 'RL':
        hard |= W.disc(base.shape[:2], M.BITES0[s], 7) | W.disc(base.shape[:2], bites[s]['to'], 7)
    for ck in ('crease', 'crease_R', 'sneer_mark'):
        if ck in g and P.USES.get(k, {}).get(ck, True):
            for (cx, cy) in g[ck]:
                hard |= W.disc(base.shape[:2], (cx, cy), 4)
    hard &= allowed
    soft = cv2.GaussianBlur(cv2.erode(hard.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 1.0)
    soft = np.maximum(soft, cv2.erode(hard.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32)) * hard
    out = base.astype(np.float32) * (1 - soft[..., None]) + edited.astype(np.float32) * soft[..., None]
    out = np.clip(np.rint(out), 0, 255).astype(np.uint8)
    out[~hard] = base[~hard]
    # how much of the edit fell outside the mask (should be ~0 / tiny skin resample)
    dd = np.abs(edited.astype(int) - base.astype(int)).max(-1)
    lost = dict(px=int(((dd > 0) & ~hard).sum()), px_over3=int(((dd > 3) & ~hard).sum()), max=int(dd[~hard].max()))
    return out, C, info, dict(bites=bites, lost_outside_mask=lost), hard


def zoom(a, box, s):
    return Image.fromarray(a).crop(box).resize(((box[2] - box[0]) * s, (box[3] - box[1]) * s), Image.NEAREST)


def main(preview):
    base = M.load_base()
    W.jaw_pixels(base)
    allowed = W.allowed_weight(base.shape[:2])
    m = M.measure(base)
    clean, _ = M.remove_bites(base)
    clean = W.remove_line(clean, m)
    res = {}
    for k in KEYS:
        out, C, info, log, hard = build(base, clean, m, k, allowed)
        res[k] = (out, C, info, log, hard)
        if preview:
            box = (796, 436, 892, 484)
            A = zoom(base, box, 8); B = zoom(out, box, 8)
            c = Image.new('RGB', (A.width, A.height * 2 + 6), (40, 40, 40)); c.paste(A, (0, 0)); c.paste(B, (0, A.height + 6))
            os.makedirs(SHM, exist_ok=True)
            c.save(SHM + '/prev_%s.png' % k)
            print(k, json.dumps(log))
    return base, res


if __name__ == '__main__':
    main('preview' in sys.argv)
