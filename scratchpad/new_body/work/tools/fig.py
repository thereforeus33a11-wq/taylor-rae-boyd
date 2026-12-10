import numpy as np
from PIL import Image
from scipy import ndimage as ndi
W,H=1664,2496
def load(p):
    im=Image.open(p).convert('RGB')
    if im.size!=(W,H): im=im.resize((W,H),Image.LANCZOS)
    return np.asarray(im).astype(np.float32)
def outline_mask(a,thr=150):
    g=a.mean(2); sat=a.max(2)-a.min(2)
    return (g>thr)&(sat<40)
def figure_mask(a):
    g=ndi.median_filter(a.mean(2),5)
    bg=np.r_[g[:150,:250].ravel(),g[:150,-250:].ravel(),g[-80:,:250].ravel(),g[-80:,-250:].ravel()]
    thr=np.percentile(bg,99.9)+5
    m=g>thr
    m=ndi.binary_closing(m,iterations=2); m=ndi.binary_opening(m,iterations=2)
    lab,n=ndi.label(m)
    if n>1:
        sz=ndi.sum(m,lab,range(1,n+1)); m=lab==(1+np.argmax(sz))
    m=ndi.binary_fill_holes(m)
    # reopen enclosed background (gap between the legs): a dark hole whose rim is mostly the bright sticker outline
    m=ndi.binary_fill_holes(m)
    hole=m&(g<=thr); lab,n=ndi.label(hole)
    for i in range(1,n+1):
        h=lab==i
        if h.sum()<400: continue
        ys,xs=np.where(h)
        if ys.mean()<1250: continue
        ring=ndi.binary_dilation(h,iterations=4)&~ndi.binary_dilation(h,iterations=1)
        if (g[ring]>60).mean()>0.25 and g[h].mean()<thr: m[h]=False
    return m
def figure_mask_old(a):
    """figure incl. outline: flood the background from the border through pixels that are not outline."""
    ol=outline_mask(a,120)
    ol=ndi.binary_dilation(ol,iterations=2)
    free=~ol
    lab,n=ndi.label(free)
    border=set(np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]]))-{0}
    bg=np.isin(lab,list(border))
    fig=~bg
    fig=ndi.binary_opening(fig,iterations=2)
    lab,n=ndi.label(fig)
    if n>1:
        sz=ndi.sum(fig,lab,range(1,n+1)); fig=lab==(1+np.argmax(sz))
    return fig
def runs(row,merge=6):
    d=np.diff(np.r_[0,row.astype(np.int8),0]); s=np.where(d==1)[0]; e=np.where(d==-1)[0]
    out=[]
    for a,b in zip(s,e):
        if out and a-out[-1][1]<merge: out[-1]=(out[-1][0],b)
        else: out.append((a,b))
    return out
