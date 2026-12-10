"""s8b_crease.py - clean the lid/crease skin between brow and upper liner (mirrored-patch blotches, broken dashed
crease marks): smooth it (median + normalised gaussian inside the region only) and draw one crisp thin crease arc
~5.5 px above the liner, as v14 draws it. Usage: s8b_crease.py IN.png KIND OUT.png"""
import os
import sys
import numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dr
from s6_hair import big_lock
from PIL import Image

W_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'work')
EYES = {'L': (716, 772, [(712, 257), (724, 256), (736, 255), (748, 255), (760, 258.5), (772, 262)]),
        'R': (828, 886, [(828, 262), (838, 259.5), (850, 256), (862, 255), (874, 255), (886, 257.5), (898, 258)])}
CREASE = np.array([118.0, 62.0, 50.0])


def run(inp, kind, out):
    img = dr.load_rgb(inp)
    H, W = img.shape[:2]
    lab = np.asarray(Image.open(os.path.join(W_, f's1_{kind}_labels.png')))
    prot = big_lock(lab)
    prot |= np.load(os.path.join(W_, f's6_{kind}_bangalpha.npy')) > 0.02
    prot |= np.load(os.path.join(W_, f's3_{kind}_browalpha.npy')) > 0.02
    prot = ndi.binary_dilation(prot, iterations=2)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float64)
    for k, (xa, xb, pts) in EYES.items():
        P = np.array(pts, float)
        lt = np.interp(xx, P[:, 0], P[:, 1])
        R = (xx >= xa) & (xx <= xb) & (yy >= 242) & (yy < lt - 1.0) & ~prot
        if not R.any():
            continue
        y0, y1 = 236, 266
        x0, x1 = xa - 6, xb + 7
        sub = img[y0:y1, x0:x1]
        r = R[y0:y1, x0:x1].astype(np.float64)
        sm = np.empty_like(sub)
        for c in range(3):
            med = ndi.median_filter(sub[..., c], size=5)
            num = ndi.gaussian_filter(med * r, 1.4)
            den = ndi.gaussian_filter(r, 1.4)
            sm[..., c] = np.where(den > 1e-3, num / np.maximum(den, 1e-3), sub[..., c])
        a = ndi.gaussian_filter(r, 0.5) * r
        a = np.maximum(a, r * 0.0)
        a = np.where(r > 0, 1.0, 0.0)
        sub[:] = sub * (1 - a[..., None]) + sm * a[..., None]
        # crease arc
        xs = np.linspace(xa + 6, xb - 6, 40)
        C = np.stack([xs, np.interp(xs, P[:, 0], P[:, 1]) - 5.5 - 1.2 * np.sin(np.linspace(0, np.pi, 40))], 1)
        w = dr.taper_profile(C, 0.95, t0=0.3, t1=0.3, wmin=0.25)
        ac = dr.stroke_alpha(C, w, ss=6) * 0.85 * (1 - prot)
        dr.over(img, ac, CREASE)
    dr.save_rgb(out, img)


if __name__ == '__main__':
    run(*sys.argv[1:4])
