# python mont.py out x0 y0 x1 y1 scale img... (labels = basename)
import sys,os
from PIL import Image, ImageDraw
out=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2:6]); sc=float(sys.argv[6]); fs=sys.argv[7:]
ts=[]
for f in fs:
    im=Image.open(f).convert('RGB').crop((x0,y0,x1,y1)); im=im.resize((int(im.width*sc),int(im.height*sc)),Image.LANCZOS)
    P=Image.new('RGB',(im.width,im.height+14),'white'); P.paste(im,(0,14)); ImageDraw.Draw(P).text((2,1),os.path.basename(f)[:40],fill='black'); ts.append(P)
W=sum(t.width for t in ts)+6*len(ts); C=Image.new('RGB',(W,ts[0].height),'white'); x=0
for t in ts: C.paste(t,(x,0)); x+=t.width+6
C.save(out)
