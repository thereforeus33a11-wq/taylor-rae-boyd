import numpy as np
from PIL import Image
from scipy import ndimage as ndi
D='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
_c={}
def load(f):
    if f not in _c: _c[f]=np.asarray(Image.open(D+f).convert('RGB')).astype(np.float32)
    return _c[f]
def analyse(f,box,bgsize=31,pix_thr=0.92,min_thr=0.88,sep=5,sigma=0.7):
    x0,y0,x1,y1=box; c=load(f)[y0:y1,x0:x1]
    R,G,B=[c[...,i] for i in range(3)]
    Y=0.2126*R+0.7152*G+0.0722*B
    bg=ndi.median_filter(Y,size=bgsize)
    bgc=[ndi.median_filter(ch,size=bgsize) for ch in (R,G,B)]
    ratio=ndi.gaussian_filter(Y,sigma)/np.maximum(bg,1)
    skin=(bgc[0]>140)&(bgc[0]>bgc[1])&(bgc[1]>bgc[2])&(bgc[0]-bgc[2]>25)
    cand=(ratio<pix_thr)&(ratio>0.4)&skin
    lab,n=ndi.label(cand)
    if n:
        areas=ndi.sum(cand,lab,np.arange(1,n+1))
        # elongation filter on components: drop large elongated ones (lines, strands, edges)
        objs=ndi.find_objects(lab); bad=np.zeros(n+1,bool)
        for i,sl in enumerate(objs,1):
            a=areas[i-1]
            if a>1500: bad[i]=True; continue
            if a>40:
                ys,xs=np.where(lab[sl]==i); cv=np.cov(np.stack([ys,xs])); ev=np.linalg.eigvalsh(cv)
                el=np.sqrt(ev[1]/max(ev[0],1e-3))
                # a cluster of dots is blobby; a line is long and thin with high fill along axis
                if el>4 and a>60: bad[i]=True
        good=cand&~bad[lab]
    else: good=cand
    mins=(ratio==ndi.minimum_filter(ratio,size=sep))&(ratio<min_thr)&good
    my,mx=np.where(mins)
    return dict(ratio=ratio,skin=skin,good=good,lab=lab,mins=(my+y0,mx+x0),box=box,bgc=bgc,img=c)
