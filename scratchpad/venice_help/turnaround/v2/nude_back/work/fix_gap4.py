# Repaint the fold area above the thigh-gap top in r2_p3_up (no model):
# 1) inpaint the old fold shape so the inner-cheek shading continues smoothly,
# 2) buttock contours meet the crease at one point J, flat shadow where the thighs meet,
# 3) rounded gap top joining the existing gap side lines.
import sys, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
src, out = sys.argv[1], sys.argv[2]
im = np.asarray(Image.open(src).convert('RGB')).copy()
H, Wd = im.shape[:2]
up = Image.new('L', (Wd, H), 0)
ImageDraw.Draw(up).polygon([(821, 1229), (839, 1229), (856, 1262), (857, 1292), (803, 1292), (804, 1262)], fill=255)
upm = np.asarray(up).copy()
inp = cv2.cvtColor(cv2.inpaint(cv2.cvtColor(im, cv2.COLOR_RGB2BGR), upm, 6, cv2.INPAINT_TELEA), cv2.COLOR_BGR2RGB)
blur = cv2.GaussianBlur(inp, (0, 0), 2.5)
f = (cv2.GaussianBlur(upm.astype(np.float32), (0, 0), 1.0) / 255)[..., None]
im = (blur * f + im * (1 - f)).astype(np.uint8)
base = Image.fromarray(im)
X0, Y0, X1, Y1 = 766, 1214, 894, 1316; K = 4
S = (167, 129, 122); BG = (189, 182, 180); LINE = (52, 12, 10); BLACK = (6, 5, 3)
def P(x, y): return ((x - X0) * K, (y - Y0) * K)
orig_patch = base.crop((X0, Y0, X1, Y1))
patch = orig_patch.resize(((X1 - X0) * K, (Y1 - Y0) * K), Image.LANCZOS)
d = ImageDraw.Draw(patch)
J = (830, 1266)
left = [(774, 1295.2), (778, 1293.4), (784, 1290.5), (788, 1288.5), (792, 1286.5), (798, 1282), (804, 1278), (810, 1273.6), (816, 1270.2), (822, 1267.8), (826.5, 1266.6), J]
right = [(886, 1294.3), (882, 1292.8), (876, 1290), (872, 1288), (868, 1285.5), (862, 1281.5), (856, 1276.5), (850, 1272.4), (844, 1269.6), (838, 1267.6), (833.5, 1266.6), J]
d.polygon([P(*p) for p in left + right[::-1][1:]] + [P(888, 1306), P(772, 1306)], fill=S)
cx, top, rx, yb = 829, 1288, 12, 1306
arch = [(cx - rx + 2 * rx * t / 60, yb - (yb - top) * math.sqrt(max(0.0, 1 - ((2 * t / 60) - 1) ** 2))) for t in range(61)]
d.polygon([P(*p) for p in arch], fill=BG)
d.line([P(*p) for p in arch], fill=BLACK, width=4 * K, joint='curve')
d.line([P(*p) for p in left], fill=LINE, width=4 * K, joint='curve')
d.line([P(*p) for p in right], fill=LINE, width=4 * K, joint='curve')
d.line([P(830, 1222), P(830, J[1])], fill=LINE, width=2 * K)
patch = patch.resize((X1 - X0, Y1 - Y0), Image.LANCZOS)
m = Image.new('L', (Wd, H), 0)
ImageDraw.Draw(m).polygon([(824, 1222), (836, 1222), (840, 1250), (884, 1284), (884, 1306), (776, 1306), (776, 1284), (820, 1250)], fill=255)
m = m.filter(ImageFilter.GaussianBlur(0.8)).crop((X0, Y0, X1, Y1))
orig_patch.paste(patch, (0, 0), m); base.paste(orig_patch, (X0, Y0)); base.save(out)
