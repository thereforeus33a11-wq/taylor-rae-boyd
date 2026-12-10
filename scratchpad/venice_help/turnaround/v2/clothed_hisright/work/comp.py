import sys, json, numpy as np
from PIL import Image, ImageDraw, ImageFilter
# usage: comp.py CAND.png SCALE OUT_crop.png [feather]
cand, scale, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]
feather = float(sys.argv[4]) if len(sys.argv) > 4 else 4
S = Image.open('work/crop_side_640.png').convert('RGB')
sz = round(640*scale)
C = Image.open(cand).convert('RGB').resize((sz, sz), Image.LANCZOS)
if sz >= 640: C = C.crop((0, 0, 640, 640))
else:
    P = Image.new('RGB', (640, 640), (177, 177, 175)); P.paste(C, (0, 0)); C = P
disp = [(240,120),(390,120),(400,200),(560,230),(560,480),(300,480),(245,445),(230,436),(140,432),(140,400),(170,370),(170,200)]
poly = [(160+x/1.5, 120+y/1.5) for x, y in disp]
M = Image.new('L', (640, 640), 0); ImageDraw.Draw(M).polygon(poly, fill=255)
M = M.filter(ImageFilter.GaussianBlur(feather))
json.dump({'poly_crop': poly, 'feather': feather}, open('work/mask_poly.json', 'w'))
M.save('work/mask_face.png')
out_im = Image.composite(C, S, M); out_im.save(out)
