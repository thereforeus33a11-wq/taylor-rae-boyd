"""per review item: v14a | v14 final crop at the item's box (+pad), labelled; packed in pages"""
from common import *
import sys
HL=FX+'herleft/'; HR=FX+'herright/'
OLD={('HL','c'):HL+'w/pre_c.png',('HL','b'):HL+'w/pre_b.png',('HR','c'):HR+'clothed_v14a.png',('HR','b'):HR+'bare_v14a.png'}
NEW={('HL','c'):HL+'clothed_v14.png',('HL','b'):HL+'bare_v14.png',('HR','c'):HR+'clothed_v14.png',('HR','b'):HR+'bare_v14.png'}
I=[l.split() for l in open(sys.argv[1]).read().strip().splitlines()]
cache={}
def get(p):
    if p not in cache: cache[p]=load(p).astype(np.uint8)
    return cache[p]
tiles=[]
for it in I:
    iid,v,k=it[0],it[1],it[2]; x0,y0,x1,y1=[int(t) for t in it[3].split(',')]
    pad=10; x0-=pad;y0-=pad;x1+=pad;y1+=pad
    s=3 if max(x1-x0,y1-y0)<=110 else 2 if max(x1-x0,y1-y0)<=200 else 1
    a=get(OLD[(v,k)])[y0:y1,x0:x1]; b=get(NEW[(v,k)])[y0:y1,x0:x1]
    a=cv2.resize(a,None,fx=s,fy=s,interpolation=cv2.INTER_NEAREST); b=cv2.resize(b,None,fx=s,fy=s,interpolation=cv2.INTER_NEAREST)
    t=np.full((a.shape[0]+16,a.shape[1]*2+4,3),255,np.uint8); t[16:,:a.shape[1]]=a; t[16:,a.shape[1]+4:]=b
    cv2.putText(t,f"{iid} {v}{k} x{s}",(2,12),cv2.FONT_HERSHEY_PLAIN,0.9,(255,0,255),1)
    tiles.append(t)
maxw,maxh=1500,1400
pages=[];canvas=np.full((maxh,maxw,3),230,np.uint8);x=y=rowh=0
for t in tiles:
    th,tw=t.shape[:2]
    if x+tw>maxw: x=0;y+=rowh+4;rowh=0
    if y+th>maxh: pages.append(canvas);canvas=np.full((maxh,maxw,3),230,np.uint8);x=y=rowh=0
    canvas[y:y+th,x:x+tw]=t;x+=tw+4;rowh=max(rowh,th)
pages.append(canvas)
for i,p in enumerate(pages):
    ys=np.nonzero((p!=230).any(-1).any(-1))[0]; p=p[:ys.max()+1]
    Image.fromarray(p).save(sys.argv[2]+f'_{i}.png')
print(len(pages))
