# view.py SRC OUT [x0 y0 x1 y1] [--max N] [--grid STEP]
import sys
from PIL import Image, ImageDraw, ImageFont
args=sys.argv[1:]
mx=1400; grid=0
if '--max' in args:
    i=args.index('--max'); mx=int(args[i+1]); del args[i:i+2]
if '--grid' in args:
    i=args.index('--grid'); grid=int(args[i+1]); del args[i:i+2]
src,out=args[0],args[1]
im=Image.open(src).convert('RGB')
if len(args)>=6:
    x0,y0,x1,y1=map(int,args[2:6]); im=im.crop((x0,y0,x1,y1))
else:
    x0=y0=0
w,h=im.size
s=min(1.0,mx/max(w,h)) if mx>0 else 1.0
if '--up' in sys.argv: s=mx/max(w,h)
im2=im.resize((max(1,int(w*s)),max(1,int(h*s))),Image.LANCZOS)
if grid:
    d=ImageDraw.Draw(im2)
    import math
    for gy in range((y0//grid+1)*grid, y0+h, grid):
        yy=int((gy-y0)*s); d.line([(0,yy),(im2.width,yy)],fill=(255,0,255) if gy%(grid*5)==0 else (0,200,255),width=1)
        d.text((2,yy+1),str(gy),fill=(255,0,0))
    for gx in range((x0//grid+1)*grid, x0+w, grid):
        xx=int((gx-x0)*s); d.line([(xx,0),(xx,im2.height)],fill=(255,0,255) if gx%(grid*5)==0 else (0,200,255),width=1)
        d.text((xx+1,2),str(gx),fill=(255,0,0))
im2.save(out)
print(out, im2.size, 'scale', round(s,4))
