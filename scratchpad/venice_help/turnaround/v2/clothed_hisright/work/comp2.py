import sys, json, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
# usage: comp2.py CAND.png SCALE OUT_crop.png [feather]   (background-tone corrected composite)
cand, scale, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]
feather = float(sys.argv[4]) if len(sys.argv) > 4 else 4
S = np.asarray(Image.open('work/crop_side_640.png').convert('RGB')).astype(float)
sz = round(640*scale)
Ci = Image.open(cand).convert('RGB').resize((sz, sz), Image.LANCZOS)
P = Image.new('RGB', (max(sz,640), max(sz,640)), (177, 177, 175)); P.paste(Ci, (0, 0))
C = np.asarray(P.crop((0, 0, 640, 640))).astype(float)
def isbg(A):
    ref = np.median(A[560:640, 560:640].reshape(-1, 3), 0)
    return (np.abs(A - ref).sum(2) < 18)
bg = isbg(S) & isbg(C)
bg = ndi.binary_erosion(bg, iterations=3)
w = bg.astype(float); D = np.zeros_like(S)
ws = ndi.gaussian_filter(w, 25)
for k in range(3):
    D[..., k] = ndi.gaussian_filter((C[..., k] - S[..., k]) * w, 25) / np.maximum(ws, 1e-3)
# where no background nearby, fall back to the global mean offset
g = ((C - S)[bg]).mean(0)
low = ws < 0.02
D[low] = g
Cc = np.clip(C - D, 0, 255)
disp = [(240,120),(390,120),(400,200),(560,230),(560,480),(300,480),(245,445),(230,436),(140,432),(140,400),(170,370),(170,200)]
poly = [(160+x/1.5, 120+y/1.5) for x, y in disp]
M = Image.new('L', (640, 640), 0); ImageDraw.Draw(M).polygon(poly, fill=255)
M = np.asarray(M.filter(ImageFilter.GaussianBlur(feather))).astype(float)[..., None] / 255
O = Cc * M + S * (1 - M)
Image.fromarray(np.round(O).astype(np.uint8)).save(out)
Image.fromarray(np.round(Cc).astype(np.uint8)).save(out.replace('.png', '_candcorr.png'))
print('global bg offset', g.round(2), 'D range', D.min().round(1), D.max().round(1))
