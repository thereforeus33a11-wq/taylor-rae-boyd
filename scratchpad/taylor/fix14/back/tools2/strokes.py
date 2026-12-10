# vector stroke rendering with AA (supersampled), tapered widths and an optional rim band on one side
import numpy as np, cv2
W,H=1664,2496
def catmull(pts, n=16):
    P=np.array(pts,np.float64)
    if len(P)==2:
        t=np.linspace(0,1,n+1)[:,None]; return P[0]*(1-t)+P[1]*t
    P=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); out=[]
    for i in range(1,len(P)-2):
        p0,p1,p2,p3=P[i-1],P[i],P[i+1],P[i+2]
        for t in np.linspace(0,1,n,endpoint=False):
            t2,t3=t*t,t*t*t
            out.append(0.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t2+(-p0+3*p1-3*p2+p3)*t3))
    out.append(P[-2]); return np.array(out)
def arclen(path):
    s=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(path,axis=0).T))]); return s
def nearest(px, py, path):
    """signed distance (+ = right-hand side of travel in image coords) and arc length of the nearest point"""
    A=path[:-1]; Bp=path[1:]; AB=Bp-A; L2=np.maximum((AB**2).sum(1),1e-12)
    s=arclen(path)
    best=np.full(px.shape,np.inf); sd=np.zeros(px.shape); al=np.zeros(px.shape)
    for i in range(0,len(A),64):
        a=A[i:i+64]; ab=AB[i:i+64]; l2=L2[i:i+64]
        dx=px[...,None]-a[:,0]; dy=py[...,None]-a[:,1]
        t=np.clip((dx*ab[:,0]+dy*ab[:,1])/l2,0,1)
        qx=a[:,0]+t*ab[:,0]; qy=a[:,1]+t*ab[:,1]
        ex=px[...,None]-qx; ey=py[...,None]-qy; d=np.sqrt(ex*ex+ey*ey)
        k=d.argmin(-1); dm=np.take_along_axis(d,k[...,None],-1)[...,0]
        better=dm<best
        cr=ab[:,0][k]*np.take_along_axis(ey,k[...,None],-1)[...,0]-ab[:,1][k]*np.take_along_axis(ex,k[...,None],-1)[...,0]
        sgn=np.sign(cr); sgn[sgn==0]=1
        tk=np.take_along_axis(t,k[...,None],-1)[...,0]
        arc=s[i+k]+tk*np.sqrt(l2[k])
        best=np.where(better,dm,best); sd=np.where(better,dm*sgn,sd); al=np.where(better,arc,al)
    return sd,al,s[-1]
def render(img, path, width, band=None, band_side=-1, band_cols=None, fill_neg=None, fill_pos=None,
           ink=(20,11,14), ss=4, R=None, mask=None, cap_round=True):
    """width(u), band(u): callables of u = arc fraction 0..1 ; fill_neg/fill_pos: (H,W,3) arrays used as the
    colour on each side ; band on side band_side (-1 = left-hand / negative). Returns new image and the touched mask."""
    out=img.copy()
    wmax=max(width(np.linspace(0,1,50)).max(),0.5); bmax=0 if band is None else band(np.linspace(0,1,50)).max()
    R=R or (wmax/2+bmax+2.5)
    x0=int(max(path[:,0].min()-R-2,0)); x1=int(min(path[:,0].max()+R+3,W)); y0=int(max(path[:,1].min()-R-2,0)); y1=int(min(path[:,1].max()+R+3,H))
    yy,xx=np.mgrid[y0:y1,x0:x1]
    # pixels near the path
    sdc,alc,Ltot=nearest(xx+0.5,yy+0.5,path)
    near=np.abs(sdc)<R+1
    if mask is not None: near&=mask[y0:y1,x0:x1]
    ys,xs=np.nonzero(near)
    if len(ys)==0: return out,np.zeros((H,W),bool)
    off=(np.arange(ss)+0.5)/ss
    ox,oy=np.meshgrid(off,off); ox=ox.ravel(); oy=oy.ravel()
    PX=(xs[:,None]+x0+ox[None,:]); PY=(ys[:,None]+y0+oy[None,:])
    sd,al,_=nearest(PX,PY,path)
    u=al/Ltot
    # caps: points beyond the ends get no ink unless round caps
    w=width(u)
    endd=np.minimum(al,Ltot-al)
    inkc=(np.abs(sd)<=w/2)
    cov_ink=inkc.mean(1)
    if band is not None:
        bw=band(u); s=sd*band_side
        bandc=(~inkc)&(s>w/2)&(s<=w/2+bw)
        cov_band=bandc.mean(1)
        # band colour by depth into the band (0 next to the line)
        depth=np.where(bandc,(s-w/2)/np.maximum(bw,1e-3),0)
    else:
        cov_band=np.zeros(len(xs)); depth=None
    negc=((~inkc)&(sd<0)); posc=((~inkc)&(sd>=0))
    if band is not None:
        if band_side<0: negc&=~bandc
        else: posc&=~bandc
    fy=ys+y0; fx=xs+x0
    col=np.zeros((len(xs),3))
    col+=cov_ink[:,None]*np.array(ink,float)
    if band is not None:
        bc=np.array(band_cols,float)   # profile from line outward
        k=np.clip((depth*(len(bc)-1)),0,len(bc)-1)
        k0=np.floor(k).astype(int); k1=np.minimum(k0+1,len(bc)-1); f=(k-k0)[...,None]
        bcol=bc[k0]*(1-f)+bc[k1]*f
        col+=(bcol*bandc[...,None]).sum(1)/ss/ss
    col+=negc.mean(1)[:,None]*fill_neg[fy,fx]
    col+=posc.mean(1)[:,None]*fill_pos[fy,fx]
    out[fy,fx]=col
    touched=np.zeros((H,W),bool); touched[fy,fx]=True
    return out,touched
