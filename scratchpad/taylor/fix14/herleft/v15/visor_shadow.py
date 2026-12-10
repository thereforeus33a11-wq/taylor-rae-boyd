"""soften a flat, straight-edged cast-shadow block under the visor brim on a hair lock:
per column take the flat shadow and lit colours either side of the old edge, re-shade with a gently curved AA edge,
and carry strand detail across as a ratio"""
from common import *
def soften(img, xs, ytop, ysearch, ye_fn, w=0.9, dbg=False):
    src=img.astype(np.float32); out=src.copy(); L=lum(src)
    for x in xs:
        col=L[ysearch[0]:ysearch[1],x]
        g=np.diff(col)
        k=int(np.argmax(g)); edge=ysearch[0]+k+1   # first lit row
        if g[k]<20: continue
        sh=np.median(src[edge-8:edge-2,x],0); lt=np.median(src[edge+2:edge+8,x],0)
        if (lum(sh[None,None])[0,0]/max(lum(lt[None,None])[0,0],1))>0.92: continue
        ye=ye_fn(x)
        for y in range(ytop,int(max(edge,ye))+5):
            p=src[y,x]
            f=1/(1+np.exp(-(y+0.5-ye)/w))
            flat=sh+(lt-sh)*f
            if edge-2<=y<=edge: out[y,x]=flat; continue
            base=sh if y<edge else lt
            out[y,x]=np.clip(flat+(p-base)*(flat/np.maximum(base,1)),0,255)
        if dbg: print(x,edge,round(ye,1))
    return out
