"""python normstrip.py out f0 f1 ... fy0 fy1 H  -> each view's figure normalised to top..sole, rows fy0..fy1 side by side with 0.01 lines."""
import sys, numpy as np
from PIL import Image, ImageDraw
args=sys.argv[1:]; out=args[0]; fy0,fy1,H=float(args[-3]),float(args[-2]),int(args[-1]); files=args[1:-3]
def measure(x):
    bg=np.median(x[5:40,5:40].reshape(-1,3),0)
    m=np.abs(x-bg).sum(2)>45; rows=m.sum(1)
    top=int(np.where(rows>150)[0][0]); sole=int(np.where(rows>0)[0][-1])
    cols=np.where(m.any(0))[0]
    return top,sole
tiles=[]
for f in files:
    im=Image.open(f).convert('RGB'); x=np.asarray(im).astype(int); t,s=measure(x); h=s-t
    sc=H/h; y0=t+fy0*h; y1=t+fy1*h
    cr=im.crop((0,int(y0),im.width,int(y1)))
    cr=cr.resize((int(im.width*sc),int((int(y1)-int(y0))*sc)),Image.LANCZOS)
    # trim width to figure
    a=np.asarray(cr).astype(int); bg=np.median(a[:, :20].reshape(-1,3),0); mm=np.abs(a-bg).sum(2)>45
    cols=np.where(mm.any(0))[0]
    if len(cols): cr=cr.crop((max(0,cols[0]-20),0,min(cr.width,cols[-1]+20),cr.height))
    tiles.append(cr)
W=sum(t.width for t in tiles)+10*len(tiles); Ht=max(t.height for t in tiles)
o=Image.new('RGB',(W+60,Ht),(202,202,202)); d=ImageDraw.Draw(o); x=60
for t in tiles: o.paste(t,(x,0)); x+=t.width+10
k=0
fy=np.ceil(fy0*100)/100
while fy<=fy1:
    y=(fy-fy0)*H
    d.line([(0,y),(W+60,y)],fill=(255,0,255) if round(fy*100)%5==0 else (90,90,255),width=1)
    d.text((2,y-10),'%.2f'%fy,fill=(0,0,0)); fy+=0.01
o.save(out); print(o.size)
