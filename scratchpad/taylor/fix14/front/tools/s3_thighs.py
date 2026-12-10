import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
F='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front'
C = load(F+'/work/c_s2.png')
RC = ((200, 214, 224), (176, 184, 196), (196, 206, 216))
# her right thigh (image-left), inner contour: skin at -x
ctrl = [(1212, None), (1240, None), (1270, None), (1300, None), (1330, None), (1360, None), (1390, None), (1420, None), (1450, None), (1480, None), (1505, None)]
C, _ = vector_edge(C, (755, 805), 'last', ctrl, -1,
                   [(1212, 4.9), (1270, 5.3), (1330, 5.1), (1400, 4.7), (1450, 3.9), (1505, 3.1)],
                   [(1212, 3.0), (1260, 3.6), (1350, 4.2), (1430, 4.4), (1470, 2.5), (1505, 0.0)],
                   1212, 1505, (735, 1205, 800, 1512), rim_cols=RC)
# her left thigh (image-right), inner contour: skin at +x
ctrl = [(1212, None), (1240, None), (1270, None), (1300, None), (1330, None), (1360, None), (1390, None), (1420, None), (1450, None), (1480, None), (1505, None), (1530, None)]
C, _ = vector_edge(C, (800, 850), 'first', ctrl, +1,
                   [(1212, 4.6), (1270, 5.3), (1330, 4.6), (1400, 3.8), (1450, 3.6), (1530, 3.8)],
                   [(1212, 3.5), (1270, 4.5), (1350, 5.0), (1450, 5.0), (1530, 5.0)],
                   1212, 1530, (800, 1205, 880, 1537), rim_cols=RC, extra=13.0, ramp=30)
save(C, F+'/work/c_s3.png')
# her right thigh: one crisp crease stroke instead of a thin blue-grey line beside a hard wedge edge
H, W = C.shape[:2]
def near(pts, r):
    return stroke_cov((H, W), [(x + 0.5, y + 0.5) for x, y in pts], lambda t: np.full_like(t, 2 * r)) > 0.01
g = L(C)
old = [(717.5, 1278), (722.5, 1300), (725.5, 1312), (729.0, 1326), (734.0, 1338), (736.5, 1350), (739.0, 1360), (741.5, 1370), (745.5, 1382), (748.0, 1392)]
ref = cv2.medianBlur(np.clip(g, 0, 255).astype(np.uint8), 11).astype(np.float32)
m = near(old, 3.2) & (g < ref - 7)
edge2 = [(742.5, 1440), (743.5, 1450), (744.5, 1462)]
m |= near(edge2, 2.0) & (g < ref - 7)
R_, G_, B_ = C[..., 0], C[..., 1], C[..., 2]
skin = (R_ > 140) & (R_ - B_ > 40)
C = erase(C, m, grow=1, valid=skin & ~dil(m, 1) & near(old + edge2, 12), feather=0.6)
# soften the wedge edge (keep tone, remove the hard step)
wedge = [(725.0, 1322), (730.0, 1350), (734.5, 1380), (738.5, 1410), (742.0, 1435), (745.0, 1465), (747.0, 1480)]
cor = stroke_cov((H, W), [(x + 0.5, y + 0.5) for x, y in wedge], lambda t: np.full_like(t, 12.0))
cor = cv2.GaussianBlur(cor, (0, 0), 2.0)
bl = cv2.GaussianBlur(C, (0, 0), 3.0)
C = C * (1 - cor[..., None]) + bl * cor[..., None]
crease = [(716.8, 1276), (720.6, 1294), (724.6, 1311), (728.8, 1328), (733.0, 1346), (736.8, 1364), (740.4, 1382), (743.0, 1396)]
cov = stroke_cov((H, W), [(x + 0.5, y + 0.5) for x, y in crease], taper(1.7, 0.3, 0.45, 0.3))
C = paint(C, cov, (74, 36, 28))
save(C, F+'/work/c_s3.png')
print('crease px', m.sum())
