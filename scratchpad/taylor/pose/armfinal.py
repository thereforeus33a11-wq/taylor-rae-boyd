"""python armfinal.py S.png seg_prefix cfg.json -> <prefix>_armF.png ; adds hand polygon, drops denim/excluded patches"""
import sys, json
import numpy as np, cv2
from PIL import Image, ImageDraw
Sp, pre, cfgp = sys.argv[1:4]
cfg = json.load(open(cfgp))
S = np.asarray(Image.open(Sp).convert('RGB')).astype(np.float32)
H, W = S.shape[:2]
arm = np.asarray(Image.open(pre + '_arm.png')) > 127
def poly(pts):
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).polygon([tuple(p) for p in pts], fill=1); return np.asarray(m) > 0
R, G, B = S[..., 0], S[..., 1], S[..., 2]
Y = 0.3 * R + 0.59 * G + 0.11 * B
denim = (B > R + 25) & (Y < 140)
hand = poly(cfg['hand'])
arm |= hand
k, lab, st, _ = cv2.connectedComponentsWithStats(arm.astype(np.uint8), 8)
j = 1 + np.argmax(st[1:, 4]); arm = lab == j
ff = arm.astype(np.uint8).copy(); m2 = np.zeros((H + 2, W + 2), np.uint8); cv2.floodFill(ff, m2, (0, 0), 1)
arm = arm | (ff == 0)
arm &= ~(denim & ~hand)
for e in cfg.get('exclude', []):
    arm &= ~poly(e)
arm = cv2.morphologyEx(arm.astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))) > 0
k, lab, st, _ = cv2.connectedComponentsWithStats(arm.astype(np.uint8), 8)
arm = lab == 1 + np.argmax(st[1:, 4])
Image.fromarray((arm * 255).astype(np.uint8)).save(pre + '_armF.png')
ov = S.copy(); ov[arm] = ov[arm] * 0.55 + np.array([0, 255, 0]) * 0.45
ys, xs = np.nonzero(arm)
Image.fromarray(ov[ys.min() - 20:ys.max() + 20, xs.min() - 40:xs.max() + 40].astype(np.uint8)).save(pre + '_armF_ov.png')
print('arm px', int(arm.sum()))
