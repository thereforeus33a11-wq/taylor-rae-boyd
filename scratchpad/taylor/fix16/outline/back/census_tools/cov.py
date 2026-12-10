import sys
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/back/census_tools')
import numpy as np
from profile import *
for v in ['bare','clothed']:
    a=load(v); m,lab,specks=figmask(a)
    luma=a@[0.299,0.587,0.114]
    cs=measure.find_contours(m.astype(float),0.5); c=max(cs,key=len)
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))]
    s=np.arange(0,d[-1],1.0)
    cy=np.interp(s,d,c[:,0]); cx=np.interp(s,d,c[:,1])
    sy=gaussian_filter1d(cy,4,mode='wrap'); sx=gaussian_filter1d(cx,4,mode='wrap')
    ty=np.gradient(sy); tx=np.gradient(sx); n=np.hypot(ty,tx)+1e-9; ty/=n; tx/=n
    ny,nx=tx,-ty
    test=m[np.clip((sy+3*ny).astype(int),0,m.shape[0]-1),np.clip((sx+3*nx).astype(int),0,m.shape[1]-1)].mean()
    if test>0.5: ny,nx=-ny,-nx
    ts=np.arange(-12,3.01,0.25)
    Y=sy[:,None]+ts*ny[:,None]; X=sx[:,None]+ts*nx[:,None]
    Lp=map_coordinates(luma,[Y,X],order=1,mode='nearest')
    cov=np.clip((190-Lp)/(190-25),0,1)
    # only the first dark run from outside: from t=3 inward until luma > 150 after having been dark
    W=[]
    for i in range(len(s)):
        p=Lp[i][::-1]; cv=cov[i][::-1]
        k=0; tot=0; seen=False
        for j in range(len(p)):
            if p[j]<150: seen=True; tot+=cv[j]
            elif seen: break
        W.append(tot*0.25)
    W=np.array(W)
    np.save('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/back/census_tools/cov_%s.npy'%v,np.c_[cx,cy,W,nx,ny])
    # regions
    def sel(x0,x1,y0,y1,side):
        k=(cx>=x0)&(cx<x1)&(cy>=y0)&(cy<y1)
        if side=='L': k&=nx<-0.5
        if side=='R': k&=nx>0.5
        return W[k]
    for name,box in [('legs',(0,1664,1320,2250)),('arms',(0,1664,600,1060)),('thigh/hip',(0,1664,1000,1320)),('shoulder',(0,1664,440,600))]:
        for side in 'LR':
            w=sel(*box,side)
            if len(w): print(v,name,side,'n',len(w),'ink width med %.2f p10 %.2f p90 %.2f sd %.2f'%(np.median(w),np.percentile(w,10),np.percentile(w,90),np.std(w)))
