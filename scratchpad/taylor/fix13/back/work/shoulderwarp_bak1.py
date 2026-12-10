"""Pull the bare shoulders back to the v12 bare silhouette (v13 bare had them 4-8 px wider, flush with or past the
sleeve outline of the clothed image). Horizontal-only local warp: full shift at the outline, fading to zero 45 px inward."""
from common import *
V12B='/home/user/kyoko-agent/taylor/bare_v12/back_bare.png'
def fig(I):
    f=~bgmask2(I,tol=14)
    return cv2.morphologyEx(f.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8))>0
def sm(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def shoulder_warp(Bf,D=45.0,y0=440,y1=625):
    V=load(V12B); fV=fig(V); fB=fig(Bf)
    ys=np.arange(y0,y1)
    dl=np.zeros(len(ys)); dr=np.zeros(len(ys)); xl=np.zeros(len(ys)); xr=np.zeros(len(ys))
    for i,y in enumerate(ys):
        a=np.nonzero(fV[y,500:830])[0]; b=np.nonzero(fB[y,500:830])[0]
        if len(a) and len(b): xl[i]=500+a.min(); dl[i]=(500+b.min())-(500+a.min())
        a=np.nonzero(fV[y,830:1200])[0]; b=np.nonzero(fB[y,830:1200])[0]
        if len(a) and len(b): xr[i]=830+a.max(); dr[i]=(830+b.max())-(830+a.max())
    dl=np.clip(dl,-10,10); dr=np.clip(dr,-10,10)
    g=lambda v: cv2.GaussianBlur(v.reshape(-1,1).astype(np.float32),(1,0),3.0).ravel() if False else np.convolve(np.pad(v,9,mode='edge'),np.exp(-0.5*(np.arange(-9,10)/3.0)**2)/np.exp(-0.5*(np.arange(-9,10)/3.0)**2).sum(),mode='valid')
    taper=sm(y0,y0+12,ys)*(1-sm(y1-25,y1,ys))
    dl=g(dl)*taper; dr=g(dr)*taper; xl=g(xl); xr=g(xr)
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    u=np.zeros((H,W),np.float32)
    for i,y in enumerate(ys):
        x=xx[y]
        # left shoulder (x<830): full shift outside the edge, fading to 0 at D px inward
        wl=np.where(x<=xl[i],1.0,np.clip(1-(x-xl[i])/D,0,1))*(x<830)
        wr=np.where(x>=xr[i],1.0,np.clip(1-(xr[i]-x)/D,0,1))*(x>=830)
        u[y]=dl[i]*wl+dr[i]*wr
    out=cv2.remap(Bf.astype(np.float32),xx+u,yy,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    m=np.abs(u)>0.01
    res=Bf.copy(); res[m]=np.clip(out[m],0,255)
    return res,float(np.abs(dl).max()),float(np.abs(dr).max())
