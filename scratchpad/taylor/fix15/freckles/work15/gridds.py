import sys, cv2, numpy as np
from PIL import Image
src, out = sys.argv[1], sys.argv[2]
x0, y0, x1, y1 = [int(v) for v in sys.argv[3:7]]
s = float(sys.argv[7]); step = int(sys.argv[8])
im = np.asarray(Image.open(src).convert('RGB'))[y0:y1, x0:x1].copy()
im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_NEAREST)
for gx in range((x0 // step + 1) * step, x1, step):
    X = int((gx - x0) * s); im[:, X] = (im[:, X] * 0.5 + np.array([0, 160, 255]) * 0.5).astype(np.uint8)
    cv2.putText(im, str(gx), (X + 2, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (0, 0, 200), 1)
for gy in range((y0 // step + 1) * step, y1, step):
    Y = int((gy - y0) * s); im[Y, :] = (im[Y, :] * 0.5 + np.array([0, 160, 255]) * 0.5).astype(np.uint8)
    cv2.putText(im, str(gy), (2, Y - 2), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (0, 0, 200), 1)
Image.fromarray(im).save(out)
print(im.shape)
