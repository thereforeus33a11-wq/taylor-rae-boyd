import sys
from PIL import Image
# usage: crop.py src x0 y0 x1 y1 scale out [src2 ...side by side]
args=sys.argv[1:]
out=args[-1]; scale=float(args[-2])
x0,y0,x1,y1=map(int,args[-6:-2])
srcs=args[:-6]
ims=[]
for s in srcs:
    im=Image.open(s).convert('RGB').crop((x0,y0,x1,y1))
    im=im.resize((int((x1-x0)*scale),int((y1-y0)*scale)),Image.LANCZOS)
    ims.append(im)
W=sum(i.width for i in ims)+10*(len(ims)-1); H=ims[0].height
c=Image.new('RGB',(W,H),(255,0,255)); x=0
for i in ims: c.paste(i,(x,0)); x+=i.width+10
c.save(out); print(out,c.size)
