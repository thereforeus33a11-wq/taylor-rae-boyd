import sys, numpy as np, cv2
from PIL import Image
# usage: sheet.py out scale x0 y0 x1 y1 img1 [img2 ...]
out, k = sys.argv[1], float(sys.argv[2]); x0, y0, x1, y1 = map(int, sys.argv[3:7])
tiles = []
for p in sys.argv[7:]:
    a = np.asarray(Image.open(p).convert("RGB"))[y0:y1, x0:x1]
    a = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_NEAREST if k >= 1 else cv2.INTER_AREA)
    tiles.append(a); tiles.append(np.full((a.shape[0], 6, 3), 255, np.uint8))
Image.fromarray(np.concatenate(tiles[:-1], 1)).save(out)
