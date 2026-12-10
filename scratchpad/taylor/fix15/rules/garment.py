import numpy as np
from measure_v14 import ld, FILES
from probe import classes, runs
def garment_mask(c, b):
    pc, tc, kc, _ = classes(c)
    skin_c = pc | tc
    d = np.abs(c - b).sum(2) > 45
    return d & ~skin_c
def scan(view, xs, y0, y1, which='bottom'):
    c, b = (ld(p) for p in FILES[view])
    pale, tan, ink, fg = classes(b)
    g = garment_mask(c, b)
    out = {}
    for x in xs:
        gy = np.where(g[y0:y1, x])[0]
        py = np.where(pale[y0:y1, x])[0]
        if which == 'bottom':
            out[x] = (int(gy[-1] + y0) if len(gy) else None, int(py[-1] + y0) if len(py) else None)
        else:
            out[x] = (int(gy[0] + y0) if len(gy) else None, int(py[0] + y0) if len(py) else None)
    return out
if __name__ == '__main__':
    import sys
    v = sys.argv[1]; xs = [int(t) for t in sys.argv[2].split(',')]
    for x, (gg, pp) in scan(v, xs, int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]).items():
        print(v, x, sys.argv[5], 'garment', gg, 'pale', pp, 'band', (pp - gg) if (gg and pp) else None)
