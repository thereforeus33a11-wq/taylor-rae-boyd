import sys, numpy as np, cv2
from PIL import Image
src, dst = sys.argv[1:3]; box = list(map(int, sys.argv[3:7])); sc = int(sys.argv[7]) if len(sys.argv) > 7 else 2
a = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)[box[1]:box[3], box[0]:box[2]]
m = cv2.medianBlur(a.astype(np.uint8), 5).astype(np.float32)
R, G, B = m[..., 0], m[..., 1], m[..., 2]
Y = 0.3 * R + 0.59 * G + 0.11 * B; gr = G / np.maximum(R, 1)
skin = (R - B > 30) & (R > 110)
pale = gr > 0.745
out = np.full(a.shape, 255, np.float32)
# tan: shade <-> lit by luminance; pale same
tl = skin & ~pale & (Y > 165); ts = skin & ~pale & (Y <= 165)
pl = skin & pale & (Y > 200); ps = skin & pale & (Y <= 200)
out[ts] = (150, 60, 30); out[tl] = (240, 150, 90); out[ps] = (120, 120, 200); out[pl] = (190, 230, 255)
out[(Y < 70)] = 0
o = np.concatenate([a, out], 1)
Image.fromarray(o.clip(0, 255).astype(np.uint8)).resize((o.shape[1] * sc, o.shape[0] * sc), Image.NEAREST).save(dst)
