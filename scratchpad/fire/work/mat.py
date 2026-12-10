import numpy as np, cv2, sys, json
from PIL import Image
from scipy import ndimage as ndi
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
SRC={'CTRL':S+'/fly_closed/final/clothed_front.png'}
for h in ['H1','H2','H3']: SRC[h]=S+'/fire/options/%s/front.png'%h
OUT=S+'/fire/work/mat'
import os; os.makedirs(OUT,exist_ok=True)
def bgmodel(a, seed):
    H,W,_=a.shape
    yy,xx=np.mgrid[0:H,0:W]; X=xx/W; Y=yy/H
    def feats(x,y): return np.stack([np.ones_like(x),x,y,x*x,x*y,y*y,x**3,y**3,x*x*y,x*y*y],-1)
    F=feats(X[seed],Y[seed]); m=np.zeros(a.shape)
    Fa=feats(X,Y)
    for c in range(3):
        coef,*_=np.linalg.lstsq(F,a[...,c][seed],rcond=None); m[...,c]=Fa@coef
    return m
res={}
GT=float(sys.argv[1]) if len(sys.argv)>1 else 4.0
ER=int(sys.argv[2]) if len(sys.argv)>2 else 2
for k,f in SRC.items():
    a=np.asarray(Image.open(f).convert('RGB')).astype(np.float64); H,W,_=a.shape
    seed=np.zeros((H,W),bool); seed[:,:120]=seed[:,-120:]=True; seed[:60]=True
    seed[:, :]&= True
    m=bgmodel(a,seed)
    for it in range(2):
        d=np.sqrt(((a-m)**2).sum(-1))
        # local texture: bg is smooth
        g=cv2.GaussianBlur(a.astype(np.float32),(0,0),1.2)
        gx=cv2.Sobel(g,cv2.CV_32F,1,0,ksize=3)/8; gy=cv2.Sobel(g,cv2.CV_32F,0,1,ksize=3)/8
        gm=np.sqrt((gx**2+gy**2).sum(-1))
        chroma=a.max(-1)-a.min(-1)
        close=(gm<GT)&(d<45)&(chroma<14)
        lab,n=ndi.label(close)
        border=set(np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]]))-{0}
        bg=np.isin(lab,list(border))
        # enclosed holes that are large & bg-like
        sizes=ndi.sum(np.ones_like(lab),lab,range(1,n+1))
        for i,s in enumerate(sizes,1):
            if i not in border and s>4000 and d[lab==i].mean()<10: bg|=lab==i
        m=bgmodel(a,bg&(d<30))
    fg=~bg
    fg=ndi.binary_opening(fg,iterations=1)
    lab,n=ndi.label(fg); sizes=ndi.sum(fg,lab,range(1,n+1))
    fg=lab==(1+int(np.argmax(sizes)))
    # keep other sizable fg pieces (e.g. stray hair) near main
    fg=ndi.binary_fill_holes(fg) if False else fg
    # re-add enclosed small non-bg components (holes <4000 inside figure)
    holes=ndi.binary_fill_holes(fg)&~fg
    hl,hn=ndi.label(holes)
    hs=ndi.sum(holes,hl,range(1,hn+1))
    for i,s in enumerate(hs,1):
        if s<4000: fg|=hl==i
    fg=ndi.binary_erosion(fg,iterations=ER)
    alpha=fg.astype(np.float32)
    # soft edge: erode 1px then feather 1.2px
    alpha=cv2.GaussianBlur(alpha,(0,0),1.0)
    # decontaminate: unblend bg from edge pixels
    al=alpha[...,None]
    est=np.where(al>0.05,(a-(1-al)*m)/np.maximum(al,0.05),a)
    est=np.clip(est,0,255)
    comp=est*al+128*(1-al)
    comp=np.clip(np.round(comp),0,255).astype(np.uint8)
    Image.fromarray((alpha*255).astype(np.uint8)).save(OUT+'/%s_alpha.png'%k)
    Image.fromarray(comp).save(OUT+'/%s_comp.png'%k)
    ys,xs=np.where(fg); res[k]=dict(bbox=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())],fg_frac=float(fg.mean()))
print(json.dumps(res))
