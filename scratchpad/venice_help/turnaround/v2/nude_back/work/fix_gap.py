# Paint out the fold shape above the thigh-gap top in r2_p3_up (no model involved).
import sys, numpy as np, cv2
from PIL import Image, ImageDraw
src, out = sys.argv[1], sys.argv[2]
im = np.asarray(Image.open(src).convert('RGB')).copy()
# region to repaint: the pouch + the two curves splitting off the crease, above the gap-top U
R = Image.new('L', (im.shape[1], im.shape[0]), 0)
ImageDraw.Draw(R).polygon([(823, 1234), (837, 1234), (853, 1262), (852, 1283), (843, 1285), (817, 1285), (808, 1283), (807, 1262)], fill=255)
mask = np.asarray(R).copy()
bgr = cv2.cvtColor(im, cv2.COLOR_RGB2BGR)
fill = cv2.inpaint(bgr, mask, 9, cv2.INPAINT_TELEA)
fill = cv2.cvtColor(fill, cv2.COLOR_BGR2RGB)
# smooth the filled area so no streaks of the old lines remain
blur = cv2.GaussianBlur(fill, (0, 0), 4)
m = cv2.GaussianBlur(mask.astype(np.float32) / 255, (0, 0), 1.2)[..., None]
res = (blur * m + im * (1 - m)).astype(np.uint8)
P = Image.fromarray(res); d = ImageDraw.Draw(P)
line = (58, 14, 12)
# crease: straight down to the middle of the gap-top U
d.line([(830, 1226), (830, 1252), (830.5, 1272), (830.5, 1287)], fill=line, width=2)
# gluteal fold lines continue in toward the crease end, thinning out
d.line([(811, 1272), (818, 1278), (825, 1283), (829, 1286)], fill=line, width=2)
d.line([(849, 1272), (842, 1278), (835, 1283), (831, 1286)], fill=line, width=2)
P = P.filter(__import__('PIL.ImageFilter', fromlist=['x']).GaussianBlur(0.0))
# soften only the newly drawn lines a touch to match the anti-aliased line art
a = np.asarray(P).astype(np.float32)
region = np.zeros(mask.shape, np.float32); region[1220:1292, 804:856] = 1
soft = cv2.GaussianBlur(a, (0, 0), 0.6)
a = soft * region[..., None] + a * (1 - region[..., None])
Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(out)
