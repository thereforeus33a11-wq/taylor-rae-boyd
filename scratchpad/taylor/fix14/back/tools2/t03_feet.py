# t03: feet clean-up. Per zone: classify skin pixels against a small palette, smooth the class map (clean boundaries),
# rebuild each class from a smooth colour field, recolour the grey-mauve class to a warm pale shade,
# keep ink lines (unmix their AA). Bare result transferred to the clothed where the clothed shows the same skin.
import sys, json; sys.path.insert(0,sys.path[0])
from geo import *
from scipy.ndimage import gaussian_filter
D=sys.path[0]+'/..'
B=L(D+'/stages2/B_t02.png'); C=L(D+'/stages2/C_t02.png')
BGc=np.array([203,202,202.])
def mblur(img,m,s):
    w=gaussian_filter(m.astype(np.float32),s); out=np.stack([gaussian_filter(img[...,k]*m,s) for k in range(3)],-1)
    return out/np.maximum(w,1e-4)[...,None], w
ZONES=[
 # name, box (x0,x1,y0,y1), palette {class: rgb}, remap {class: target class or ('warm', rgb)}
 ('Lout',(612,666,2308,2394),{'P':(233,193,165),'M':(213,175,166),'T':(178,110,88)},{'M':('warm',(224,170,141))}),
 ('Lin', (700,734,2304,2386),{'T':(178,111,89),'S':(183,130,113),'P':(236,197,169)},{'S':'T'}),
 ('Rl',  (910,948,2316,2394),{'P':(235,195,167),'T':(176,108,85),'S':(174,124,108)},{'S':'T'}),
 ('Rr',  (992,1048,2304,2394),{'W':(223,158,135),'S':(228,167,144),'P':(234,194,166),'K':(190,120,96),'Q':(212,144,117)},{'S':'W','K':'W'}),
]
out=B.copy()
dbg=[]
for name,(x0,x1,y0,y1),pal,remap in ZONES:
    sl=(slice(y0,y1),slice(x0,x1)); im=B[sl]
    l=lum(im); bg=np.abs(im-BGc).max(2)<8
    clo=cv2.morphologyEx(l,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8))
    ink=(l<115)|((clo-l)>28)
    if True:   # drop small isolated dark marks (smear ticks) not attached to the outline
        n,lb,st,_=cv2.connectedComponentsWithStats(((clo-l)>14).astype(np.uint8)&~(l<60).astype(np.uint8),8)
        big=cv2.dilate((l<60).astype(np.uint8),np.ones((5,5),np.uint8)).astype(bool)
        for i in range(1,n):
            comp=lb==i
            if st[i,4]<40 and not (comp&big).any(): ink&=~comp
    inkd=cv2.dilate(ink.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)
    rim=(im[...,2]>im[...,0]-25)&(l>100)
    rim=cv2.dilate(rim.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)
    skin=~bg&~inkd&~rim
    names=list(pal); P=np.array([pal[k] for k in names],float)
    d=((im[...,None,:]-P[None,None])**2).sum(-1)
    cls=d.argmin(-1)
    # smooth class map
    ind=np.stack([gaussian_filter(((cls==k)&skin).astype(np.float32),1.6) for k in range(len(names))],-1)
    ind=ind/np.maximum(ind.sum(-1,keepdims=True),1e-4)
    hard=ind.argmax(-1)
    # remove small islands (< 45 px): give them the dominant neighbouring class
    for it in range(2):
        for k in range(len(names)):
            n,lb,st,_=cv2.connectedComponentsWithStats(((hard==k)&skin).astype(np.uint8),8)
            for i in range(1,n):
                if st[i,4]>=45: continue
                comp=lb==i; ring=cv2.dilate(comp.astype(np.uint8),np.ones((5,5),np.uint8)).astype(bool)&~comp&skin
                if ring.sum()==0: continue
                vals=np.bincount(hard[ring],minlength=len(names)); vals[k]=0; hard[comp]=vals.argmax()
    ind=np.stack([gaussian_filter(((hard==k)&skin).astype(np.float32),1.2) for k in range(len(names))],-1)
    ind=ind/np.maximum(ind.sum(-1,keepdims=True),1e-4)
    # soft weights (AA ~1px)
    wts=np.exp(12*ind); wts/=wts.sum(-1,keepdims=True)
    # colour fields per final class
    fin={}
    for k,nm in enumerate(names):
        tgt=remap.get(nm,nm)
        m=(hard==k)&skin
        m2=cv2.erode(m.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)
        if m2.sum()<6: m2=m
        f,wcov=mblur(im,m2,4.0)
        fallback=np.broadcast_to(np.array(pal[nm],float),im.shape)
        f=np.where((wcov>0.02)[...,None],f,fallback)
        if isinstance(tgt,tuple):     # warm recolour: target hue, local luminance
            rgb=np.array(tgt[1],float); f=rgb[None,None]*(lum(f)/rgb.mean())[...,None]
        elif tgt!=nm:
            kk=names.index(tgt); mt=(hard==kk)&skin
            f2,w2=mblur(im,cv2.erode(mt.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool),7.0)
            f=np.where((w2>0.01)[...,None],f2,np.array(pal[tgt],float))
        fin[k]=f
    newskin=sum(wts[...,k:k+1]*fin[k] for k in range(len(names)))
    oldskin=sum(wts[...,k:k+1]*mblur(im,(hard==k)&skin,4.0)[0] for k in range(len(names)))
    # unmix the AA of ink/background edges: alpha toward the darkest/background colour
    res=im.copy()
    res[skin]=newskin[skin]
    edge=inkd&~ink&~bg&~rim&~cv2.dilate(bg.astype(np.uint8),np.ones((5,5),np.uint8)).astype(bool)
    # ink AA pixels: a = darkness relative to the old skin
    ls=lum(oldskin); a=np.clip((ls-l)/np.maximum(ls-20,1),0,1)
    res[edge]=(im+(1-a)[...,None]*(newskin-oldskin))[edge]
    # background AA next to the outline is left as is (outline pixels are ink)
    # feather into the surroundings (2 px)
    fe=np.ones(l.shape,np.float32); 
    for i in range(3):
        fe[i,:]*= (i+1)/4; fe[-1-i,:]*=(i+1)/4; fe[:,i]*=(i+1)/4; fe[:,-1-i]*=(i+1)/4
    out[sl]=im*(1-fe[...,None])+res*fe[...,None]
    dbg.append((name,{nm:int(((hard==k)&skin).sum()) for k,nm in enumerate(names)}))
S(out,D+'/stages2/B_t03.png')
# transfer to the clothed where it shows the same skin
dB=out-B
dC=np.abs(C-B).max(2)
w=np.clip(1-dC/40.0,0,1)[...,None]
C3=C+w*dB
# clothed speck at (724,2317)
C3[2317,724]=0.5*(C3[2316,724]+C3[2318,724])
S(C3,D+'/stages2/C_t03.png')
print(dbg)
