import sys
from PIL import Image, ImageDraw
# usage: crop.py src x0 y0 x1 y1 scale out [bx0 by0 bx1 by1]
src=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2:6]); s=float(sys.argv[6]); out=sys.argv[7]
im=Image.open(src).convert('RGB')
c=im.crop((x0,y0,x1,y1))
c=c.resize((int((x1-x0)*s),int((y1-y0)*s)),Image.LANCZOS)
if len(sys.argv)>8:
    bx0,by0,bx1,by1=map(int,sys.argv[8:12])
    d=ImageDraw.Draw(c)
    d.rectangle(((bx0-x0)*s,(by0-y0)*s,(bx1-x0)*s,(by1-y0)*s),outline=(0,255,0),width=2)
c.save(out)
print(c.size)
