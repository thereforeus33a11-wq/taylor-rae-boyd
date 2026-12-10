import numpy as np, json, sys
from PIL import Image
from warp import run, flip, silhouette
S = float(sys.argv[1]) if len(sys.argv) > 1 else 20
tag = sys.argv[2] if len(sys.argv) > 2 else 'v1'
F = 1663
CFG = {
 'hisleft': dict(A=(565, 803), H=(840, 658), y_stop=846, scan_x0=560, scan_x1=900,
     S=S, yp=612, exp=1.6, fade_in=(598, 614), fade_out=(826, 842),
     x_lim=[(565, 800), (600, 800), (640, 805), (660, 815), (700, 830), (760, 840), (800, 835), (846, 820)]),
 'hisright': dict(A=(532, F-851), H=(836, F-988), y_stop=840, scan_x0=F-1150, scan_x1=F-800,
     S=S, yp=588, exp=1.6, fade_in=(570, 588), fade_out=(818, 836),
     x_lim=[(532, F-860), (600, F-850), (640, F-845), (700, F-840), (760, F-850), (800, F-880), (840, F-900)]),
}
res = {}
for n, cfg in CFG.items():
    a = np.asarray(Image.open('orig/clothed_%s.png' % n).convert('RGB')).astype(float)
    fr = flip(a) if n == 'hisright' else a
    out, info = run(cfg, fr)
    if n == 'hisright': out = flip(out)
    o8 = np.round(out).astype(np.uint8)
    Image.fromarray(o8).save('%s_%s.png' % (n, tag))
    np.savez('%s_%s_info.npz' % (n, tag), **info)
    print(n, 'max D %.1f at y %d' % (info['D'].max(), info['ys'][info['D'].argmax()]))
