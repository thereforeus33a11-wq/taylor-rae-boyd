"""Scan a pale->tan edge (pale on the 'before' side) along columns or rows.
usage: edgescan.py file axis(col|row) start stop step lo hi [T] [reverse]
 col: for x in range(start,stop,step) scan y in lo..hi (pale above, tan below)
 row: for y in range(start,stop,step) scan x in lo..hi (pale left, tan right)
 reverse: tan before pale (tan above / left)
Metric: R-G (pale ~38-52, tan ~62-75)."""
import sys
import numpy as np
from PIL import Image
def median_filter(r, size=5, mode='nearest'):
    h = size // 2
    p = np.pad(r, h, mode='edge')
    return np.array([np.median(p[i:i + size]) for i in range(len(r))])

f = sys.argv[1]; axis = sys.argv[2]
start, stop, step, lo, hi = map(int, sys.argv[3:8])
T = float(sys.argv[8]) if len(sys.argv) > 8 else 58
rev = len(sys.argv) > 9 and sys.argv[9] == 'reverse'
a = np.asarray(Image.open(f).convert('RGB')).astype(int)
R, G, B = a[..., 0], a[..., 1], a[..., 2]
RG = R - G
skin = (R > 140) & (RG > 20) & (RG < 95) & (R - B > 50)

for k in range(start, stop, step):
    if axis == 'col':
        r = RG[lo:hi, k].astype(float); g = G[lo:hi, k]; sk = skin[lo:hi, k]; px = a[lo:hi, k]
    else:
        r = RG[k, lo:hi].astype(float); g = G[k, lo:hi]; sk = skin[k, lo:hi]; px = a[k, lo:hi]
    if rev:
        r = r[::-1]; g = g[::-1]; sk = sk[::-1]; px = px[::-1]
    s = median_filter(r, size=5, mode='nearest')
    n = len(s)
    found = None
    for i in range(6, n - 10):
        if s[i] < T and s[i + 1] >= T and np.all(s[i + 1:i + 9] >= T - 2) and np.all(sk[i - 6:i + 9]) and np.all(s[i-6:i+1] < T + 1):
            found = i
            break
    if found is None:
        print(f"{axis} {k}: no edge"); continue
    i = found
    pale = np.median(r[max(0, i - 10):i - 4]); tan = np.median(r[i + 5:i + 11])
    span = tan - pale
    w = int(np.sum((r[i - 8:i + 9] > pale + 0.2 * span) & (r[i - 8:i + 9] < tan - 0.2 * span)))
    gp = np.median(g[max(0, i - 12):i - 4]); halo = int(g[i - 4:i + 1].max() - gp)
    pos = (lo + (n - 1 - i) if rev else lo + i)
    pc = tuple(int(v) for v in np.median(px[max(0, i - 12):i - 4], axis=0))
    tc = tuple(int(v) for v in np.median(px[i + 5:i + 13], axis=0))
    seq = ' '.join(f"{int(v)}" for v in r[i - 5:i + 7])
    flag = []
    if w > 3: flag.append('SOFT')
    if halo > 8: flag.append(f'HALO+{halo}')
    if span < 12: flag.append('LOWCONTRAST')
    print(f"{axis} {k}: edge@{pos} w={w} pale={pc}(RG{pale:.0f}) tan={tc}(RG{tan:.0f}) span={span:.0f} seq[{seq}] {' '.join(flag)}")
