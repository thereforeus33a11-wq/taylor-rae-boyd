import sys, numpy as np
from PIL import Image
sys.path.insert(0, "/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/tools")
from common import luma
img = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(float)
L = luma(img)
def rows(x_line_from, x_lo, x_hi, sdir, y0, y1, step=2):
    for y in range(y0, y1, step):
        xs = range(x_lo, x_hi) if sdir > 0 else range(x_hi, x_lo, -1)
        # find the line: first dark pixel scanning from the gap side, then inner edge
        seen = False; xe = None
        for x in xs:
            if L[y, x] < 100: seen = True
            elif seen and L[y, x] > 110: xe = x; break
        if xe is None: print(y, "no line"); continue
        n = 0
        while 0 <= xe + sdir * n < img.shape[1] and (img[y, xe + sdir * n, 2] - img[y, xe + sdir * n, 0]) > 5: n += 1
        print(y, "edge", xe, "band", n)
for spec in sys.argv[2:]:
    a = [int(v) for v in spec.split(",")]
    print("spec", a); rows(None, a[0], a[1], a[2], a[3], a[4])
