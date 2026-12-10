"""overlay_items.py <out> x0 y0 x1 y1 scale : the art (1x) at scale with each metal item's code outline (alpha 0.5 contour)."""
import sys, cv2, numpy as np
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean/master_G3/code')
from items_G3 import all_items, SRC_DEFAULT
from c_metal2 import item_alpha
out = sys.argv[1]; x0, y0, x1, y1, s = map(int, sys.argv[2:7])
src = sys.argv[7] if len(sys.argv) > 7 else SRC_DEFAULT
im = cv2.imread(src)[y0:y1, x0:x1]
z = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC)
H, W = z.shape[:2]
for it in all_items():
    a = item_alpha(it, (y1 - y0) * 2, (x1 - x0) * 2, x0, y0)
    if a.max() < 0.5: continue
    a = cv2.resize(a, (W, H), interpolation=cv2.INTER_LINEAR)
    cs, _ = cv2.findContours((a > 0.5).astype(np.uint8), cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(z, cs, -1, (0, 255, 255), 1)
for x in range(x0 - x0 % 10 + 10, x1, 10):
    cv2.putText(z, str(x), ((x - x0) * s + 2, 12), 0, 0.35, (0, 255, 0), 1); cv2.line(z, ((x - x0) * s, 0), ((x - x0) * s, 6), (0, 255, 0), 1)
for y in range(y0 - y0 % 10 + 10, y1, 10):
    cv2.putText(z, str(y), (2, (y - y0) * s - 2), 0, 0.35, (0, 255, 0), 1); cv2.line(z, (0, (y - y0) * s), (6, (y - y0) * s), (0, 255, 0), 1)
cv2.imwrite(out, z)
