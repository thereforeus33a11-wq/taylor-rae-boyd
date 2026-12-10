import numpy as np
from PIL import Image
import cv2
for v in ['front','her_left_side','back','her_right_side']:
    a = np.asarray(Image.open(f"/home/user/kyoko-agent/taylor/v3/{v}.png").convert("RGB")).astype(int)
    d = np.abs(a-204).max(axis=2)
    # background-ish: within 12
    near = d<=12
    # flood-fill from corners: connected region of near-bg
    n, lab = cv2.connectedComponents(near.astype(np.uint8), connectivity=4)
    bgl = lab[0,0]
    bg = lab==bgl
    vals = a[bg]
    print(v, 'bg px', bg.sum(), 'mean', vals.mean(0).round(2), 'std', vals.std(0).round(2))
    # count exact 204
    ex = (a==204).all(axis=2)
    print('  exact204 frac of bg', (ex&bg).sum()/bg.sum())
    # deviation image amplified
    dev = np.zeros(a.shape[:2],np.uint8)
    dd = np.abs(a-204).sum(axis=2)
    dev[bg] = np.clip(dd[bg]*40,0,255)
    dev[~bg] = 128
    Image.fromarray(dev).resize((848,1264)).save(f"bgdev_{v}.png")
