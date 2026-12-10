import sys, numpy as np
from PIL import Image
im=np.array(Image.open(sys.argv[1]).convert('RGB')).astype(int)
for spec in sys.argv[2:]:
    name, box = spec.split('=')
    x0,y0,x1,y1 = map(int, box.split(','))
    p=im[y0:y1,x0:x1].reshape(-1,3); lum=p@np.array([.299,.587,.114])
    def h(m): return '#%02X%02X%02X'%tuple(np.median(m,0).astype(int))
    print(f"{name:18s} box({x0},{y0},{x1},{y1}) median {h(p)}  dark5pct {h(p[lum<=np.percentile(lum,5)])}  dark20pct {h(p[lum<=np.percentile(lum,20)])}  bright20pct {h(p[lum>=np.percentile(lum,80)])}")
