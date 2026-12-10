import sys
from PIL import Image
# usage: crop.py src out x0 y0 x1 y1 scale
src,out=sys.argv[1],sys.argv[2]
x0,y0,x1,y1=map(int,sys.argv[3:7]); s=float(sys.argv[7])
im=Image.open(src).convert('RGB')
c=im.crop((x0,y0,x1,y1))
c=c.resize((int(c.width*s),int(c.height*s)),Image.LANCZOS)
c.save(out)
print(im.size, c.size)
