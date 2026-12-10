# Repaint the fold area above the thigh-gap top in r2_p3_up as flat cel shapes (no model):
# buttock contours meet the crease at one point J, flat shadow where the thighs meet, arched gap top.
import sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
src, out = sys.argv[1], sys.argv[2]
base = Image.open(src).convert('RGB')
X0, Y0, X1, Y1 = 790, 1214, 870, 1316          # patch box
K = 4                                          # supersampling
W = (184, 144, 138); S = (167, 129, 122); BG = (188, 184, 182); LINE = (52, 12, 10); BLACK = (6, 5, 3)
def P(x, y): return ((x - X0) * K, (y - Y0) * K)
patch = base.crop((X0, Y0, X1, Y1)).resize(((X1 - X0) * K, (Y1 - Y0) * K), Image.LANCZOS)
d = ImageDraw.Draw(patch)
poly = [(821, 1230), (839, 1230), (856, 1262), (857, 1302), (803, 1302), (804, 1262)]
d.polygon([P(*p) for p in poly], fill=W)
J = (830, 1265)
left = [(800, 1280.5), (806, 1276), (812, 1272), (818, 1268.6), (824, 1266.2), J]
right = [(860, 1280), (854, 1274.5), (848, 1271), (842, 1268.4), (836, 1266.2), J]
# shadow where the inner thighs meet: below the two contours, down to the gap
d.polygon([P(*p) for p in left + right[::-1][1:]] + [P(860, 1303), P(800, 1303)], fill=S)
# arched gap top between the side lines (centres x 817 and 841)
arch = [(817 + 24 * t / 40, 1302 - 18 * math.sin(math.pi * t / 40)) for t in range(41)]
d.polygon([P(*p) for p in arch] + [P(841, 1306), P(817, 1306)], fill=BG)
d.line([P(*p) for p in arch], fill=BLACK, width=4 * K, joint='curve')
d.line([P(817, 1296), P(817, 1306)], fill=BLACK, width=4 * K)
d.line([P(841, 1296), P(841, 1306)], fill=BLACK, width=4 * K)
# contours and crease
d.line([P(*p) for p in left], fill=LINE, width=4 * K, joint='curve')
d.line([P(*p) for p in right], fill=LINE, width=4 * K, joint='curve')
d.line([P(830, 1226), P(830, 1246), P(830, J[1])], fill=LINE, width=2 * K)
patch = patch.resize((X1 - X0, Y1 - Y0), Image.LANCZOS)
# paste through the repaint polygon (slightly grown, feathered), leaving the rest pixel-identical
m = Image.new('L', base.size, 0)
ImageDraw.Draw(m).polygon([(820, 1228), (840, 1228), (858, 1262), (859, 1304), (801, 1304), (802, 1262)], fill=255)
m = m.filter(ImageFilter.GaussianBlur(1.0)).crop((X0, Y0, X1, Y1))
region = base.crop((X0, Y0, X1, Y1)); region.paste(patch, (0, 0), m)
base.paste(region, (X0, Y0)); base.save(out)
