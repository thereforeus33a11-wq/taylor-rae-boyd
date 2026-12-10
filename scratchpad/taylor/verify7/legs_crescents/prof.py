import sys
from PIL import Image
import numpy as np

def load(f):
    return np.asarray(Image.open(f).convert('RGB')).astype(int)

def col(a, x, y0, y1):
    """print compact column profile"""
    out = []
    for y in range(y0, y1):
        r, g, b = a[y, x]
        out.append(f"{y}:{r},{g},{b}")
    print(f"x={x}  " + "  ".join(out))

def row(a, y, x0, x1):
    out = []
    for x in range(x0, x1):
        r, g, b = a[y, x]
        out.append(f"{x}:{r},{g},{b}")
    print(f"y={y}  " + "  ".join(out))

def edge_width(vals, lo, hi, tol=0.15):
    """vals: 1D G-channel along profile, monotonic transition between lo and hi.
    returns count of px strictly between lo+tol*(hi-lo) and hi-tol*(hi-lo)"""
    span = hi - lo
    a = lo + tol * span
    b = hi - tol * span
    return int(np.sum((vals > a) & (vals < b)))

if __name__ == '__main__':
    f = sys.argv[1]
    a = load(f)
    mode = sys.argv[2]
    if mode == 'col':
        x = int(sys.argv[3]); y0 = int(sys.argv[4]); y1 = int(sys.argv[5])
        col(a, x, y0, y1)
    elif mode == 'row':
        y = int(sys.argv[3]); x0 = int(sys.argv[4]); x1 = int(sys.argv[5])
        row(a, y, x0, x1)

def ramp(v, i, direction_sign, flat=2):
    """v: 1D array; i: index inside ramp. Walk both ways until local change < flat
    for 2 consecutive steps. returns (start,end) indices."""
    n = len(v)
    s = i
    while s > 1 and abs(v[s] - v[s-1]) >= flat or (s > 1 and abs(v[s-1]-v[s-2]) >= flat):
        s -= 1
        if s <= 1: break
    e = i
    while e < n-2 and (abs(v[e+1] - v[e]) >= flat or abs(v[e+2]-v[e+1]) >= flat):
        e += 1
    return s, e

def scan_cols(a, xs, y0, y1, ch=1, win=6, mindrop=25, sign=-1):
    """for each x: find location of biggest change in channel ch over window `win`
    within y0..y1 (sign=-1: values decrease going down = pale above tan below).
    report ramp width and plateau colours"""
    res = []
    for x in xs:
        v = a[y0:y1, x, ch].astype(float)
        d = (v[win:] - v[:-win]) * sign
        if len(d) == 0: continue
        j = int(np.argmax(d))
        if d[j] < mindrop:
            res.append((x, None)); continue
        # within window find steepest single step
        seg = (v[j+1:j+win+1] - v[j:j+win]) * sign
        k = j + int(np.argmax(seg))
        s, e = ramp(v, k, sign)
        top = tuple(a[y0+s, x]); bot = tuple(a[y0+e+1 if y0+e+1 < a.shape[0] else y0+e, x])
        res.append((x, (y0+s, y0+e, e-s, top, bot)))
    return res
