"""Lengthen the lower face of the chosen profile candidate (vertical-only, column-wise warp).
Coordinates are in the 680 px head crop (full-res box x 500-1180, y 40-720); the warp runs at 3x (2040 px).
usage: python3 warp_chin.py CAND.png DX DY OUT_680.png [CHIN_DROP]"""
import sys
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates

cand, dx, dy, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
DROP = float(sys.argv[5]) if len(sys.argv) > 5 else 15.0
S = 3
im = Image.open(cand).convert('RGB').resize((680 * S, 680 * S), Image.LANCZOS)
a = np.asarray(im, np.float32)
# align: candidate content sits dx,dy (680 px) up-left of the source -> move it right/down
P = 40
a = np.pad(a, ((P, P), (P, P), (0, 0)), mode='edge')
a = a[P - dy * S:P - dy * S + 680 * S, P - dx * S:P - dx * S + 680 * S]

H = W = 680 * S
xs = np.arange(W) / S  # 680-space x of each column


def amp(x):  # full effect in front of the jaw, fading out before the strand
    return np.clip((310.0 - x) / (310.0 - 265.0), 0, 1)


def chin_y(x):  # under-jaw contour (680 space): 457 at the chin, rising to 450 at x 290
    return np.interp(x, [0, 240, 290, 680], [458, 458, 451, 451])


def bottom_y(x):  # fixed anchor below the chin: low in the background, the choker top near the throat
    return np.interp(x, [0, 262, 286, 680], [510, 510, 476, 476])


grid = np.arange(0, 680, 0.125)
ys_out = np.arange(H) / S
ymap = np.empty((H, W), np.float32)
for j in range(W):
    x = xs[j]
    A = amp(x)
    if A <= 0:
        ymap[:, j] = ys_out * S
        continue
    c = chin_y(x); b = bottom_y(x)
    cp_y = [0, 372, 400, 412, c, c + 4, b, 680]
    cp_d = [0, 0, 4, 4, DROP, DROP, 0, 0]
    d = np.interp(grid, cp_y, cp_d) * A
    f = grid + d
    assert np.all(np.diff(f) > 0), 'non-monotonic warp'
    ymap[:, j] = np.interp(ys_out, f, grid) * S
xmap = np.tile(np.arange(W, dtype=np.float32), (H, 1))
outa = np.stack([map_coordinates(a[..., k], [ymap, xmap], order=3, mode='nearest') for k in range(3)], -1)
o = Image.fromarray(np.clip(outa, 0, 255).astype(np.uint8))
o.save(out.replace('_680', '_3x'))
o.resize((680, 680), Image.LANCZOS).save(out)
print('ok', out)
