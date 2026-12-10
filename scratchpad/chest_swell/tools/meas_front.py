"""Front width per row, same method as chest_flat/review_r2/width2.py
(non-tee = skin or neutral light background; scan out from x=840)."""
import numpy as np
from PIL import Image
def nontee(a):
    a = a.astype(int); r, g, b = a[..., 0], a[..., 1], a[..., 2]; l = (r * 299 + g * 587 + b * 114) / 1000
    skin = (r - b > 25) & (l > 70)
    bg = (l > 150) & (np.abs(r - b) < 15) & (np.abs(r - g) < 15)
    return skin | bg
def edges(m, y, cx=840):
    row = m[y]
    def e(d):
        x = cx
        while 2 < x < 1660:
            if row[x] and row[x + d] and row[x + 2 * d]: return x
            x += d
        return -1
    return e(-1), e(1)
def widths(a, ys):
    m = nontee(a); return {int(y): edges(m, y) for y in ys}
if __name__ == '__main__':
    import sys
    ims = [np.asarray(Image.open(p).convert('RGB')) for p in sys.argv[1:]]
    ws = [widths(a, range(700, 841, 5)) for a in ims]
    for y in range(700, 841, 5):
        print(y, ' | '.join(f'{w[y][0]:4d}-{w[y][1]:4d} w{w[y][1]-w[y][0]:3d}' for w in ws))
