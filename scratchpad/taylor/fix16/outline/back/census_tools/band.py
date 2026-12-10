import sys
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/back/census_tools')
import numpy as np
from profile import *
from scipy.ndimage import gaussian_filter1d, median_filter
v=sys.argv[1]
a=load(v); m,lab,specks=figmask(a)
luma=a@[0.299,0.587,0.114]
R,G,Bc=a[...,0],a[...,1],a[...,2]
cs=measure.find_contours(m.astype(float),0.5); c=max(cs,key=len)
d=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))]
s=np.arange(0,d[-1],1.0)
cy=np.interp(s,d,c[:,0]); cx=np.interp(s,d,c[:,1])
sy=gaussian_filter1d(cy,5,mode='wrap'); sx=gaussian_filter1d(cx,5,mode='wrap')
ty=np.gradient(sy); tx=np.gradient(sx); n=np.hypot(ty,tx)+1e-9; ty/=n; tx/=n
ny,nx=tx,-ty
test=m[np.clip((sy+3*ny).astype(int),0,m.shape[0]-1),np.clip((sx+3*nx).astype(int),0,m.shape[1]-1)].mean()
if test>0.5: ny,nx=-ny,-nx
ts=np.arange(-22,3.01,0.25)
Y=sy[:,None]+ts*ny[:,None]; X=sx[:,None]+ts*nx[:,None]
Lp=map_coordinates(luma,[Y,X],order=1); Rp=map_coordinates(R,[Y,X],order=1); Bp=map_coordinates(Bc,[Y,X],order=1)
blu=(Bp-Rp)  # band: positive; skin: strongly negative
W=np.full(len(s),np.nan); BI=np.full(len(s),np.nan); BO=np.full(len(s),np.nan)
for i in range(len(s)):
    p=Lp[i][::-1]; b=blu[i][::-1]; t=ts[::-1]
    j=0
    while j<len(p) and p[j]>150: j+=1
    if j>=len(p): continue
    j0=j
    cov=0
    while j<len(p) and p[j]<150: cov+=np.clip((190-p[j])/165,0,1); j+=1
    W[i]=cov*0.25
    BO[i]=t[j0]
    # band: from j, run while blu>-5
    k=j
    while k<len(p) and b[k]>-8: k+=1
    if k-j>=2: BI[i]=t[j]-t[min(k,len(t)-1)]   # band width
np.save('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/outline/back/census_tools/band_%s.npy'%v,np.c_[cx,cy,W,BI,BO])
def runs(mask,minlen):
    idx=np.nonzero(mask)[0]
    if len(idx)==0: return []
    rr=np.split(idx,np.nonzero(np.diff(idx)>4)[0]+1)
    return [r for r in rr if len(r)>=minlen]
# band jaggedness: residual from smooth
ok=~np.isnan(BI)
BIf=np.where(ok,BI,0)
sm=median_filter(BIf,size=25,mode='wrap')
res=np.where(ok,BI-sm,0)
print(v,'band width median (where present)',np.nanmedian(BI))
for r in runs(ok&(np.abs(res)>1.6),2):
    print(v,'BANDJAG x%d-%d y%d-%d'%(cx[r].min(),cx[r].max(),cy[r].min(),cy[r].max()),'res %.1f'%res[r][np.argmax(np.abs(res[r]))],'bw %.1f med %.1f'%(np.nanmean(BI[r]),np.mean(sm[r])))
# ink width residual
okw=~np.isnan(W)
Ws=gaussian_filter1d(np.where(okw,W,np.nanmedian(W)),8,mode='wrap')
resw=np.where(okw,W-Ws,0)
for r in runs(okw&(np.abs(resw)>0.9),2):
    print(v,'INKJUMP x%d-%d y%d-%d'%(cx[r].min(),cx[r].max(),cy[r].min(),cy[r].max()),'res %.1f'%resw[r][np.argmax(np.abs(resw[r]))],'w %.1f'%np.nanmean(W[r]))
# contour wobble: raw contour vs smoothed sigma 3 and sigma 12 difference (mid-frequency)
s3y=gaussian_filter1d(cy,2,mode='wrap'); s3x=gaussian_filter1d(cx,2,mode='wrap')
s12y=gaussian_filter1d(cy,12,mode='wrap'); s12x=gaussian_filter1d(cx,12,mode='wrap')
dev=(s3y-s12y)*ny+(s3x-s12x)*nx
for r in runs(np.abs(dev)>1.2,3):
    print(v,'WOBBLE x%d-%d y%d-%d'%(cx[r].min(),cx[r].max(),cy[r].min(),cy[r].max()),'dev %.1f'%dev[r][np.argmax(np.abs(dev[r]))])
