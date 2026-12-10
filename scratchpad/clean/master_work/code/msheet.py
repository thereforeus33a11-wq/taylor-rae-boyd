"""msheet.py out.png V x0 y0 x1 y1 zoom : original final vs clean master 2x (and master 1x when zoom<=1), 1x coords."""
import sys, numpy as np, cv2
CL = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean'
out, V = sys.argv[1], sys.argv[2]; x0, y0, x1, y1 = map(int, sys.argv[3:7]); z = float(sys.argv[7])
fin = cv2.imread(f'{CL}/../new_body/detail/mouth/final_{V}.png')
m2 = cv2.imread(f'{CL}/master_2x/final_{V}_2x.png'); m1 = cv2.imread(f'{CL}/master_1x/final_{V}_1x.png')
o = fin[y0:y1, x0:x1]
if z <= 1:
    panels = [('orig 1x', cv2.resize(o, None, fx=z, fy=z, interpolation=cv2.INTER_AREA)),
              ('master 1x', cv2.resize(m1[y0:y1, x0:x1], None, fx=z, fy=z, interpolation=cv2.INTER_AREA))]
else:
    panels = [('orig (Lanczos)', cv2.resize(o, None, fx=z, fy=z, interpolation=cv2.INTER_LANCZOS4 if z <= 2 else cv2.INTER_CUBIC)),
              ('master 2x', cv2.resize(m2[2 * y0:2 * y1, 2 * x0:2 * x1], None, fx=z / 2, fy=z / 2, interpolation=cv2.INTER_NEAREST if z > 2 else cv2.INTER_AREA))]
H = max(p.shape[0] for _, p in panels); W = sum(p.shape[1] for _, p in panels) + 8
s = np.full((H + 20, W, 3), 255, np.uint8); x = 0
for n, p in panels:
    s[20:20 + p.shape[0], x:x + p.shape[1]] = p; cv2.putText(s, n, (x + 3, 15), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1); x += p.shape[1] + 8
cv2.imwrite(out, s)
