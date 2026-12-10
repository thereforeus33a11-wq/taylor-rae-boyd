import numpy as np, sys, json
from PIL import Image
from warp import flip
from warp3 import run2
F = 1663
b = float(sys.argv[1]); pull = float(sys.argv[2]); tag = sys.argv[3]
CFG = {
 'hisleft': dict(y_p0=598, y_pe=740, H=(840, 658), y_c=846, y_end=846, scan_x0=560, scan_x1=900,
     b=b, pull=pull, x_lim=[(580, 800), (600, 800), (640, 805), (660, 815), (700, 830), (760, 840), (800, 835), (862, 820)]),
 'hisright': dict(y_p0=572, y_pe=714, H=(816, F-987), y_c=817, y_end=817, scan_x0=F-1150, scan_x1=F-800,
     b=b, pull=pull, x_lim=[(550, F-862), (600, F-850), (640, F-845), (700, F-840), (760, F-850), (800, F-880), (852, F-900)]),
}
for n, cfg in CFG.items():
    a = np.asarray(Image.open('orig/clothed_%s.png' % n).convert('RGB')).astype(float)
    fr = flip(a) if n == 'hisright' else a
    out, info = run2(cfg, fr)
    if n == 'hisright': out = flip(out)
    Image.fromarray(np.round(out).astype(np.uint8)).save('%s_%s.png' % (n, tag))
    np.savez('%s_%s_info.npz' % (n, tag), **{k: v for k, v in info.items()})
    print(n, 'maxD %.1f at y %d, tooth shift %d' % (info['D'].max(), info['ys'][info['D'].argmax()], info['dt']))
