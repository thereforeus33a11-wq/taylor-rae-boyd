import sys, json, numpy as np
from PIL import Image
from scipy import ndimage as nd
def fig_mask(a, thr=60):
    g = a.astype(float).mean(2)
    m = g > thr
    m = nd.binary_closing(m, iterations=3)
    m = nd.binary_fill_holes(m)
    lab, n = nd.label(m)
    if n == 0: return m
    sizes = nd.sum(m, lab, range(1, n+1))
    return lab == (1 + int(np.argmax(sizes)))
def geom(p):
    a = np.asarray(Image.open(p).convert('RGB'))
    m = fig_mask(a)
    ys, xs = np.where(m)
    bg = a[~nd.binary_dilation(m, iterations=20)]
    return dict(size=a.shape[:2], top=int(ys.min()), bot=int(ys.max()), left=int(xs.min()), right=int(xs.max()),
                cx=float(xs.mean()), area=int(m.sum()), bg_mean=bg.mean(0).round(2).tolist(), bg_std=bg.std(0).round(2).tolist())
if __name__ == '__main__':
    for p in sys.argv[1:]: print(p, json.dumps(geom(p)))
