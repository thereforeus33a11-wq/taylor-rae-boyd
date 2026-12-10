"""Pull the bare shoulders/upper arms back to the v12 bare silhouette (v13 bare had them 4-8 px wider, flush with the
clothed sleeve outline) and make the outline a smooth curve through the tan line (removes the small step left there).
Horizontal-only local warp: full shift at the outline, fading to zero 45 px inward. Edges are measured to sub-pixel."""
from common import *
V12B='/home/user/kyoko-agent/taylor/bare_v12/back_bare.png'
def sm(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def gs(v,s):
    k=np.arange(-int(3*s)-1,int(3*s)+2); g=np.exp(-0.5*(k/s)**2); g/=g.sum()
    return np.convolve(np.pad(v,len(k)//2,mode='edge'),g,mode='valid')
def edge(I,y,side,x0,x1,thr=120.):
    l=I[y,x0:x1].mean(1); xs=np.nonzero(l<100)[0]
    if len(xs)==0: return np.nan
    if side=='R':
        i=xs.max()
        for j in range(i+1,min(i+6,len(l))):
            if l[j]>=thr: return x0+j-1+(thr-l[j-1])/max(l[j]-l[j-1],1e-3)
    else:
        i=xs.min()
        for j in range(i-1,max(i-6,-1),-1):
            if l[j]>=thr: return x0+j+1-(thr-l[j+1])/max(l[j]-l[j+1],1e-3)
    return np.nan
def shoulder_warp(Bf,D=45.0,y0=440,y1=668):
    V=load(V12B)
    ys=np.arange(y0,y1)
    res={}
    for side,(x0,x1) in (('L',(560,700)),('R',(1000,1120))):
        eV=np.array([edge(V,y,side,x0,x1) for y in ys]); eB=np.array([edge(Bf,y,side,x0,x1) for y in ys])
        ok=~np.isnan(eV)&~np.isnan(eB)
        eV=np.interp(ys,ys[ok],eV[ok]); eB=np.interp(ys,ys[ok],eB[ok])
        tgt=gs(eV,3.0)
        u=np.clip(eB-tgt,-10,10)
        u=gs(u,1.5)*sm(y0+2,y0+16,ys)*(1-sm(y1-28,y1,ys))
        res[side]=(u,eB,tgt)
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    U=np.zeros((H,W),np.float32)
    for i,y in enumerate(ys):
        x=xx[y]
        uL,eL,_=res['L'][0][i],res['L'][1][i],0
        uR,eR=res['R'][0][i],res['R'][1][i]
        wl=np.where(x<=eL,1.0,np.clip(1-(x-eL)/D,0,1))*(x<830)
        wr=np.where(x>=eR,1.0,np.clip(1-(eR-x)/D,0,1))*(x>=830)
        U[y]=uL*wl+uR*wr
    out=cv2.remap(Bf.astype(np.float32),xx+U,yy,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    m=np.abs(U)>0.01
    o=Bf.copy(); o[m]=np.clip(out[m],0,255)
    return o,float(np.abs(res['L'][0]).max()),float(np.abs(res['R'][0]).max())
