import numpy as np, sys, cv2
RP='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/repose/'
sys.path.insert(0,RP)
from finish_hand import nc_fill
from warp_any import warp_side, params
def cut_below_hand(M, s, H, W):
    a=np.load(RP+'gen/hand_a2_%s.npy'%s); hm=a>0.5
    ys,xs=np.nonzero(hm); xa,xb=xs.min(),xs.max()
    top=np.full(W,np.inf)
    for x in range(xa,xb+1):
        c=np.nonzero(hm[:,x])[0]
        if len(c): top[x]=c.min()
    t0=np.nanmin(top[np.isfinite(top)])
    cuff=np.isfinite(top)&(top<t0+40)
    cx=np.nonzero(cuff)[0]; c0,c1=cx.min(),cx.max()
    prof=np.interp(np.arange(W),cx,top[cx]); prof[:c0]=top[c0]; prof[c1+1:]=top[c1]
    yy=np.arange(H)[:,None]
    cut=(yy>prof[None,:]+3)&~hm
    cut[:, :max(c0-60,0)]=False; cut[:, c1+60:]=False
    return M*(~cut)
def arm_layers(O, cut=True):
    H,W=O.shape[:2]; out={}
    for s in 'LR':
        A,Mw=warp_side(O,s); x0,y0,x1,y1=params(s)[-1]
        AA=np.zeros((H,W,3),np.float32); MM=np.zeros((H,W),np.float32)
        AA[y0:y1,x0:x1]=A; MM[y0:y1,x0:x1]=np.clip(Mw,0,1)
        if cut: MM=cut_below_hand(MM,s,H,W)
        out[s]=(AA,MM)
    return out
def compose(O, G, arms, hands):
    """hands: dict side->(fg,alpha) full canvas"""
    H,W=O.shape[:2]
    old=(np.load(RP+'gen/M_L_raw.npy')>0)|(np.load(RP+'gen/M_R_raw.npy')>0)|np.load(RP+'gen/O_oldhands.npy')
    new=np.zeros((H,W),bool)
    for s in 'LR':
        new|=arms[s][1]>0.5
        if s in hands: new|=hands[s][1]>0.5
    V=old&~new
    Gbg=(np.abs(G-np.array([205,201,204.])).max(-1)<9)
    Obg=(np.abs(O-np.array([202,202,202.])).max(-1)<7)
    oldd=cv2.dilate(old.astype(np.uint8),np.ones((5,5),np.uint8))>0
    bgfill=nc_fill(O,Obg&~oldd,scales=(1,2,3,5,8,12,20,32,50,80))
    gh=(np.load(RP+'gen/HmL.npy')|np.load(RP+'gen/HmR.npy')).astype(np.uint8)
    gh=cv2.dilate(gh,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25)))>0
    useBG=Gbg|gh
    Vd=cv2.dilate(V.astype(np.uint8),np.ones((3,3),np.uint8))>0
    fillv=np.where(useBG[...,None],bgfill,G)
    w=cv2.GaussianBlur(Vd.astype(np.float32),(0,0),0.8); w=np.maximum(w,V)
    out=O*(1-w[...,None])+fillv*w[...,None]
    for s in 'LR':
        A,M=arms[s]; out=out*(1-M[...,None])+A*M[...,None]
    for s in 'LR':
        if s in hands:
            fg,a=hands[s]; out=out*(1-a[...,None])+fg*a[...,None]
    return out,V

def arm_layers_bare(O, ramp=8):
    from bare_hand import junction
    H,W=O.shape[:2]; out={}
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    for s in 'LR':
        A,Mw=warp_side(O,s); x0,y0,x1,y1=params(s)[-1]
        AA=np.zeros((H,W,3),np.float32); MM=np.zeros((H,W),np.float32)
        AA[y0:y1,x0:x1]=A; MM[y0:y1,x0:x1]=np.clip(Mw,0,1)
        J,ax=junction(s)
        t=(xx-J[0])*ax[0]+(yy-J[1])*ax[1]
        MM=MM*(t<=ramp+1)
        out[s]=(AA,MM)
    return out
