import sys, glob, numpy as np
from PIL import Image, ImageFilter
U='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
_cache={}
def img(src,med):
    k=(src,med)
    if k not in _cache:
        im=Image.open(glob.glob(U+src+'*')[0]).convert('RGB')
        if med>1: im=im.filter(ImageFilter.MedianFilter(med))
        _cache[k]=np.asarray(im).astype(float)
    return _cache[k]
def lum(v): return 0.2126*v[...,0]+0.7152*v[...,1]+0.0722*v[...,2]
def profile(src,x0,y0,x1,y1,med=1):
    a=img(src,med); n=int(round(np.hypot(x1-x0,y1-y0)))
    t=np.linspace(0,1,n+1); xs=np.round(x0+(x1-x0)*t).astype(int); ys=np.round(y0+(y1-y0)*t).astype(int)
    v=a[ys,xs]; return xs,ys,v
def edge(src,x0,y0,x1,y1,med=1,i0=None,i1=None):
    """pale->tan edge along the line; returns location and 10-90 width (px along line)"""
    xs,ys,v=profile(src,x0,y0,x1,y1,med); L=lum(v)
    # smooth lightly
    Ls=np.convolve(L,np.ones(3)/3,mode='same')
    d=np.diff(Ls)
    lo=2 if i0 is None else i0; hi=len(d)-2 if i1 is None else i1
    j=lo+np.argmax(np.abs(d[lo:hi]))
    sgn=np.sign(d[j])
    # plateau values: 6..14 px before and after
    a0=max(0,j-16); a1=max(0,j-6); b0=j+6; b1=min(len(L),j+16)
    pa=v[a0:a1].mean(0); pb=v[b0:b1].mean(0)
    La=L[a0:a1].mean(); Lb=L[b0:b1].mean()
    # 10-90 crossing positions
    seg=L[a0:b1]
    lo_v=La+0.1*(Lb-La); hi_v=La+0.9*(Lb-La)
    def cross(th):
        for k in range(len(seg)-1):
            if (seg[k]-th)*(seg[k+1]-th)<=0 and seg[k]!=seg[k+1]:
                return a0+k+(th-seg[k])/(seg[k+1]-seg[k])
        return None
    c1=cross(lo_v); c2=cross(hi_v)
    w=abs(c2-c1) if c1 is not None and c2 is not None else None
    hexa='#%02X%02X%02X'%tuple(int(c) for c in pa); hexb='#%02X%02X%02X'%tuple(int(c) for c in pb)
    return dict(at=(int(xs[j]),int(ys[j])),idx=j,before=hexa,after=hexb,Lbefore=round(La,1),Lafter=round(Lb,1),width10_90=None if w is None else round(w,1))
if __name__=='__main__':
    src=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2:6]); med=int(sys.argv[6]) if len(sys.argv)>6 else 1
    print(edge(src,x0,y0,x1,y1,med))
