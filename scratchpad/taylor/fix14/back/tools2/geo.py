import numpy as np, cv2
from PIL import Image
W,H=1664,2496
def L(p): return np.array(Image.open(p).convert('RGB')).astype(np.float32)
def S(a,p): Image.fromarray(np.clip(a+0.5,0,255).astype(np.uint8)).save(p)
def lum(a): return a.mean(2)
def gr(a): return a[...,1]/np.maximum(a[...,0],1)
def isskin(a): return (a[...,0]>a[...,2]+30)&(a.mean(-1)>100)
def hem_line(C, xs, ylo=1030, yhi=1262):
    """leg-opening line: for each x, the skin region below; centre of the ink run directly above the first skin pixel"""
    l=lum(C); sk=isskin(C); res={}
    for x in xs:
        col=sk[ylo:yhi,x]; ys=np.nonzero(col)[0]
        if len(ys)==0: continue
        ys0=ylo+ys.min()
        # walk up through AA + ink
        a=max(ys0-14,0); seg=l[a:ys0+1,x]
        d=np.clip((150-seg)/130,0,1)
        if d.sum()<0.5: continue
        yy=np.arange(a,ys0+1); c=(d*yy).sum()/d.sum()
        # skin-side edge: subpixel crossing of lum midway between ink(20) and skin
        skinv=l[min(ys0+2,yhi),x]; mid=(skinv+25)/2
        e=None
        for y in range(ys0+1, a, -1):
            if l[y-1,x]<mid<=l[y,x]:
                f=(mid-l[y-1,x])/max(l[y,x]-l[y-1,x],1e-3); e=y-1+f+0.5; break
        res[x]=dict(c=c,w=d.sum(),skin=ys0,edge=e)
    return res
def first_cross(arr, thr, start, stop, below=True):
    """first index i in [start,stop) where arr crosses thr (going from >=thr to <thr if below), subpixel"""
    for i in range(start+1, stop):
        a,b=arr[i-1],arr[i]
        if below and a>=thr>b: return i-1+(a-thr)/max(a-b,1e-6)+0.5
        if not below and a<thr<=b: return i-1+(thr-a)/max(b-a,1e-6)+0.5
    return None
def trace_cols(img, xs, yg, half=5, thr=110):
    l=lum(img); out=[]
    y=float(yg)
    for x in xs:
        a=int(round(y-half)); b=int(round(y+half))+1
        d=np.clip((thr-l[a:b,x])/(thr-20),0,1)
        if d.sum()<0.4: out.append((x,np.nan,0)); continue
        ys=np.arange(a,b); y=(d*ys).sum()/d.sum(); out.append((x+0.5,y+0.5,d.sum()))
    return np.array(out)
def trace_rows(img, ys, xg, half=5, thr=110):
    l=lum(img); out=[]
    x=float(xg)
    for y in ys:
        a=int(round(x-half)); b=int(round(x+half))+1
        d=np.clip((thr-l[y,a:b])/(thr-20),0,1)
        if d.sum()<0.4: out.append((np.nan,y,0)); continue
        xs=np.arange(a,b); x=(d*xs).sum()/d.sum(); out.append((x+0.5,y+0.5,d.sum()))
    return np.array(out)
