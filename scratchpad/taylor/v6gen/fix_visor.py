"""Shorten the long cap-bill visor brim in the her-left profile to a short visor stub."""
import sys, numpy as np
from PIL import Image, ImageDraw
src, dst = sys.argv[1:3]
a = np.asarray(Image.open(src).convert('RGB')).astype(np.float32); out = a.copy()
bg = np.array([202, 202, 202], np.float32)
isbg = np.abs(a - bg).max(-1) < 9
L = a.mean(-1)
# forehead outline (left edge of the ink) under the old underside
FACE = np.array([[160, 703], [206, 703], [207, 703], [212, 701], [216, 699], [222, 697], [228, 696], [232, 694], [236, 693]], float)
def xface(y):
    return int(round(np.interp(y, FACE[:, 0], FACE[:, 1])))
for y in range(160, 233):
    out[y, 626:xface(y)] = bg
# new brim, drawn at 4x
S = 4; X0, Y0, X1, Y1 = 670, 160, 730, 230
def P(pts): return [((x - X0) * S, (y - Y0) * S) for x, y in pts]
lay = Image.new('RGBA', ((X1 - X0) * S, (Y1 - Y0) * S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
top = [(712, 175.0), (700, 179.5), (692, 183.0)]
tip = (689.5, 186.5)
edge_root = (706, 205.5)
und_bot = [(691, 190.5), (696, 198), (703, 207)]
RED, HI, UND, INK = (188, 44, 41, 255), (214, 150, 160, 255), (111, 32, 49, 255), (16, 10, 10, 255)
# underside sliver, then top surface over it
d.polygon(P([tip, und_bot[0], und_bot[1], und_bot[2], (706, 207), edge_root]), fill=UND)
d.polygon(P(top + [tip, edge_root, (712, 205)]), fill=RED)
# soft highlight strip along the top
d.line(P([(711, 177.6), (700, 182.0), (694, 184.8)]), fill=HI, width=int(2.2 * S))
# outlines
w = int(3.4 * S)
d.line(P(top + [tip]), fill=INK, width=w, joint='curve')
d.line(P([tip, (693, 192), (699, 199), edge_root]), fill=INK, width=int(2.6 * S), joint='curve')
d.line(P([tip] + und_bot), fill=INK, width=w, joint='curve')
lay = lay.resize((X1 - X0, Y1 - Y0), Image.LANCZOS)
la = np.asarray(lay).astype(np.float32)
al = la[..., 3:4] / 255
reg = out[Y0:Y1, X0:X1]
# light halo outside the new outline, like the rest of the line art
halo = np.asarray(Image.fromarray((al[..., 0] * 255).astype(np.uint8)).filter(__import__('PIL.ImageFilter', fromlist=['x']).MaxFilter(5))).astype(np.float32)[..., None] / 255
hb = np.clip(halo - al, 0, 1) * isbg[Y0:Y1, X0:X1, None] * (np.abs(reg - bg).max(-1, keepdims=True) < 9)
reg = reg * (1 - 0.45 * hb) + np.array([226, 225, 225], np.float32) * 0.45 * hb
reg = reg * (1 - al) + la[..., :3] * al
out[Y0:Y1, X0:X1] = reg
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(dst)
