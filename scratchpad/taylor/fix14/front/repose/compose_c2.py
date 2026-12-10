import numpy as np, sys, cv2
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/repose')
from compose_c import load_arm as _load_arm
def load_arm(s,H,W):
    A,M=_load_arm(s,H,W)
    a=np.load(RP+'gen/hand_a2_%s.npy'%s)
    hm=a>0.5
    ys,xs=np.nonzero(hm); xa,xb=xs.min(),xs.max()
    top=np.full(W,np.inf)
    for x in range(xa,xb+1):
        c=np.nonzero(hm[:,x])[0]
        if len(c): top[x]=c.min()
    # keep the cuff-top run only (ignore finger columns whose top is far below)
    t0=np.nanmin(top[np.isfinite(top)])
    cuff=np.isfinite(top)&(top<t0+40)
    cx=np.nonzero(cuff)[0]; c0,c1=cx.min(),cx.max()
    prof=np.interp(np.arange(W),cx,top[cx])
    prof[:c0]=top[c0]; prof[c1+1:]=top[c1]
    yy=np.arange(H)[:,None]
    cut=(yy>prof[None,:]+3)&~hm
    cut[:, :max(c0-60,0)]=False; cut[:, c1+60:]=False
    M=M*(~cut)
    return A,M
from finish_hand import nc_fill
RP='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/repose/'
def masks(H,W):
    old=(np.load(RP+'gen/M_L_raw.npy')>0)|(np.load(RP+'gen/M_R_raw.npy')>0)|np.load(RP+'gen/O_oldhands.npy')
    new=np.zeros((H,W),bool)
    for s in 'LR':
        A,M=load_arm(s,H,W); new|=M>0.5
        new|=np.load(RP+'gen/hand_a2_%s.npy'%s)>0.5
    return old,new
def compose(O,G,hands=True):
    H,W=O.shape[:2]
    old,new=masks(H,W)
    V=old&~new
    bgc=np.array([205,201,204.])
    Gbg=(np.abs(G-bgc).max(-1)<9)
    Obg=(np.abs(O-np.array([202,202,202.])).max(-1)<7)
    oldd=cv2.dilate(old.astype(np.uint8),np.ones((5,5),np.uint8))>0
    bgfill=nc_fill(O,Obg&~oldd,scales=(1,2,3,5,8,12,20,32,50,80))
    # G-hand areas (unshifted mask, dilated) -> always background in vacated region
    gh=(np.load(RP+'gen/HmL.npy')|np.load(RP+'gen/HmR.npy')).astype(np.uint8)
    gh=cv2.dilate(gh,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25)))>0
    useBG=Gbg|gh
    Vd=cv2.dilate(V.astype(np.uint8),np.ones((3,3),np.uint8))>0
    fillv=np.where(useBG[...,None],bgfill,G)
    w=cv2.GaussianBlur(Vd.astype(np.float32),(0,0),0.8); w=np.maximum(w,V)
    out=O*(1-w[...,None])+fillv*w[...,None]
    for s in 'LR':
        A,M=load_arm(s,H,W)
        out=out*(1-M[...,None])+A*M[...,None]
    if hands:
        for s in 'LR':
            fg=np.load(RP+'gen/hand_fg2_%s.npy'%s); a=np.load(RP+'gen/hand_a2_%s.npy'%s)
            out=out*(1-a[...,None])+fg*a[...,None]
    return out,V
if __name__=='__main__':
    from PIL import Image
    from fix_c_junction import left_junction
    O=np.array(Image.open(RP+'in/front_c.png').convert('RGB')).astype(np.float32)
    G=np.array(Image.open(RP+'gen/reg_g1__nano-banana-pro-edit__1.png').convert('RGB')).astype(np.float32)
    C,V=compose(O,G)
    np.save(RP+'gen/V2.npy',V)
    C=left_junction(C,O)
    Image.fromarray(np.clip(C+0.5,0,255).astype(np.uint8)).save(RP+'work_c3.png')
