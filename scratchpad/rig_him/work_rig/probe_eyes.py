import sys, glob, os
import numpy as np, cv2
from PIL import Image
R, W = sys.argv[1], sys.argv[2]
OX, OY, S = 525, 40, 2
hair = np.asarray(Image.open(R + '/body/masks/hair.png'))[OY:OY+640, OX:OX+640] > 127
hair2 = cv2.resize(hair.astype(np.uint8), (1280, 1280), interpolation=cv2.INTER_NEAREST) > 0
# eye boxes in canon coords
EYEBOX = {'L': (726, 336, 814, 404), 'R': (858, 326, 948, 396)}
def cb(b):  # canon box -> 2x crop coords
    return tuple(int(v) for v in ((b[0]-OX)*S, (b[1]-OY)*S, (b[2]-OX)*S, (b[3]-OY)*S))
def fill_holes(m):
    ff = np.pad(m.astype(np.uint8), 1).copy()
    cv2.floodFill(ff, None, (0, 0), 2)
    return ff[1:-1, 1:-1] != 2
def masks(a):
    R_, G, B = a[..., 0], a[..., 1], a[..., 2]
    Y = 0.3*R_ + 0.59*G + 0.11*B
    mx, mn = a.max(2), a.min(2)
    purple = (B - G >= 10) & (R_ - G >= 5) & (np.abs(R_ - B) <= 34) & (Y < 150) & (B >= 28)
    white = (Y > 128) & (mx - mn < 32) & (B >= G - 3)
    dark = mx < 60
    return purple, white, dark, Y
def eye(a, k):
    x0, y0, x1, y1 = cb(EYEBOX[k])
    purple, white, dark, Y = masks(a)
    box = np.zeros(a.shape[:2], bool); box[y0:y1, x0:x1] = True
    hd = cv2.dilate(hair2.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    pu = purple & box & ~hair2
    wh = white & box & ~hd
    m = (pu | wh)
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)) > 0
    n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=8)
    keep = np.zeros(n, bool)
    for i in range(1, n):
        if st[i, 4] >= 120: keep[i] = True
    m = keep[lab]
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (23, 23))) > 0
    m = fill_holes(m) & box & ~hair2
    return pu & m, m
names = ['neutral'] + sorted(os.path.basename(f)[:-4] for f in glob.glob(R + '/face/aligned/[xce]_*.png'))
tiles = []
for n in names:
    a = np.asarray(Image.open(f'{R}/face/aligned/{n}.png').convert('RGB')).astype(np.float32)
    vis = a.copy() * 0.75
    for k in 'LR':
        pu, op = eye(a, k)
        vis[op] = vis[op] * 0.4 + np.float32([0, 150, 255]) * 0.6
        vis[pu & op] = vis[pu & op] * 0.4 + np.float32([255, 0, 255]) * 0.6
    x0, y0, _, _ = cb(EYEBOX['L']); _, _, x1, y1 = cb(EYEBOX['R'])
    t = np.clip(vis[y0-20:y1+10, x0-10:x1+10], 0, 255).astype(np.uint8)
    t = cv2.putText(t.copy(), n, (4, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
    tiles.append(t)
rows = [np.hstack(tiles[i:i+3] + [np.zeros_like(tiles[0])] * (3 - len(tiles[i:i+3]))) for i in range(0, len(tiles), 3)]
Image.fromarray(np.vstack(rows)).save(W + '/probe_eyes.png')
print(len(tiles), tiles[0].shape)
