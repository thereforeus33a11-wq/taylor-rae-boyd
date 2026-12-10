import sys
from PIL import Image
# usage: crop.py src x0 y0 x1 y1 scale out
src,x0,y0,x1,y1,s,out=sys.argv[1:8]
im=Image.open(src).convert('RGB')
c=im.crop((int(x0),int(y0),int(x1),int(y1)))
s=float(s)
c=c.resize((int(c.width*s),int(c.height*s)),Image.LANCZOS if s<1 else Image.NEAREST)
c.save(out)
print(c.size)
