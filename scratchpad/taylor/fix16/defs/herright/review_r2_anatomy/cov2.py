import numpy as np, json, sys
sys.path.insert(0,'.')
from cov import *
from scipy.ndimage import map_coordinates
def prof_abs(pts,img,half=4.0,n=200,refine=True):
    pts=np.array(pts,float); k=min(3,len(pts)-1)
    tck,u=splprep([pts[:,0],pts[:,1]],s=0,k=k)
    uu=np.linspace(0,1,n); x,y=splev(uu,tck); dx,dy=splev(uu,tck,der=1)
    nrm=np.hypot(dx,dy); nx,ny=-dy/nrm,dx/nrm
    seg=np.hypot(np.diff(x),np.diff(y)); s=np.concatenate([[0],np.cumsum(seg)])
    covs=[];mins=[]
    for i in range(n):
        # recentre on darkest within ±3
        ts=np.arange(-3,3.01,0.25)
        P=map_coordinates(img,[y[i]+ny[i]*ts,x[i]+nx[i]*ts],order=1)
        c0=ts[P.argmin()] if refine else 0
        ts=np.arange(-half,half+0.001,0.25)+c0
        P=map_coordinates(img,[y[i]+ny[i]*ts,x[i]+nx[i]*ts],order=1)
        bg=np.linspace(P[:3].mean(),P[-3:].mean(),len(P))
        c=np.clip((bg-P)/np.maximum(bg-8.6,1),0,1).sum()*0.25
        covs.append(c); mins.append(P.min())
    return s,np.array(covs),np.array(mins)
V14={'serratus':[(868,691),(886,712),(905,734)],'oblique':[(934,872),(940,920),(948,980),(956,1040),(957,1060)],
'elbow':[(734,785),(736,800),(738,817)],'hipV':[(957,1020),(962,1070),(968,1120),(975,1150),(982,1168)],
'malleolus':[(745,2232),(748,2260),(752,2296)]}
for k,p in V14.items():
    s,c,m=prof_abs(p,l14); print('v14 %-12s len %5.1f peakcov %.2f p75 %.2f minL %.0f'%(k,s[-1],c.max(),np.percentile(c,75),m.min()))
d=json.load(open(H+f'/{kind}_strokes.json'))['items']
for it in d:
    if it['type']!='line': continue
    s,c,m=prof_abs(it['points'],l16,refine=False); s4,c4,m4=prof_abs(it['points'],l14,refine=False)
    print('new %-22s total peakcov %.2f p75 %.2f (v14 there peak %.2f) minL %.0f'%(it['name'],c.max(),np.percentile(c,75),c4.max(),m.min()))
