"""Old (v14) image-right face boundary, outer side: the outline ink on the cheek
and the black jaw wedge. Used as the source side of the image-right hair warp."""
import sys, json
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from common import *

def old_right_boundary():
    B = load(V14B)
    Y = luma(B)
    dark = Y < 110
    # wedge + R outline connected dark component, seeded inside the wedge
    lab, n = ndi.label(dark)
    wl = lab[385, 850]
    comp = lab == wl
    # cheek part: for rows 262..345, rightmost dark pixel of the outline run
    # (scan right from the skin, first dark run whose right side is hair)
    cheek = []
    for y in range(266, 344):
        xs = None
        for x in range(872, 905):
            if dark[y, x] and Y[y, x + 1:x + 4].max() > 150 and not dark[y, x + 1]:
                xs = x
                break
        if xs is not None:
            # sub-pixel: 50 % crossing between xs and xs+1
            a, b = Y[y, xs], Y[y, xs + 1]
            f = (110 - a) / max(b - a, 1e-6)
            cheek.append((xs + float(np.clip(f, 0, 1)), y))
    # wedge part: for columns, lowest pixel of the wedge component
    wedge = []
    for x in range(818, 893):
        ys = np.nonzero(comp[:, x])[0]
        ys = ys[(ys > 330) & (ys < 430)]
        if len(ys):
            yb = ys.max()
            a, b = Y[yb, x], Y[yb + 1, x]
            f = (110 - a) / max(b - a, 1e-6)
            wedge.append((x, yb + float(np.clip(f, 0, 1))))
    return np.array(cheek), np.array(wedge)

if __name__ == '__main__':
    ch, we = old_right_boundary()
    json.dump(dict(cheek=ch.tolist(), wedge=we.tolist()), open(os.path.join(WORK, 'old_right_boundary.json'), 'w'))
    print(ch[::6]); print(we[::6])
