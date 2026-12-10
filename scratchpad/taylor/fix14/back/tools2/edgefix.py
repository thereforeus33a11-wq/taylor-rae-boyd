# Scanline edge smoothing for near-vertical (axis='row') or near-horizontal (axis='col') colour boundaries.
import numpy as np
from scipy.signal import savgol_filter
from scipy.ndimage import median_filter
def classify(px, A, B):
    """alpha of colour A in px (px = a*A + (1-a)*B)"""
    d=np.asarray(A,float)-np.asarray(B,float)
    return np.clip(((px-np.asarray(B,float))@d)/(d@d),0,1)
def measure(img, box, A, B, axis='row', direction=+1):
    """for each scanline in box, boundary position (pixel units, edge coordinate) where A turns into B travelling in +direction.
    returns positions (nan when not found)."""
    x0,x1,y0,y1=box
    out=[]
    lines=range(y0,y1) if axis=='row' else range(x0,x1)
    for t in lines:
        seg=img[t,x0:x1] if axis=='row' else img[y0:y1,t]
        a=classify(seg.astype(float),A,B)
        if direction<0: a=a[::-1]
        # first index where alpha drops below 0.5 after a run of A
        idx=np.nonzero(a<0.5)[0]
        if len(idx)==0 or a[:max(idx[0],1)].mean()<0.5: out.append(np.nan); continue
        i=idx[0]
        # coverage sum around the transition gives subpixel edge
        lo=max(i-2,0); hi=min(i+3,len(a))
        pos=lo+a[lo:hi].sum()
        out.append(pos if direction>0 else len(a)-pos)
    base=x0 if axis=='row' else y0
    return np.array(out)+base
def smooth(pos, med=5, win=15, poly=2):
    p=pos.copy(); ok=~np.isnan(p)
    p[~ok]=np.interp(np.nonzero(~ok)[0],np.nonzero(ok)[0],p[ok])
    p=median_filter(p,med,mode='nearest')
    return savgol_filter(p,win if win<=len(p) else (len(p)//2)*2-1,poly,mode='interp')
def apply(img, box, pos_new, A_side_col, B_side_col, axis='row', direction=+1, span=(3,3)):
    """repaint each scanline across the boundary: A before pos, B after (in +direction), AA by coverage.
    A_side_col/B_side_col: callables (t, img) -> rgb to use (e.g. sampled), or fixed rgb. span: pixels on each side to rewrite."""
    out=img.copy(); x0,x1,y0,y1=box
    lines=list(range(y0,y1) if axis=='row' else range(x0,x1))
    for k,t in enumerate(lines):
        p=pos_new[k]
        if np.isnan(p): continue
        a0=int(np.floor(p))-span[0]; a1=int(np.floor(p))+span[1]+1
        for q in range(a0,a1):
            cov=np.clip(p-q,0,1) if direction>0 else np.clip(q+1-p,0,1)   # coverage of A in pixel q
            ca=A_side_col(t,q) if callable(A_side_col) else np.asarray(A_side_col,float)
            cb=B_side_col(t,q) if callable(B_side_col) else np.asarray(B_side_col,float)
            if axis=='row': out[t,q]=cov*ca+(1-cov)*cb
            else: out[q,t]=cov*ca+(1-cov)*cb
    return out
def measure_adaptive(img, box, axis='col', guess=None, halfwin=6):
    """per scanline: strongest luminance step (near guess(t) if given); edge = subpixel position by local 2-colour unmixing"""
    x0,x1,y0,y1=box; out=[]
    lines=range(x0,x1) if axis=='col' else range(y0,y1)
    for t in lines:
        seg=(img[y0:y1,t] if axis=='col' else img[t,x0:x1]).astype(float)
        lm=seg.mean(1); g=np.abs(np.diff(lm))
        if guess is not None:
            gi=guess(t)-(y0 if axis=='col' else x0); idx=np.arange(len(g)); g=g*(np.abs(idx-gi)<=halfwin)
        k=int(np.argmax(g))
        if g[k]<6 or k<5 or k>len(seg)-6: out.append(np.nan); continue
        A=seg[k-5:k-2].mean(0); Bc=seg[k+3:k+6].mean(0)
        a=classify(seg[k-2:k+4],A,Bc)
        out.append((y0 if axis=='col' else x0)+k-2+a.sum())
    return np.array(out)
