import sys
from PIL import Image
# usage: crop.py img out x0 y0 x1 y1 (display coords, 2000-high) scale
img,out=sys.argv[1],sys.argv[2]
x0,y0,x1,y1=map(float,sys.argv[3:7]); s=float(sys.argv[7]) if len(sys.argv)>7 else 2
im=Image.open(img).convert('RGB')
f=im.size[1]/2000.0
box=tuple(int(v*f) for v in (x0,y0,x1,y1))
c=im.crop(box)
c=c.resize((int(c.size[0]*s),int(c.size[1]*s)),Image.LANCZOS)
c.save(out); print(box,c.size)
