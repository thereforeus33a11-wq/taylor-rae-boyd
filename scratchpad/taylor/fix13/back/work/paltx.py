from common import *
def hist_match(G,A,mG,mA):
    out=G.copy()
    qs=np.linspace(0,100,257)
    for c in range(3):
        pG=np.percentile(G[...,c][mG],qs); pA=np.percentile(A[...,c][mA],qs)
        pG=np.maximum.accumulate(pG+np.arange(257)*1e-5)
        out[...,c]=np.interp(G[...,c],pG,pA)
    return out
def palette(A,m,k=32,seed=0):
    X=A[m].reshape(-1,3).astype(np.float32)
    if len(X)>80000: X=X[np.random.default_rng(seed).choice(len(X),80000,replace=False)]
    crit=(cv2.TERM_CRITERIA_EPS+cv2.TERM_CRITERIA_MAX_ITER,50,0.5)
    _,lab,ctr=cv2.kmeans(X,k,None,crit,3,cv2.KMEANS_PP_CENTERS)
    return ctr
def soft_snap(G,pal,sig=10.0,keep_dark=60):
    d2=((G[...,None,:]-pal[None,None])**2).sum(-1)
    w=np.exp(-(d2-d2.min(-1,keepdims=True))/(2*sig*sig)); w/=w.sum(-1,keepdims=True)
    S=(w[...,None]*pal[None,None]).sum(-2)
    # confidence: how close nearest palette colour is; far => keep G (AA pixels)
    dmin=np.sqrt(d2.min(-1))
    a=np.clip((28-dmin)/14,0,1)
    a=np.where(G.mean(2)<keep_dark,0,a)
    return G*(1-a[...,None])+S*a[...,None]
def transfer(G,A,k=32,sig=10.0):
    bgG=bgmask(G); bgA=bgmask(A)
    mG=~bgG; mA=~bgA
    H_=hist_match(G,A,mG,mA)
    # flatten grain: bilateral
    Hb=cv2.bilateralFilter(np.clip(H_,0,255).astype(np.uint8),7,18,5).astype(np.float32)
    pal=palette(A,mA,k)
    S=soft_snap(Hb,pal,sig)
    # ink stays neutral dark
    l=S.mean(2); ink=np.clip((90-l)/40,0,1)
    S=S*(1-ink[...,None])+(INK+(S-S.mean(2,keepdims=True))*0.2)*ink[...,None]*0+ (S*(1-0.6)+INK*0.6)*ink[...,None]*0 + S*0*ink[...,None]+ (0.5*S+0.5*INK)*ink[...,None]
    return S,bgG
