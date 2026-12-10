"""Paste zones of an AI-edited crop back into the full image with feathered masks.
python zpaste.py base crop X0 Y0 out sigma  x0,y0,x1,y1 [x0,y0,x1,y1 ...]   (zones in crop coordinates)"""
import sys, numpy as np, cv2
from PIL import Image
base = np.array(Image.open(sys.argv[1]).convert("RGB")).astype(np.float32)
crop = np.array(Image.open(sys.argv[2]).convert("RGB")).astype(np.float32)
X0, Y0, out, sig = int(sys.argv[3]), int(sys.argv[4]), sys.argv[5], float(sys.argv[6])
h, w = crop.shape[:2]
m = np.zeros((h, w), np.float32)
for z in sys.argv[7:]:
    x0, y0, x1, y1 = map(int, z.split(",")); m[y0:y1, x0:x1] = 1
m = cv2.GaussianBlur(m, (0, 0), sig)
m = np.clip((m - 0.5) * 2 + 0.5, 0, 1)  # keep the zone core solid, feather only the rim
reg = base[Y0:Y0 + h, X0:X0 + w]
base[Y0:Y0 + h, X0:X0 + w] = reg * (1 - m[..., None]) + crop * m[..., None]
Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).save(out)
