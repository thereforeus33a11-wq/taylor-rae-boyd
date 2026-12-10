"""Shorten the long cap-bill brim in the her-right profile to a short visor stub (mirror of fix_visor.py)."""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
src, dst = sys.argv[1:3]
a = np.asarray(Image.open(src).convert('RGB')).astype(np.float32); out = a.copy()
bg = np.array([202, 202, 202], np.float32)
# erase the old bill: right of the band front / face outline
for y in range(194, 254):
    xs = 990 if y < 226 else 998
    if y < 200: xs = 989 + (200 - y) * 0  # top outline region near the root stays
    out[y, xs:1075] = bg
S = 4; X0, Y0, X1, Y1 = 960, 180, 1030, 250
def P(pts): return [((x - X0) * S, (y - Y0) * S) for x, y in pts]
lay = Image.new('RGBA', ((X1 - X0) * S, (Y1 - Y0) * S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
RED, HI, UND, INK = (200, 55, 46, 255), (222, 120, 112, 255), (102, 22, 40, 255), (16, 10, 10, 255)
top = [(986.5, 199.6), (998, 204.3), (1006, 207.6)]
tip = (1009.0, 210.5)
seam_root = (996.0, 227.5)
und = [(1007.5, 215), (1003, 222.5), (998.5, 229.5)]
d.polygon(P([tip] + und + [(995, 231), seam_root]), fill=UND)
d.polygon(P([(980, 199)] + top + [tip, seam_root, (980, 227)]), fill=RED)
d.line(P([(989, 203.2), (999, 207.3), (1005, 209.8)]), fill=HI, width=int(1.8 * S))
w = int(3.4 * S)
d.line(P(top + [tip]), fill=INK, width=w, joint='curve')
d.line(P([tip, (1004, 217), (999.5, 223), seam_root]), fill=INK, width=int(2.6 * S), joint='curve')
d.line(P([tip] + und + [(996, 232)]), fill=INK, width=w, joint='curve')
lay = lay.resize((X1 - X0, Y1 - Y0), Image.LANCZOS)
la = np.asarray(lay).astype(np.float32); al = la[..., 3:4] / 255
reg = out[Y0:Y1, X0:X1]
isbg = (np.abs(reg - bg).max(-1, keepdims=True) < 9).astype(np.float32)
halo = np.asarray(Image.fromarray((al[..., 0] * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))).astype(np.float32)[..., None] / 255
hb = np.clip(halo - al, 0, 1) * isbg
reg = reg * (1 - 0.45 * hb) + np.array([226, 225, 225], np.float32) * 0.45 * hb
reg = reg * (1 - al) + la[..., :3] * al
out[Y0:Y1, X0:X1] = reg
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(dst)
