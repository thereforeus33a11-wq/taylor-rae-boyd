import sys
from PIL import Image
im=Image.open('/home/user/kyoko-agent/taylor/bare_v12/back_bare.png')
x0,y0,x1,y1=map(int,sys.argv[1:5]); s=float(sys.argv[5]); out=sys.argv[6]
c=im.crop((x0,y0,x1,y1)); c=c.resize((int((x1-x0)*s),int((y1-y0)*s)),Image.NEAREST if s>=3 else Image.LANCZOS); c.save(out)
