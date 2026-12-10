"""Chin = lowest point of the face skin (top of the jaw ink under the chin), scanning down from below the mouth. Read-only."""
import sys, numpy as np
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/g1/tools')
from crop import P
from PIL import Image
def chin(key, x0, x1, ystart, yend):
    a = np.array(Image.open(P[key]).convert('RGB')).astype(int)
    out = {}
    for x in range(x0, x1):
        L = a[ystart:yend, x].mean(1)
        idx = np.nonzero(L < 90)[0]
        if len(idx): out[x] = ystart + idx[0]
    return out
if __name__ == '__main__':
    for key, x0, x1, ys in [('af7', 770, 830, 375), ('fb', 780, 840, 370)]:
        o = chin(key, x0, x1, ys, 440)
        xs = np.array(sorted(o)); y = np.array([o[x] for x in xs])
        print(key, 'jaw-ink top y by column:', [(x, o[x]) for x in range(x0, x1, 4)])
        print('   max (lowest) =', y.max(), 'at x', xs[y == y.max()])
