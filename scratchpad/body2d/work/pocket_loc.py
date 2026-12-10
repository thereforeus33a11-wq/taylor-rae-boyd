import sys, numpy as np, cv2
sys.path.insert(0, '.')
from PIL import Image
sys.argv = ['x', '--out', '../under']
src = open('gate_pockets.py').read().split('res = {}')[0]
exec(src)
want = {'hands_R': 8, 'hands_L': 8, 'feet_L/boot_off': 6, 'feet_R/sock_off': 6, 'nails/R': 0}
tiles = []
for folder, off, on, box in ITEMS:
    if folder not in want: continue
    x0, y0, x1, y1 = box; pad = 12
    X0, Y0, X1, Y1 = max(0, x0 - pad), max(0, y0 - pad), min(L.W, x1 + pad), min(L.H, y1 + pad)
    o, _ = compose(off, on, (X0, Y0, X1, Y1)); d, _ = compose([], [], (X0, Y0, X1, Y1))
    foot = np.zeros((Y1 - Y0, X1 - X0), bool)
    for n in off: foot |= lay(n)[Y0:Y1, X0:X1, 3] > 0
    isbg = np.abs(o - L.bg).max(2) <= 3; wasbg = np.abs(d - L.bg).max(2) <= 3
    n_, lab, st, cen = cv2.connectedComponentsWithStats(isbg.astype(np.uint8), 4)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    for i in range(1, n_):
        if i in border: continue
        m = lab == i
        if (m & foot).any() and not (m & wasbg).all() and st[i, 4] >= want[folder]:
            cx, cy = cen[i]
            print(folder, 'pocket', int(st[i, 4]), 'px at', int(cx + X0), int(cy + Y0), 'bbox w,h', st[i, 2], st[i, 3])
            if len(tiles) < 6:
                r = 14; ax, ay = int(cx), int(cy)
                c = np.clip(o[max(0, ay - r):ay + r, max(0, ax - r):ax + r], 0, 255).astype(np.uint8)
                c2 = np.clip(d[max(0, ay - r):ay + r, max(0, ax - r):ax + r], 0, 255).astype(np.uint8)
                t = np.concatenate([c2, np.full((c.shape[0], 2, 3), 30, np.uint8), c], 1)
                tiles.append(Image.fromarray(t).resize((t.shape[1] * 8, t.shape[0] * 8), Image.NEAREST))
if tiles:
    W = max(t.size[0] for t in tiles); H = sum(t.size[1] + 6 for t in tiles)
    sh = Image.new('RGB', (W, H), (20, 20, 20)); y = 0
    for t in tiles: sh.paste(t, (0, y)); y += t.size[1] + 6
    sh.save('../work/pockets_big.png'); print(sh.size)
