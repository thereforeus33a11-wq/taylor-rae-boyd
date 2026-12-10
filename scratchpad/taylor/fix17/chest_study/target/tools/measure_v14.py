"""Re-measure our v14 profile contours at the OUTER ink edge (first non-background pixel from image-left)."""
import sys, json
import numpy as np
from PIL import Image
T = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/'

def load(p):
    return np.array(Image.open(T + p).convert('RGB')).astype(int)

def outer_edge(a, y, x0=560, x1=900, mirror=False):
    row = a[y]
    if mirror:   # herright faces image-right: scan from the right, report as herleft x (1663 - u)
        for u in range(1663 - x0, 1663 - x1, -1):
            if np.abs(row[u] - (201, 201, 201)).max() > 8:
                return 1663 - u
        return None
    for x in range(x0, x1):
        if np.abs(row[x] - (202, 202, 202)).max() > 8:
            return x
    return None

def ink_mid(a, y, x0, x1):
    """centre of the dark ink run starting at the outer edge"""
    row = a[y]
    lum = row.mean(1)
    xs = [x for x in range(x0, x1) if lum[x] < 110]
    if not xs:
        return None
    run = [xs[0]]
    for x in xs[1:]:
        if x == run[-1] + 1:
            run.append(x)
        else:
            break
    return (run[0] + run[-1]) / 2.0, run[0], run[-1]

if __name__ == '__main__':
    hb, hc = load('herleft/bare_v14.png'), load('herleft/clothed_v14.png')
    rb, rc = load('herright/bare_v14a.png'), load('herright/clothed_v14a.png')
    out = {}
    for y in list(range(500, 660, 5)) + list(range(660, 1001, 10)):
        e_b = outer_edge(hb, y); e_c = outer_edge(hc, y)
        m = ink_mid(hb, y, e_b, e_b + 12) if e_b else None
        r_b = outer_edge(rb, y, mirror=True); r_c = outer_edge(rc, y, mirror=True)
        out[y] = dict(bare=e_b, clothed=e_c, bare_ink_mid=m[0] if m else None, hr_bare=r_b, hr_clothed=r_c)
        print(y, 'HL bare', e_b, 'mid', m, 'HL clothed', e_c, '| HR(mirrored) bare', r_b, 'clothed', r_c)
