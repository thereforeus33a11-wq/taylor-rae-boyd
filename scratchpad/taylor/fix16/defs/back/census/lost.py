import sys, numpy as np, cv2
from PIL import Image
from skimage.morphology import skeletonize
from skimage.measure import label, regionprops
import cen

def linemask(rgb, thr=22):
    d = cen.darkness(rgb, 9)
    m = d > thr
    return m, d

def comps(m, minlen=10):
    sk = skeletonize(m)
    lab = label(sk, connectivity=2)
    keep = np.zeros_like(sk)
    for r in regionprops(lab):
        if r.area >= minlen:
            keep[lab == r.label] = True
    return keep

def lost(old, new, name, thr=22, near=4, y0=446):
    A = cen.load(old); B = cen.load(new)
    ma, da = linemask(A, thr); mb, db = linemask(B, thr)
    ska = comps(ma)
    # anything dark-ish in new nearby counts as present
    mb2 = cv2.dilate((db > thr * 0.6).astype(np.uint8), np.ones((2 * near + 1, 2 * near + 1), np.uint8)) > 0
    L = ska & ~mb2
    L[:y0] = False
    lab = label(L, connectivity=2)
    out = []
    for r in regionprops(lab):
        if r.area >= 12:
            y0_, x0_, y1_, x1_ = r.bbox
            out.append((r.area, x0_, y0_, x1_, y1_))
    out.sort(key=lambda t: (t[2], t[1]))
    vis = (B.astype(np.float32) * 0.55 + 255 * 0.45).astype(np.uint8)
    Ld = cv2.dilate(L.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
    keep = np.zeros_like(Ld)
    for a, x0_, y0_, x1_, y1_ in out:
        keep[y0_:y1_, x0_:x1_] |= Ld[y0_:y1_, x0_:x1_]
    vis[keep] = (255, 0, 200)
    Image.fromarray(vis).resize((B.shape[1] // 2, B.shape[0] // 2), Image.LANCZOS).save(cen.OUT + name)
    return out

if __name__ == '__main__':
    P = dict(cen.CLOTHED + cen.BARE)
    for o, n, nm in [('v12b', 'v14b', 'lost_v12b_v14b.png'), ('v13b', 'v14b', 'lost_v13b_v14b.png'),
                     ('v14ab', 'v14b', 'lost_v14ab_v14b.png'), ('v07', 'v14c', 'lost_v07_v14c.png'),
                     ('v12c', 'v14c', 'lost_v12c_v14c.png'), ('v14ac', 'v14c', 'lost_v14ac_v14c.png')]:
        out = lost(P[o], P[n], nm)
        print('==', o, '->', n, len(out), 'components')
        for t in out:
            print('   len %4d  bbox x %4d-%4d  y %4d-%4d' % (t[0], t[1], t[3], t[2], t[4]))
