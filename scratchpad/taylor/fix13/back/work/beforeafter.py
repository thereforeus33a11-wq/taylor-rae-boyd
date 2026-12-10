import sys
from common import *
P=load(sys.argv[1]);N=load(sys.argv[2]); out=sys.argv[3]
d=np.abs(P-N).max(2)>6
n,lab,st,cen=cv2.connectedComponentsWithStats(cv2.dilate(d.astype(np.uint8),np.ones((9,9),np.uint8)))
tiles=[]
for i in range(1,n):
    x,y,w,h,a=st[i]
    if a<=30: continue
    cx,cy=x+w//2,y+h//2; s=max(w,h)+16; s=max(s,40)
    x0=max(cx-s//2,0);y0=max(cy-s//2,0);x1=min(x0+s,W);y1=min(y0+s,H)
    f=max(1,min(6,240//s))
    a_=cv2.resize(P[y0:y1,x0:x1],None,fx=f,fy=f,interpolation=cv2.INTER_NEAREST)
    b_=cv2.resize(N[y0:y1,x0:x1],None,fx=f,fy=f,interpolation=cv2.INTER_NEAREST)
    t=np.concatenate([a_,np.full((a_.shape[0],4,3),255.),b_],1)
    t=np.ascontiguousarray(cv2.copyMakeBorder(np.clip(t,0,255).astype(np.uint8),14,4,4,4,cv2.BORDER_CONSTANT,value=(255,255,255)))
    cv2.putText(t,f'{x0},{y0}',(2,11),cv2.FONT_HERSHEY_SIMPLEX,0.35,(0,0,0),1)
    tiles.append(t)
# pack rows
rows=[];row=[];wsum=0
for t in tiles:
    if wsum+t.shape[1]>1500 and row:
        rows.append(row);row=[];wsum=0
    row.append(t);wsum+=t.shape[1]
if row: rows.append(row)
R=[]
for r in rows:
    h=max(t.shape[0] for t in r)
    R.append(np.concatenate([cv2.copyMakeBorder(t,0,h-t.shape[0],0,0,cv2.BORDER_CONSTANT,value=(255,255,255)) for t in r],1))
wm=max(r.shape[1] for r in R)
R=[cv2.copyMakeBorder(r,0,0,0,wm-r.shape[1],cv2.BORDER_CONSTANT,value=(255,255,255)) for r in R]
save(np.concatenate(R,0),out)
print(len(tiles))
