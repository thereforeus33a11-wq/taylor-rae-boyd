# s8c: the rim band inside the near leg's front contour (thigh, knee, shin; rows 1240-2172), both images.
# s6a redrew the front line but painted only ~2.5 px of rim colour sampled at a fixed depth; where the original
# rim is narrow (knee, shin) that sample hit skin, so the rim turned dark mauve with a dotted white line (the old
# rim's light pixel) inside it. Here the rim is rebuilt as one clean band: width and colour from the ORIGINAL
# rim of the pre-s6a image (s5f), smoothed along the leg; a 1 px step to the skin; leftover light rim pixels
# beyond the new band become skin; the line's anti-aliasing is redrawn on top.
import sys; sys.path.insert(0,'tools')
from lib14 import *
from lib13 import _g1d
G=np.load('w/s6a_geom.npy'); ys=G[:,0].astype(int); xn=G[:,1]; wn=G[:,2]
def rimprof(I0):
    L=lum(I0); S=sat(I0); rw=[]; rc=[]
    for i,y in enumerate(ys):
        c=xn[i]; w=wn[i]; xe=int(np.floor(c-w/2))
        # skip the old line's AA pixels, then count rim-like pixels inward
        x=xe+2
        while x>xe-6 and L[y,x]<150: x-=1
        n=0; cols=[]
        while n<14 and L[y,x-n]>150 and S[y,x-n]<48: cols.append(I0[y,x-n]); n+=1
        rw.append(n+max(0,(c-w/2)-(x+0.5)) if n else np.nan)
        rc.append(np.mean(cols,0) if cols else [np.nan]*3)
    rw=np.array(rw,float); rc=np.array(rc,float)
    ok=np.isfinite(rw); idx=np.arange(len(rw))
    rw=np.interp(idx,idx[ok],rw[ok]); rc=np.stack([np.interp(idx,idx[ok],rc[ok,k]) for k in range(3)],1)
    rw=np.clip(_g1d(rw,10),3.2,9.5); rc=np.stack([_g1d(rc[:,k],14) for k in range(3)],1)
    return rw,rc
def rebuild(I,I0):
    rw,rc=rimprof(I0)
    O=I.copy(); L=lum(I); S=sat(I)
    for i,y in enumerate(ys):
        if y<1240: continue
        c=xn[i]; w=wn[i]; e=c-w/2; r=rw[i]
        wy=np.clip((y-1240)/10.0,0,1)
        xa=int(np.floor(e-r-5))
        sk=np.median(I[y,xa-3:xa+1],axis=0)
        skL=lum(sk[None])[0]
        for x in range(xa,int(np.ceil(c))+1):
            t=e-x                                     # distance inward from the line edge (pixel centre)
            kr=np.clip(r-t+0.5,0,1)
            orig=I[y,x]
            base=orig
            if t>r-0.5 and (L[y,x]>skL+18 or (S[y,x]<45 and L[y,x]>150)): base=sk   # old rim remnants
            col=kr*rc[i]+(1-kr)*base
            cn=np.clip(w/2+0.5-abs(x-c),0,1)
            col=cn*INK+(1-cn)*col
            O[y,x]=wy*col+(1-wy)*orig
    return O,rw,rc
C=load('w/s8b_C.png'); B=load('w/s8b_B.png')
C2,rwc,rcc=rebuild(C,load('w/s5f_C.png')); B2,rwb,rcb=rebuild(B,load('w/s5f_B.png'))
for y in range(1240,2180,60):
    i=np.searchsorted(ys,y); print(y,'rw %.1f'%rwc[i],rcc[i].astype(int),'| bare rw %.1f'%rwb[i],rcb[i].astype(int))
save(C2,'w/s8c_C.png'); save(B2,'w/s8c_B.png')
