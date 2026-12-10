import sys, glob, os, json
import numpy as np, cv2
from PIL import Image
R = sys.argv[1]; W = sys.argv[2]
OX, OY = 525, 40
body = np.asarray(Image.open(R + '/body/body.png').convert('RGB')).astype(np.float32)
base = body[OY:OY + 640, OX:OX + 640]
def load(n):
    a = np.asarray(Image.open(f'{R}/face/aligned/{n}.png').convert('RGB')).astype(np.float32)
    return cv2.resize(a, (640, 640), interpolation=cv2.INTER_AREA)
n0 = load('neutral'); print('neutral(down) vs canon mean abs', np.abs(n0 - base).mean(), np.abs(n0-base).max())
groups = {'x': [], 'c': [], 'e': [], 'v': []}
for f in sorted(glob.glob(R + '/face/aligned/*.png')):
    n = os.path.basename(f)[:-4]
    if n == 'neutral': continue
    a = load(n)
    d = np.abs(a - base).max(2)
    d = cv2.GaussianBlur(d, (0, 0), 1.5)
    groups[n[0]].append((n, d))
for g, L in groups.items():
    m = np.max([d for _, d in L], 0)
    sig = m > 28
    ys, xs = np.where(sig[:, :])
    print(g, 'bbox canon', xs.min() + OX, ys.min() + OY, xs.max() + OX, ys.max() + OY)
    Image.fromarray(np.clip(m * 2, 0, 255).astype(np.uint8)).save(f'{W}/diff_{g}.png')
    for n, d in L:
        s = d > 28
        s = cv2.morphologyEx(s.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)) > 0
        ys, xs = np.where(s)
        if len(xs): print('  ', n, xs.min() + OX, ys.min() + OY, xs.max() + OX, ys.max() + OY, int(s.sum()))
