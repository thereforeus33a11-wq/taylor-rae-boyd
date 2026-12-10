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
    # pixel-level skin (exclude denim / ink / background pixels themselves)
    pskin=(R>G)&(G>=B-5)&(R>90)
    ink0=(Y<70)|(B>R)
    li,ni=ndi.label(ink0)
    if ni:
        big=np.zeros(ni+1,bool)
        for i,sl in enumerate(ndi.find_objects(li),1):
            h=sl[0].stop-sl[0].start; w=sl[1].stop-sl[1].start
            if max(h,w)>30: big[i]=True
        ink0=big[li]&(li>0)
    ink=ndi.binary_dilation(ink0,iterations=4)
    # long line structures: components of ratio<0.8 that are long
    dark=(ratio<0.8)&skin
    lab,n=ndi.label(dark); bad=np.zeros(n+1,bool)
    for i,sl in enumerate(ndi.find_objects(lab),1):
        h=sl[0].stop-sl[0].start; w=sl[1].stop-sl[1].start
        if max(h,w)>28: bad[i]=True
    line=bad[lab]&(lab>0)
    # faint streaks: components of ratio<pix_thr that are long and thin
    c2=(ratio<pix_thr)&skin
    lab2,n2=ndi.label(c2); bad2=np.zeros(n2+1,bool)
    for i,sl in enumerate(ndi.find_objects(lab2),1):
        h=sl[0].stop-sl[0].start; w=sl[1].stop-sl[1].start
        if max(h,w)<=24: continue
        ys,xs=np.where(lab2[sl]==i)
        if len(ys)<6: continue
        ev=np.linalg.eigvalsh(np.cov(np.stack([ys,xs])))
        L=4*np.sqrt(ev[1]); W=len(ys)/max(L,1)
        if np.sqrt(ev[1]/max(ev[0],1e-3))>3.0 and W<6: bad2[i]=True
    line|=bad2[lab2]&(lab2>0)
    line=ndi.binary_dilation(line,iterations=3)
    good=(ratio<pix_thr)&skin&pskin&~ink&~line
    valid=skin&~ink&~line
    mins=(ratio==ndi.minimum_filter(ratio,size=sep))&(ratio<min_thr)&good
    my,mx=np.where(mins)
    return dict(ratio=ratio,skin=skin,good=good,valid=valid,mins=(my+y0,mx+x0),box=box,bgc=bgc,img=c,Y=Y,bg=bg)
