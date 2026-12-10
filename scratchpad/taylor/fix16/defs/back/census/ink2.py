import numpy as np, cv2, sys
from PIL import Image
from skimage.morphology import skeletonize
from skimage.measure import label, regionprops
from scipy.ndimage import map_coordinates
import cen
M = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/defs/tools/masks/'
INK_L = 14.0

def run(path, maskname, tag):
    A8 = cen.load(path); A = A8.astype(np.float32)
    L = 0.299 * A[..., 0] + 0.587 * A[..., 1] + 0.114 * A[..., 2]
    skin = np.array(Image.open(M + maskname)) > 0
    skin = cv2.erode(skin.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    skin[:446] = False
    d = cen.darkness(A8, 9)
    m = (d > 25) & skin
    sk = skeletonize(m)
    lab = label(sk, connectivity=2)
    rows = []
    for r in regionprops(lab):
        if r.area < 12: continue
        pts = r.coords
        c = pts - pts.mean(0)
        u = np.linalg.svd(c, full_matrices=False)[2][0]
        pts = pts[np.argsort(c @ u)]
        n = len(pts)
        covs = []; cores = []; fw = []; skins = []
        for i in range(n):
            y, x = pts[i]
            a = pts[max(0, i - 3)]; b = pts[min(n - 1, i + 3)]
            t = (b - a).astype(float); t /= (np.linalg.norm(t) + 1e-6)
            nrm = np.array([-t[1], t[0]])
            s = np.arange(-6, 6.01, 0.1)
            yy = y + nrm[0] * s; xx = x + nrm[1] * s
            prof = map_coordinates(L, [yy, xx], order=1)
            k = np.argmin(prof[20:-20]) + 20
            sk_l = np.median(prof[max(0, k - 60):max(1, k - 35)]) if k > 40 else np.median(prof[:15])
            sk_r = np.median(prof[k + 35:k + 60]) if k < len(prof) - 40 else np.median(prof[-15:])
            sk_ = max(sk_l, sk_r)
            dep = sk_ - prof[k]
            w = slice(max(0, k - 35), k + 36)
            cov = np.clip(sk_ - prof[w], 0, None).sum() * 0.1 / max(sk_ - INK_L, 1)
            covs.append(cov); fw.append((prof < sk_ - dep / 2).sum() * 0.1)
            cores.append((prof[k], tuple(int(map_coordinates(A[..., q], [[yy[k]], [xx[k]]], order=1)[0]) for q in range(3))))
            skins.append(sk_)
        cs = np.convolve(covs, np.ones(5) / 5, mode='same')
        cd = sorted(cores, key=lambda q: q[0])[:max(1, n // 7)]
        rgb = tuple(int(np.median([q[1][j] for q in cd])) for j in range(3))
        fr = [0, .1, .25, .5, .75, .9, 1]
        tap = [cs[min(n - 1, int(f * (n - 1)))] / max(cs.max(), 1e-6) for f in fr]
        y0, x0, y1, x1 = r.bbox
        rows.append((y0, x0, x1, y1, n, cs.max(), np.median(fw), min(q[0] for q in cores), rgb, np.median(skins), tap))
    rows.sort()
    print('==', tag, len(rows), 'interior line components (skin eroded 4px, len>=12)')
    for (y0, x0, x1, y1, n, pk, fwm, cmin, rgb, skn, tap) in rows:
        print(' x%4d-%4d y%4d-%4d len%4d peakW %.2f FWHM %.2f coreL %3.0f darkest %-14s skinL %3.0f taper %s' % (
            x0, x1, y0, y1, n, pk, fwm, cmin, str(rgb), skn, ' '.join('%.2f' % t for t in tap)))

P = dict(cen.CLOTHED + cen.BARE)
run(P['v14b'], 'back_bare_skin.png', 'v14 back bare')
run(P['v14c'], 'back_clothed_skin.png', 'v14 back clothed')
