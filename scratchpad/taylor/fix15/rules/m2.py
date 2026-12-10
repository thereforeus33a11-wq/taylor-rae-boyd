import sys, numpy as np
from measure_v14 import ld, FILES, denim, red, col_runs
from probe import classes, crown_sole, runs
def go(view, xs, y0, y1):
    c, b = (ld(p) for p in FILES[view])
    pale, tan, ink, fg = classes(b)
    _, sole = crown_sole(fg)
    diff = np.abs(c - b).sum(2) > 40
    rc = red(c)
    print(f'== {view} sole {sole}')
    for x in xs:
        gr = runs(diff[y0:y1, x], y0, 4)
        pr = runs(pale[y0:y1, x], y0, 4)
        rr = runs(rc[y0:y1, x], y0, 2)
        kr = runs(ink[y0:y1, x], y0, 2)
        print(f' x {x}: garment {gr} | pale {pr} | red {rr} | ink {kr}')
go(sys.argv[1], [int(t) for t in sys.argv[2].split(',')], int(sys.argv[3]), int(sys.argv[4]))
