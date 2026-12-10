import sys, numpy as np, cv2
from PIL import Image
B = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32)
R, G, Bc = B[..., 0], B[..., 1], B[..., 2]
skin = (R > 150) & (R - Bc > 28) & (G / np.maximum(R, 1) < 0.92) & (G / np.maximum(R, 1) > 0.5)
skin_e = cv2.erode(skin.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool)
L = B.mean(2)
med = cv2.medianBlur(np.clip(L, 0, 255).astype(np.uint8), 9).astype(np.float32)
dark = (L < med - float(sys.argv[2]) if len(sys.argv) > 2 else L < med - 18)
cand = dark & cv2.dilate(skin_e.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
n, lab, st, cen = cv2.connectedComponentsWithStats(cand.astype(np.uint8), connectivity=8)
pts = []
for i in range(1, n):
    a = st[i, cv2.CC_STAT_AREA]; w = st[i, cv2.CC_STAT_WIDTH]; h = st[i, cv2.CC_STAT_HEIGHT]
    if 1 <= a <= 14 and max(w, h) <= 5:
        pts.append(cen[i])
pts = np.array(pts)
print(len(pts), 'dot-like blobs')
if len(pts):
    G_ = np.zeros((2528 // 80 + 1, 1696 // 80 + 1), int)
    np.add.at(G_, ((pts[:, 1] // 80).astype(int), (pts[:, 0] // 80).astype(int)), 1)
    for i, j in zip(*np.nonzero(G_ >= 2)):
        print('  y%d-%d x%d-%d: %d' % (i * 80, i * 80 + 80, j * 80, j * 80 + 80, G_[i, j]))
