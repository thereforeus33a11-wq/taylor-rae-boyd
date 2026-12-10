import sys; sys.path.insert(0,'tools')
from restore import *
C=load('w/s4c_C.png'); B=load('w/s4e_B.png'); M13=load('w/mL13c.png')
# 1. sleeve fold line gap (clothed): her-left's continuous line
w=np.zeros((H,W),np.float32); w[464:482,752:778]=1; w=cv2.GaussianBlur(w,(0,0),1.0)
C=C*(1-w[...,None])+M13*w[...,None]
# 2. underbust crease specks (both)
def despk(img,box,thr=18):
    x0,y0,x1,y1=box; L=lum(img)
    med=cv2.medianBlur(np.clip(img,0,255).astype(np.uint8),7).astype(np.float32); Lm=lum(med)
    m=np.zeros((H,W),bool); m[y0:y1,x0:x1]=(Lm-L)[y0:y1,x0:x1]>thr
    n,lab,st,_=cv2.connectedComponentsWithStats(m.astype(np.uint8),8)
    sm=np.isin(lab,[i for i in range(1,n) if st[i,4]<=30])
    sm=cv2.dilate(sm.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)
    ww=np.maximum(cv2.GaussianBlur(sm.astype(np.float32),(0,0),0.6),sm)[...,None]
    return img*(1-ww)+med*ww, sm.sum()
C,n1=despk(C,(962,630,992,650)); B,n2=despk(B,(962,630,992,650)); print('crease specks',n1,n2)
# 3. V-neck: the bare chest contour is redrawn on the clothed outline's centreline (it sat 1-1.5 px lower,
#    so the clothed neckline showed skin outside the bare body); one crisp stroke, bare rim/skin shifted to abut
import reink as RK
g=[(874,489.5),(880,494.5),(886,499.5),(892,504),(898,508),(904,511.5),(910,515),(916,519),(922,522),(928,525),(934,527.5),(940,530)]
c,n,cen,wid,ok,ts,Lp=RK.measure(C,g,R=4,thr=110)
cl=c+n*cen[:,None]
cb,nb,cenb,_,_,_,_=RK.measure(B,g,R=4,thr=110)
bl=cb+nb*cenb[:,None]
ctrl=[tuple(cl[i]) for i in range(0,len(cl)) if cl[i][0]<=906][::5]+[tuple(bl[i]) for i in range(len(bl)) if bl[i][0]>=918][::5]
B=RK.reink(B,ctrl,R=4,thr=110,fixed_offset=0,csig=2.0,width=[2.0,2.6,2.8,2.6,2.2,2.0],out='bg',K=5,endfade=8,inner_pt=(905,535),rimw=3.2,bandw=8.0,RIM=(252,238,232))
save(C,'w/s4f_C.png'); save(B,'w/s4f_B.png')
