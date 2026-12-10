import sys, numpy as np, cv2
from PIL import Image
R, W = sys.argv[1], sys.argv[2]
OX, OY = 525, 40
def load(n):
    a = np.asarray(Image.open(f'{R}/face/aligned/{n}.png').convert('RGB')).astype(np.float32)
    return cv2.resize(a, (640, 640), interpolation=cv2.INTER_AREA)
hair = np.asarray(Image.open(W + '/hair_front_mask_headcrop.png')) > 127
ZONES = [(736, 316, 806, 356), (846, 288, 952, 356)]     # his right brow gap, his left brow
def brows(a):
    Rr, G, B = a[..., 0], a[..., 1], a[..., 2]
    Y = 0.3 * Rr + 0.59 * G + 0.11 * B
    m = (Y < 62) & (Rr - B >= 7) & (Rr - G >= 6)
    z = np.zeros(m.shape, bool)
    for x0, y0, x1, y1 in ZONES:
        z[y0 - OY:y1 - OY, x0 - OX:x1 - OX] = True
    m &= z & ~hair
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)) > 0
    n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=8)
    keep = np.zeros(n, bool); keep[1:] = st[1:, 4] >= 25
    return keep[lab]
tiles = []
for n in ['neutral', 'x_sad', 'c_sad', 'x_angry', 'c_angry', 'x_surprised', 'c_surprised', 'x_worried', 'c_worried', 'x_pout', 'c_pout']:
    a = load(n); m = brows(a)
    v = a.copy(); v[m] = v[m] * 0.3 + np.float32([0, 255, 0]) * 0.7
    t = v[300 - OY:400 - OY, 726 - OX:975 - OX]
    t = cv2.putText(np.clip(t, 0, 255).astype(np.uint8).copy(), n, (3, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 0), 1)
    tiles.append(t)
rows = [np.hstack(tiles[i:i + 3] + [np.zeros_like(tiles[0])] * (3 - len(tiles[i:i + 3]))) for i in range(0, len(tiles), 3)]
t = np.vstack(rows)
Image.fromarray(t).resize((t.shape[1] * 2, t.shape[0] * 2), Image.NEAREST).save(W + '/probe_brows.png')
