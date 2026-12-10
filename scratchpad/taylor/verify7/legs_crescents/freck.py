import sys, cv2
import numpy as np
f = sys.argv[1]; x0, y0, x1, y1 = map(int, sys.argv[2:6])
a = cv2.imread(f, cv2.IMREAD_COLOR)[..., ::-1].astype(int)
sub = a[y0:y1, x0:x1]
R, G, B = sub[..., 0], sub[..., 1], sub[..., 2]
RG = R - G
skin = (R > 120) & (RG > 15) & (RG < 100) & (R - B > 40)
Gu = G.astype(np.uint8)
bg = cv2.medianBlur(Gu, 21).astype(int)
d = bg - G
core = ((d > 25) & skin).astype(np.uint8)
soft = ((d > 8) & skin).astype(np.uint8)
n, lab, st, cen = cv2.connectedComponentsWithStats(soft, connectivity=8)
rows = []
for i in range(1, n):
    area = st[i, cv2.CC_STAT_AREA]
    if area < 2 or area > 400: continue
    m = lab == i
    ca = int((core & m).sum())
    if ca == 0: continue
    w = st[i, cv2.CC_STAT_WIDTH]; h = st[i, cv2.CC_STAT_HEIGHT]
    rows.append((area, ca, w, h, int(d[m].max()), cen[i][0] + x0, cen[i][1] + y0, tuple(sub[m][np.argmin(G[m])])))
rows.sort(key=lambda r: -r[0])
if not rows:
    print('no freckles'); sys.exit()
areas = np.array([r[0] for r in rows]); cores = np.array([r[1] for r in rows])
diam = 2 * np.sqrt(areas / np.pi); cdiam = 2 * np.sqrt(cores / np.pi)
print(f"{f} box {x0},{y0},{x1},{y1}: n={len(rows)} median outer diam={np.median(diam):.1f}px core diam={np.median(cdiam):.1f}px  "
      f"max outer={diam.max():.1f}  halo ratio (soft-core)/soft median={np.median((areas-cores)/areas):.2f}")
print("largest:")
for r in rows[:12]:
    print(f"  area={r[0]} core={r[1]} bbox={r[2]}x{r[3]} depth={r[4]} at ({r[5]:.0f},{r[6]:.0f}) darkest={r[7]}")
