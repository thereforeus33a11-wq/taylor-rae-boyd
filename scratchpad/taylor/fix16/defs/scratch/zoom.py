import sys
from PIL import Image
# zoom.py in.png x0 y0 x1 y1 scale out.png [nearest|lanczos]
a=sys.argv
im=Image.open(a[1]).convert('RGB')
x0,y0,x1,y1,s=map(int,a[2:7])
c=im.crop((x0,y0,x1,y1))
m=Image.NEAREST if (len(a)<9 or a[8]=='nearest') else Image.LANCZOS
c.resize((c.width*s,c.height*s),m).save(a[7])
