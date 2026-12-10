import sys
from PIL import Image
# usage: crop.py src out scale x0 y0 x1 y1 (display coords) up
src,out,s,x0,y0,x1,y1,up=sys.argv[1:9]
s=float(s);up=float(up)
im=Image.open(src).convert('RGB')
box=tuple(int(float(v)*s) for v in (x0,y0,x1,y1))
c=im.crop(box)
c=c.resize((int(c.width*up),int(c.height*up)),Image.LANCZOS)
c.save(out)
