import sys
from PIL import Image
f,x0,y0,x1,y1,s,out=sys.argv[1:8]
x0,y0,x1,y1=map(int,(x0,y0,x1,y1)); s=float(s)
im=Image.open(f).crop((x0,y0,x1,y1))
im=im.resize((int((x1-x0)*s),int((y1-y0)*s)),Image.LANCZOS if s<2 else Image.NEAREST)
im.save(out)
