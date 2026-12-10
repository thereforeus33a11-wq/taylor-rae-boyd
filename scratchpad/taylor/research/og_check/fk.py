import numpy as np
from PIL import Image
from scipy import ndimage as ndi
D='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
_cache={}
def load(f):
    if f not in _cache: _cache[f]=np.asarray(Image.open(D+f).convert('RGB')).astype(np.float32)
    return _cache[f]
def detect(f,box,bgsize=31,thr=0.93,core=0.89,amin=3,amax=400,skin_only=True):
    x0,y0,x1,y1=box; c=load(f)[y0:y1,x0:x1]
    R,G,B=c[...,0],c[...,1],c[...,2]
    Y=0.2126*R+0.7152*G+0.0722*B
    bg=ndi.median_filter(Y,size=bgsize)
    bgR=ndi.median_filter(R,size=bgsize); bgG=ndi.median_filter(G,size=bgsize); bgB=ndi.median_filter(B,size=bgsize)
    ratio=Y/np.maximum(bg,1)
    skin=(bgR>140)&(bgR>bgG)&(bgG>bgB)&(bgR-bgB>25)
    cand=(ratio<thr)&skin
    lab,n=ndi.label(cand)
    objs=ndi.find_objects(lab)
    dots=[]
    for i,sl in enumerate(objs,1):
        m=lab[sl]==i; a=m.sum()
        if a<amin or a>amax: continue
        rr=ratio[sl][m]
        if rr.min()>core: continue
        ys,xs=np.where(m)
        h=np.ptp(ys)+1; w=np.ptp(xs)+1
        asp=max(h,w)/max(1,min(h,w))
        if asp>3.5: continue   # lines, strands
        # elongation via covariance
        if len(ys)>4:
            cv=np.cov(np.stack([ys,xs])); ev=np.linalg.eigvalsh(cv); el=np.sqrt(ev[1]/max(ev[0],1e-3))
            if el>3.5: continue
        else: el=1
        # core pixel colour (darkest by Y) and local bg colour
        k=np.argmin(rr); cy=ys[k]+sl[0].start; cx=xs[k]+sl[1].start
        core_rgb=c[cy,cx]; bg_rgb=np.array([bgR[cy,cx],bgG[cy,cx],bgB[cy,cx]])
        dots.append(dict(x=float(xs.mean()+sl[1].start+x0),y=float(ys.mean()+sl[0].start+y0),area=int(a),
            diam=float(2*np.sqrt(a/np.pi)),asp=float(asp),el=float(el),minratio=float(rr.min()),
            core=core_rgb.tolist(),bg=bg_rgb.tolist()))
    return dots, dict(ratio=ratio,skin=skin,bg=bg,lab=lab,box=box)
