import sys
from PIL import Image, ImageDraw
# pair.py out x0 y0 x1 y1 scale img1 img2 ... (side by side with grid labels)
out=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2:6]); sc=float(sys.argv[6]); srcs=sys.argv[7:]
step=int(sys.argv[0+0] and 0) if False else None
ims=[]
for s in srcs:
    im=Image.open(s).convert('RGB').crop((x0,y0,x1,y1)); im=im.resize((int((x1-x0)*sc),int((y1-y0)*sc)),Image.NEAREST if sc>=2 else Image.LANCZOS); ims.append(im)
W=sum(i.width for i in ims)+10*(len(ims)-1); H=ims[0].height+16
P=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(P); x=0
for s,i in zip(srcs,ims):
    P.paste(i,(x,16)); d.text((x+2,2),s.split('/')[-1]+f' [{x0},{y0},{x1},{y1}]',fill='black'); x+=i.width+10
P.save(out)
