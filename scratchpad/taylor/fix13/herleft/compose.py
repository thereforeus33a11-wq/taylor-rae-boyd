import sys; sys.path.insert(0,'tools')
from lib import *
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
Lr=np.array(Image.open('/home/user/kyoko-agent/taylor/bare_v12/herleft_clothes_layer.png')).astype(np.float32)
G=Lr[...,:3].copy(); A=Lr[...,3]/255.
# (a) shirt: cut the stray corner below the hem (body outline + skin specks that rode along in the layer)
hem=lambda x: np.interp(x,[648,655,662,672,690],[616.0,615.0,613.0,610.5,610.5])
A[(yy>hem(xx)+0.5)&(xx>=648)&(xx<=676)&(yy<=632)]=0
# (b) glove: drop the detached alpha sliver left of the cuff corner
A[1094:1110,849:858]=0
# (c) flip-flop footbeds: de-stair the top edge by shifting each column onto a smooth fitted curve
ffm=mask('ff')>0.5
def destair(xr, ylo, yhi, deg, need_bottom):
    xs=[];ts=[]
    for x in xr:
        r=np.nonzero(ffm[ylo:yhi,x])[0]
        if not len(r): continue
        seg=np.split(r,np.nonzero(np.diff(r)>1)[0]+1)
        s_=seg[-1] if need_bottom else seg[0]
        if need_bottom and s_[-1]+ylo<need_bottom: continue
        xs.append(x); ts.append(ylo+s_[0])
    xs=np.array(xs); ts=np.array(ts,np.float32)
    co=np.polyfit(xs,ts,deg); tf=np.polyval(co,xs)
    for it in range(3):   # robust refit without outlier columns (toe gaps, strap joins)
        ok=np.abs(tf-ts)<3.5
        co=np.polyfit(xs[ok],ts[ok],deg); tf=np.polyval(co,xs)
    keep=np.abs(tf-ts)<3.5
    xs,ts,tf=xs[keep],ts[keep],tf[keep]
    for x,t,f in zip(xs,ts,tf):
        sh=f-t
        if abs(sh)<0.15: continue
        r0,r1=int(t)-4,int(t)+9
        ys=np.arange(r0,r1,dtype=np.float32); src=ys-sh
        i0=np.floor(src).astype(int); fr=(src-i0)[:,None]
        Gc=G[:,x].copy(); Ac=A[:,x].copy()
        G[r0:r1,x]=Gc[i0]*(1-fr)+Gc[i0+1]*fr
        A[r0:r1,x]=Ac[i0]*(1-fr[:,0])+Ac[i0+1]*fr[:,0]
    print('destair',xr[0],xr[-1],'max shift',float(np.abs(tf-ts).max()))
# (toe area left as drawn: the toes rest on the footbed, so its top edge is not one smooth curve)
# destair dropped (v13 sweep 2): v12 footbed edge is smoother than the shifted one
#destair(list(range(852,949)),2340,2400,2,2385)
#destair(list(range(662,727)),2300,2345,2,0)
# (d) flip-flops: Rc already carries the v12 flip-flop drawing exactly (plus the new sole band);
#     compositing the layer again only added dark partial-alpha fringe specks, so use Rc there
A[2255:,:]=0
np.save('w/garmA.npy',A.astype(np.float16)); np.save('w/garmG.npy',G.astype(np.float16))
R=load('w/Rc.png')
out=R*(1-A[...,None])+G*A[...,None]
save(out,'w/Cc0.png')
