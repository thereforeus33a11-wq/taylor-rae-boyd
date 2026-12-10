"""Crown = top edge of the skull outline ink (first ink pixel), ahoge excluded. Read-only."""
import sys, numpy as np
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/g1/tools')
from crop import P
from PIL import Image
def isbg(px, key):
    r, g, b = px
    if key == 'af7': return b > r + 60          # sky
    return abs(r-g) < 8 and abs(g-b) < 8 and 185 < r < 225   # grey
def crown(key, x0, x1, y1=200):
    a = np.array(Image.open(P[key]).convert('RGB')).astype(int)
    out = {}
    for x in range(x0, x1):
        col = a[:y1, x]; L = col.mean(1)
        y = 0
        while y < y1-30:
            if L[y] < 120 and y > 0 and isbg(col[y-1], key):
                # ink run
                e = y
                while e < y1 and L[e] < 140: e += 1
                below = col[e+2:e+25]
                if len(below) and not any(isbg(p, key) for p in below):
                    out[x] = y; break
                y = e
            y += 1
    return out
if __name__ == '__main__':
    for key in ['af7', 'fb', 'fc']:
        o = crown(key, 700, 940)
        xs = np.array(sorted(o)); ys = np.array([o[x] for x in xs])
        m = ys.min(); best = xs[ys == m]
        # parabola fit around the apex (+-60 px)
        sel = np.abs(xs - best.mean()) <= 60
        c = np.polyfit(xs[sel], ys[sel], 2); xa = -c[1]/(2*c[0]); ya = np.polyval(c, xa)
        print(key, 'min first-ink y', m, 'at x', best.min(), '-', best.max(), '| parabola apex (%.1f, %.1f)' % (xa, ya))
        print('   profile', [(x, o[x]) for x in range(720, 930, 10) if x in o])
