import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v5/fix/legs')
from common import *
# line-weight compensation after the vertical compression: vertical colour erosion (darkest-wins) of
# near-horizontal edges, weighted by how much the compression thinned a line of that orientation.
inp,outn = sys.argv[1], sys.argv[2]
GROW=float(sys.argv[3]) if len(sys.argv)>3 else 0.75   # px per side for a horizontal line
src=load(W+inp); out=src.copy(); H,Wd=src.shape[:2]
cfg={'L':(540,800,2250.0,0.6224),'R':(800,1160,2265.0,0.6221)}
def ss(u): u=np.clip(u,0,1); return u*u*(3-2*u)
for k,(x0,x1,y0,s1) in cfg.items():
    ya,yb=int(y0)-4,2422
    reg=src[ya:yb,x0:x1].astype(np.float32); h,w=reg.shape[:2]
    up=cv2.resize(reg,(w,h*4),interpolation=cv2.INTER_LINEAR)
    Lu=up.mean(-1)
    g=int(round(GROW*4))
    best=up.copy(); bestL=Lu.copy()
    upp=np.pad(up,((g,g),(0,0),(0,0)),mode='edge'); Lp=np.pad(Lu,((g,g),(0,0)),mode='edge')
    for d in range(-g,g+1):
        if d==0: continue
        sh=upp[g-d:g-d+up.shape[0]]; shL=Lp[g-d:g-d+up.shape[0]]
        m=shL<bestL
        best[m]=sh[m]; bestL[m]=shL[m]
    ero=best.reshape(h,4,w,3).mean(1)
    Ls=cv2.GaussianBlur(reg.mean(-1),(0,0),1.2)
    gy=cv2.Sobel(Ls,cv2.CV_32F,0,1,ksize=3); gx=cv2.Sobel(Ls,cv2.CV_32F,1,0,ksize=3)
    t=np.abs(gx)/(np.abs(gy)+1e-3)
    wt=np.clip((np.sqrt(1+t*t)-np.sqrt(s1*s1+t*t))/(1-s1),0,1)
    yy=np.arange(ya,yb)[:,None]
    ramp=ss((yy-y0)/25.0)
    a=(wt*ramp)[...,None]
    res=reg*(1-a)+ero*a
    # only darken (never lighten)
    res=np.where(res.mean(-1,keepdims=True)<reg.mean(-1,keepdims=True),res,reg)
    fg=cv2.dilate((np.abs(reg-202).max(-1)>8).astype(np.uint8),np.ones((5,5),np.uint8))>0
    res=np.where(fg[...,None],res,reg)
    out[ya:yb,x0:x1]=res
save(out,W+outn)
d=(np.round(out)!=np.round(src)).any(-1); print('changed',d.sum())
