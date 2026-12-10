import numpy as np, cv2
from skimage.morphology import skeletonize
from skimage.measure import label, regionprops
from scipy.ndimage import map_coordinates
import cen

INK_L = 14.0

def measure(path, box, thr=30, minlen=8):
    A = cen.load(path).astype(np.float32)
    L = 0.299 * A[..., 0] + 0.587 * A[..., 1] + 0.114 * A[..., 2]
    x0, y0, x1, y1 = box
    d = cen.darkness(cen.load(path), 9)
    m = np.zeros_like(d, bool)
    m[y0:y1, x0:x1] = d[y0:y1, x0:x1] > thr
    sk = skeletonize(m)
    lab = label(sk, connectivity=2)
    best = max(regionprops(lab), key=lambda r: r.area)
    pts = best.coords  # (y,x)
    # order points along the line roughly by principal axis
    c = pts - pts.mean(0)
    u = np.linalg.svd(c, full_matrices=False)[2][0]
    order = np.argsort(c @ u)
    pts = pts[order]
    n = len(pts)
    Ls = cv2.GaussianBlur(L, (0, 0), 1.0)
    gy, gx = np.gradient(Ls)
    res = []
    for i in range(0, n):
        y, x = pts[i]
        # tangent from neighbours
        a = pts[max(0, i - 3)]; b = pts[min(n - 1, i + 3)]
        t = (b - a).astype(float); t /= (np.linalg.norm(t) + 1e-6)
        nrm = np.array([-t[1], t[0]])  # (dy,dx) normal
        s = np.arange(-7, 7.01, 0.1)
        yy = y + nrm[0] * s; xx = x + nrm[1] * s
        prof = map_coordinates(L, [yy, xx], order=1)
        rgb = [map_coordinates(A[..., k], [yy, xx], order=1) for k in range(3)]
        core = np.argmin(prof)
        skin = max(np.median(prof[:15]), np.median(prof[-15:]))
        skin_lo = min(np.median(prof[:15]), np.median(prof[-15:]))
        depth = skin - prof[core]
        cov = np.clip(skin - prof, 0, None).sum() * 0.1 / max(skin - INK_L, 1)
        half = prof < skin - depth / 2
        fwhm = half.sum() * 0.1
        res.append((i, depth, cov, fwhm, prof[core], tuple(int(r[core]) for r in rgb), skin))
    return pts, res

def summary(name, path, box, thr=30):
    pts, res = measure(path, box, thr)
    r = np.array([[q[1], q[2], q[3], q[4]] for q in res])
    n = len(res)
    cov = r[:, 1]
    # smoothed coverage along the line
    cs = np.convolve(cov, np.ones(5) / 5, mode='same')
    pk = int(np.argmax(cs))
    cores = sorted(res, key=lambda q: q[4])[:max(1, n // 7)]
    corergb = tuple(int(np.median([c[5][k] for c in cores])) for k in range(3))
    # taper: coverage at fractions of the length
    fr = [0.0, 0.05, 0.1, 0.2, 0.3, 0.5, 0.7, 0.8, 0.9, 0.95, 1.0]
    tap = [cs[min(n - 1, int(f * (n - 1)))] / max(cs.max(), 1e-6) for f in fr]
    (ya, xa), (yb, xb) = pts[0], pts[-1]
    print('%-22s len %3d px  ends (%d,%d)-(%d,%d)  peak cov w %.2f at %.2f  FWHM med %.2f  core luma min %.0f med-darkest %s  skin %.0f' % (
        name, n, xa, ya, xb, yb, cs.max(), pk / max(n - 1, 1), np.median(r[:, 2]), r[:, 3].min(), corergb, np.median([q[6] for q in res])))
    print('   taper(cov/peak) at 0,5,10,20,30,50,70,80,90,95,100%%: ' + ' '.join('%.2f' % t for t in tap))

if __name__ == '__main__':
    P = dict(cen.CLOTHED + cen.BARE)
    B = P['v14b']; C = P['v14c']
    jobs = [('fold L (bare)', B, (650, 1215, 806, 1250)), ('fold R (bare)', B, (862, 1215, 1015, 1255)),
            ('fold L (clothed)', C, (650, 1215, 806, 1250)), ('fold R (clothed)', C, (862, 1215, 1015, 1255)),
            ('cleft (bare)', B, (820, 1010, 845, 1200)), ('dimple L (bare)', B, (772, 955, 792, 985)),
            ('dimple R (bare)', B, (870, 955, 892, 985)), ('knee L crease', B, (640, 1665, 700, 1690)),
            ('knee L tendon in', B, (630, 1630, 660, 1712)), ('knee L tendon out', B, (690, 1630, 720, 1715)),
            ('knee R crease', B, (930, 1665, 990, 1690)), ('knee R tendon', B, (915, 1625, 945, 1710)),
            ('achilles L in', B, (660, 2235, 676, 2300)), ('achilles L out', B, (698, 2235, 714, 2300)),
            ('elbow L 1', B, (545, 805, 562, 852)), ('elbow L 2', B, (582, 825, 612, 860)),
            ('axilla L', B, (640, 552, 672, 612)), ('axilla R', B, (1015, 555, 1045, 608)),
            ('elbow R diag', B, (1015, 830, 1050, 870))]
    for nm, p, bx in jobs:
        try:
            summary(nm, p, bx)
        except Exception as e:
            print(nm, 'ERR', e)
