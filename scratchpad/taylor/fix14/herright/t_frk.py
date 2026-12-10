# check the freckle step: what changed, C/B identity on shared skin, face untouched, crops at 1x and 3x
import sys, json; sys.path.insert(0,'tools')
from lib14 import *
c0,b0,c1,b1,out=sys.argv[1:6]
C0=load(c0); B0=load(b0); C1=load(c1); B1=load(b1)
for nm,a,b in [('C',C0,C1),('B',B0,B1)]:
    ch=np.abs(a-b).max(-1)>0.5
    ys,xs=np.nonzero(ch)
    print(nm,'changed px',ch.sum(),'bbox x %d-%d y %d-%d'%(xs.min(),xs.max(),ys.min(),ys.max()) if ch.any() else '')
    n,lab,st,_=cv2.connectedComponentsWithStats(cv2.dilate(ch.astype(np.uint8),np.ones((15,15),np.uint8)),connectivity=8)
    for i in range(1,n): print('  region x %d-%d y %d-%d px %d'%(st[i,0],st[i,0]+st[i,2],st[i,1],st[i,1]+st[i,3],(ch&(lab==i)).sum()))
    face=ch[150:480,780:1020].sum(); print('  face box changed',face)
# shared skin identity where the tool changed either image
chg=(np.abs(C0-C1).max(-1)>0.5)|(np.abs(B0-B1).max(-1)>0.5)
shared_before=np.abs(C0-B0).max(-1)<1.0
d=np.abs(C1-B1).max(-1)
print('changed & shared before & now differ (>1):',(chg&shared_before&(d>1)).sum())
def z(I,x0,y0,x1,y1,s): t=I[y0:y1,x0:x1]; return np.repeat(np.repeat(t,s,0),s,1)
def panel(boxes,s,name):
    rows=[]
    for (x0,y0,x1,y1) in boxes:
        sep=np.full(((y1-y0)*s,6,3),255.0); sep[...,1]=0
        rows.append(np.concatenate([z(C0,x0,y0,x1,y1,s),sep,z(C1,x0,y0,x1,y1,s),sep,z(B0,x0,y0,x1,y1,s),sep,z(B1,x0,y0,x1,y1,s)],1))
    Wm=max(r.shape[1] for r in rows)
    rows=[np.pad(r,((0,6),(0,Wm-r.shape[1]),(0,0)),constant_values=255) for r in rows]
    save(np.concatenate(rows,0),out+'/'+name)
panel([(625,990,860,1320)],1,'frk_butt_1x.png')
panel([(630,1080,745,1200)],3,'frk_butt_3x_a.png')
panel([(630,1190,745,1310)],3,'frk_butt_3x_b.png')
panel([(630,990,745,1090)],3,'frk_butt_3x_c.png')
panel([(690,430,830,640)],1,'frk_sh_1x.png')
panel([(700,440,800,540)],3,'frk_sh_3x_a.png')
panel([(700,530,800,630)],3,'frk_sh_3x_b.png')
panel([(780,1080,900,1200)],3,'frk_hip_3x.png')
