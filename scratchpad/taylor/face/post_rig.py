"""Post-process the rig for the browser: eye overlays get the eye-region alpha, opening masks become RGBA,
and a deformation weight map is written (R head, G breathing chest, B hair sway, A face centre), quarter size."""
import sys, os, glob, json
import numpy as np, cv2
from PIL import Image
RD = sys.argv[1]
er = np.asarray(Image.open(f'{RD}/plates/eye_region.png')).astype(np.float32) / 255
for p in glob.glob(f'{RD}/plates/closed_*.png') + glob.glob(f'{RD}/plates/eye_*.png'):
    if p.endswith('_open.png') or p.endswith('eye_region.png'):
        continue
    a = np.asarray(Image.open(p).convert('RGBA')).copy()
    a[..., 3] = (er * 255).astype(np.uint8)
    Image.fromarray(a, 'RGBA').save(p)
for p in glob.glob(f'{RD}/plates/*_open.png'):
    m = np.asarray(Image.open(p).convert('L'))
    a = np.dstack([np.full(m.shape, 255, np.uint8)] * 3 + [m])
    Image.fromarray(a, 'RGBA').save(p)

body = np.asarray(Image.open(f'{RD}/body.png').convert('RGB')).astype(np.float32)
H, W = body.shape[:2]
R, G, B = body[..., 0], body[..., 1], body[..., 2]
Y = 0.3 * R + 0.59 * G + 0.11 * B
gr, bg = G / np.maximum(R, 1), B / np.maximum(G, 1)
hair = (gr > 0.86) & (bg < 0.86) & (R > 120)
hair = cv2.morphologyEx(hair.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)) > 0
hair = cv2.morphologyEx(hair.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)) > 0
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
# head: everything above the chin line inside the head column, fading out down the neck to the collar
head = np.where(yy < 400, (xx > 520) & (xx < 1200), np.clip((500 - yy) / 100, 0, 1) * ((xx > 700) & (xx < 1020)))
# hanging hair follows the head partly, less toward the tips
hang = hair & (yy > 380) & (yy < 940)
hairw = np.where(hang, np.clip(1 - (yy - 400) / 600, 0.2, 0.85), 0)
headw = np.maximum(head, hairw)
headw = cv2.GaussianBlur(headw.astype(np.float32), (0, 0), 14)
# breathing chest region
chest = np.exp(-(((xx - 860) / 230) ** 2 + ((yy - 640) / 150) ** 2))
chest = np.clip(chest * 1.3, 0, 1)
# hair sway, strongest at the tips
sway = np.where(hang, np.clip((yy - 430) / 420, 0, 1), 0)
sway = cv2.GaussianBlur(sway.astype(np.float32), (0, 0), 10)
# face centre (features move more than the outline when she turns)
face = np.exp(-(((xx - 858) / 105) ** 2 + ((yy - 300) / 115) ** 2))
wm = np.dstack([headw, chest, sway, face])
wm = cv2.resize(wm, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
Image.fromarray(np.clip(wm * 255, 0, 255).astype(np.uint8), 'RGBA').save(f'{RD}/weights.png')
prev = (np.clip(wm[..., :3], 0, 1) * 255).astype(np.uint8)
Image.fromarray(prev).save(f'{RD}/../_weights_rgb.png')
m = json.load(open(f'{RD}/rig.json'))
m['weights'] = {'file': 'weights.png', 'scale': 4, 'pivot': [858, 478]}
json.dump(m, open(f'{RD}/rig.json', 'w'), indent=1)
print('ok')
