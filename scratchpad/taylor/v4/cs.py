import sys, glob
from PIL import Image, ImageDraw
# python cs.py out.png src x0 y0 x1 y1 scale files...   (src crop first, then candidates)
out, src = sys.argv[1], sys.argv[2]
x0,y0,x1,y1 = map(int, sys.argv[3:7]); sc = float(sys.argv[7]); files = sys.argv[8:]
ims = [("SRC", Image.open(src).convert("RGB").crop((x0,y0,x1,y1)))] + [(f.split('/')[-1][:40], Image.open(f).convert("RGB")) for f in files]
ims = [(n, i.resize((int(i.width*sc), int(i.height*sc)), Image.LANCZOS)) for n,i in ims]
cols = min(4, len(ims)); rows = (len(ims)+cols-1)//cols
w, h = ims[0][1].size
S = Image.new("RGB", (cols*w, rows*(h+20)), "white"); d = ImageDraw.Draw(S)
for k,(n,i) in enumerate(ims):
    c, r = k%cols, k//cols
    S.paste(i, (c*w, r*(h+20)+20)); d.text((c*w+4, r*(h+20)+4), n, fill="black")
S.save(out)
