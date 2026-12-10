import numpy as np, json, sys
from PIL import Image
from scipy.ndimage import map_coordinates
from scipy.interpolate import splprep, splev
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
H=T+'/fix16/defs/herright'
kind=sys.argv[1] if len(sys.argv)>1 else 'bare'
a14=np.asarray(Image.open(T+f'/fix14/herright/{kind}_v14.png').convert('RGB')).astype(float)
a16=np.asarray(Image.open(H+f'/{kind}_v16defs.png').convert('RGB')).astype(float)
L=lambda a:0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2]
l14=L(a14); l16=L(a16)
def prof(pts,img_a,img_b,half=3.0,n=200):
    pts=np.array(pts,float)
    k=min(3,len(pts)-1)
    tck,u=splprep([pts[:,0],pts[:,1]],s=0,k=k)
    uu=np.linspace(0,1,n); x,y=splev(uu,tck); dx,dy=splev(uu,tck,der=1)
    nrm=np.hypot(dx,dy); nx,ny=-dy/nrm,dx/nrm
    seg=np.hypot(np.diff(x),np.diff(y)); s=np.concatenate([[0],np.cumsum(seg)])
    ts=np.arange(-half,half+0.001,0.25)
    covs=[];mins=[]
    for i in range(n):
        X=x[i]+nx[i]*ts; Y=y[i]+ny[i]*ts
        A=map_coordinates(img_a,[Y,X],order=1); B=map_coordinates(img_b,[Y,X],order=1)
        c=np.clip((A-B)/np.maximum(A-8.6,1),0,1).sum()*0.25
        covs.append(c); mins.append(B.min())
    return s,np.array(covs),np.array(mins)
if __name__=='__main__':
    d=json.load(open(H+f'/{kind}_strokes.json'))['items']
    for it in d:
        if it['type']!='line': continue
        s,c,m=prof(it['points'],l14,l16)
        i=c.argmax()
        # taper: distance from each end to reach 80% of peak
        thr=0.8*c.max(); idx=np.where(c>=thr)[0]
        print('%-22s len %5.1f peakcov %.2f at %.2f  minL %.0f  80%%-from-start %.1f from-end %.1f'%(it['name'],s[-1],c.max(),s[i]/s[-1],m.min(),s[idx[0]],s[-1]-s[idx[-1]]))
    # v14 existing lines (sample along v14 vs a flat-skin estimate is not possible; measure v14 as darkness vs local median)
