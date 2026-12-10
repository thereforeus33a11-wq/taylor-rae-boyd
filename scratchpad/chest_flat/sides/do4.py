import numpy as np, sys
from PIL import Image
from scipy.ndimage import distance_transform_edt
from warp import flip, silhouette
from warp3 import run2
from shade import flatten
F = 1663
b = float(sys.argv[1]); strength = float(sys.argv[2]); tag = sys.argv[3]
CFG = {
 'hisleft': dict(y_p0=598, y_pe=740, H=(840, 658), y_c=846, y_end=846, scan_x0=560, scan_x1=900,
     b=b, pull=0, x_lim=[(580, 800), (600, 800), (640, 805), (660, 815), (700, 830), (760, 840), (800, 835), (862, 820)]),
 'hisright': dict(y_p0=572, y_pe=714, H=(816, F-987), y_c=817, y_end=817, scan_x0=F-1150, scan_x1=F-800,
     b=b, pull=0, x_lim=[(550, F-862), (600, F-850), (640, F-845), (700, F-840), (760, F-850), (800, F-880), (852, F-900)]),
}
for n, cfg in CFG.items():
    a = np.asarray(Image.open('orig/clothed_%s.png' % n).convert('RGB')).astype(float)
    fr = flip(a) if n == 'hisright' else a
    out, info = run2(cfg, fr)
    H_, W_ = out.shape[:2]
    # zone = rows with D>0 (+ a few rows), cols in front of x_lim - 15
    zone = np.zeros((H_, W_), bool)
    ys = info['ys']; D = info['D']; xl = info['xl']
    c_new = silhouette(out, ys[0], ys[-1] + 1, cfg['scan_x0'], cfg['scan_x1'])
    fed = np.full((H_, W_), 999.0)
    for i, y in enumerate(ys):
        if D[i] < 0.5 or np.isnan(c_new[i]): continue
        x1 = int(xl[i] - 15)
        zone[y, :x1] = True
        fed[y, :] = np.arange(W_) - c_new[i]
    if strength > 0:
        out, adj, w = flatten(out, zone, fed, strength=strength)
    if n == 'hisright': out = flip(out)
    Image.fromarray(np.round(out).astype(np.uint8)).save('%s_%s.png' % (n, tag))
    np.savez('%s_%s_info.npz' % (n, tag), **{k: v for k, v in info.items()})
    print(n, 'maxD %.1f' % D.max())
