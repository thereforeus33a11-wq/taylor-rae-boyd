import sys
from PIL import Image
f, x0,y0,x1,y1, scale, out = sys.argv[1], *map(int,sys.argv[2:6]), float(sys.argv[6]), sys.argv[7]
im=Image.open('/home/user/kyoko-agent/taylor/bare_v12/'+f+'.png')
c=im.crop((x0,y0,x1,y1))
c=c.resize((int((x1-x0)*scale),int((y1-y0)*scale)),Image.LANCZOS)
c.save(out)
