import numpy as np, sys, cv2
RP='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/repose/'
sys.path.insert(0,RP)
from PIL import Image
from handproc import fit_color, apply_color, lut_pairs
BOX={'L':(390,900,690,1350),'R':(1000,900,1300,1350)}
BGC=np.array([202,202,202.])
def load_gen(path, side):
    x0,y0,x1,y1=BOX[side]
    g=Image.open(path).convert('RGB').resize((x1-x0,y1-y0),Image.LANCZOS)
    return np.array(g).astype(np.float32)
def register(base, g, mask):
    a=cv2.GaussianBlur(base.mean(-1).astype(np.float32),(0,0),1.0)
    b=cv2.GaussianBlur(g.mean(-1).astype(np.float32),(0,0),1.0)
    M=np.eye(2,3,dtype=np.float32)
    crit=(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,300,1e-6)
    cc,M=cv2.findTransformECC(a,b,M,cv2.MOTION_AFFINE,crit,mask.astype(np.uint8),5)
    gw=cv2.warpAffine(g,M,(g.shape[1],g.shape[0]),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    return gw,M,cc
def junction(side):
    # junction line across the forearm, ~22 px above the clothed glove top, perpendicular to the forearm axis
    if side=='L': E=np.array([620.5,840.]); Cc=np.array([525.,1061.5])
    else: E=np.array([1073.8,840.]); Cc=np.array([1127.,1063.])
    ax=(Cc-E)/np.hypot(*(Cc-E))
    return Cc-ax*30, ax
def bare_layer(B, gpath, side, ramp=8):
    """B: full bare canvas with warped arms (no hands). returns fg, alpha (full canvas)."""
    H,W=B.shape[:2]; x0,y0,x1,y1=BOX[side]
    base=B[y0:y1,x0:x1].copy()
    g=load_gen(gpath,side)
    hc=np.load(RP+'gen/hand_a2_%s.npy'%side)[y0:y1,x0:x1]>0.3
    excl=cv2.dilate(hc.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(41,41)))>0
    yy,xx=np.mgrid[y0:y1,x0:x1].astype(np.float32)
    J,ax=junction(side)
    t=(xx-J[0])*ax[0]+(yy-J[1])*ax[1]          # >0 below the junction (toward the hand)
    mask=~excl
    gw,M,cc=register(base,g,mask)
    # colour model: pairs on non-hand pixels (forearm skin, thigh, bg, ink)
    sel=mask&(t<0)
    Sx=gw[sel]; Tx=base[sel]
    S,T=lut_pairs(Sx,Tx,nb=10)
    Wc=fit_color(S+[np.array([20,15,15.]),BGC],T+[np.array([14,10,10.]),BGC])
    gc=apply_color(gw,Wc)
    # hand silhouette in the generated image
    nb=np.abs(gw-np.array(np.median(gw[~cv2.dilate(hc.astype(np.uint8),np.ones((61,61),np.uint8)).astype(bool)].reshape(-1,3),0))).max(-1)
    return dict(base=base,gw=gw,gc=gc,M=M,cc=cc,t=t,hc=hc,Wc=Wc)

def hand_alpha(r, side, ramp=8, thr=40.0):
    gw,gc,t=r['gw'],r['gc'],r['t']
    # local background colour of the generated crop
    far=~cv2.dilate(r['hc'].astype(np.uint8),np.ones((61,61),np.uint8)).astype(bool)
    d0=np.abs(gw-np.median(gw[far&(gw.mean(-1)>180)],0)).max(-1)
    nonbg=d0>10
    region=nonbg&(t>-ramp-6)
    n,lab,st,cen=cv2.connectedComponentsWithStats(region.astype(np.uint8))
    # component overlapping most with the clothed hand
    best=max(range(1,n),key=lambda i:((lab==i)&r['hc']).sum())
    m=(lab==best).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))
    # fill holes
    ff=m.copy(); h,w=m.shape; mk=np.zeros((h+2,w+2),np.uint8); cv2.floodFill(ff,mk,(0,0),2); m=((ff!=2)).astype(np.uint8)
    er=cv2.erode(m,np.ones((3,3),np.uint8))
    a=np.clip(d0/thr,0,1)
    alpha=np.where(er>0,1.0,m*a).astype(np.float32)
    wj=np.clip((t+ramp)/(2*ramp),0,1)
    alpha=alpha*wj
    fg=gc.copy()
    edge=(alpha>0.02)&(alpha<0.999)&(er==0)
    aa=np.clip(m*a,1e-3,1)
    fg[edge]=np.clip((gc[edge]-BGC*(1-aa[edge,None]))/aa[edge,None],0,255)
    return fg,alpha,m
def place(B, fg, alpha, side):
    H,W=B.shape[:2]; x0,y0,x1,y1=BOX[side]
    F=np.zeros((H,W,3),np.float32); A=np.zeros((H,W),np.float32)
    F[y0:y1,x0:x1]=fg; A[y0:y1,x0:x1]=alpha
    return F,A

def tone_match(fg, alpha, m, base, t, r0=0, r1=28, ref=(-45,-12), hand=(25,140), arm_mask_crop=None):
    """shift the hand's skin tone (Lab) so it matches the forearm just above the junction, ramped along the axis."""
    lab_fg=cv2.cvtColor(np.clip(fg,0,255).astype(np.uint8),cv2.COLOR_RGB2LAB).astype(np.float32)
    lab_b=cv2.cvtColor(np.clip(base,0,255).astype(np.uint8),cv2.COLOR_RGB2LAB).astype(np.float32)
    def skin(img): return ((img[...,0]-img[...,2])>45)&(img.max(-1)>110)
    er=cv2.erode(m.astype(np.uint8),np.ones((9,9),np.uint8))>0
    armm=arm_mask_crop if arm_mask_crop is not None else np.ones(t.shape,bool)
    arm_er=cv2.erode(armm.astype(np.uint8),np.ones((9,9),np.uint8))>0
    selr=skin(base)&arm_er&(t>ref[0])&(t<ref[1])
    selh=skin(fg)&er&(t>hand[0])&(t<hand[1])
    d=lab_b[selr].mean(0)-lab_fg[selh].mean(0)
    w=np.clip((t-r0)/(r1-r0),0,1)
    ink=np.clip((110-fg.max(-1))/70.0,0,1)
    k=(w*(1-ink))[...,None]
    lab2=lab_fg+d[None,None,:]*k
    out=cv2.cvtColor(np.clip(lab2,0,255).astype(np.uint8),cv2.COLOR_LAB2RGB).astype(np.float32)
    # keep the un-quantised original where nothing changes
    return np.where((k>0.001),out,fg), d

def full_layer(B, gpath, side, tone=False, flatten=0.0, top=-60, ramp=8):
    from finish_hand import finish
    H,W=B.shape[:2]; x0,y0,x1,y1=BOX[side]
    r=bare_layer(B,gpath,side)
    t=r['t']
    fg,a,m=hand_alpha(dict(r,t=t+(-top-ramp-6)*0+0),side,ramp=-top-6)  # silhouette extended up to t>top
    # hand_alpha applied a ramp around t=0 with width -top-6; rebuild the un-ramped alpha
    gw=r['gw']
    far=~cv2.dilate(r['hc'].astype(np.uint8),np.ones((61,61),np.uint8)).astype(bool)
    d0=np.abs(gw-np.median(gw[far&(gw.mean(-1)>180)],0)).max(-1)
    er=cv2.erode(m.astype(np.uint8),np.ones((3,3),np.uint8))
    alpha=np.where(er>0,1.0,m*np.clip(d0/40.0,0,1)).astype(np.float32)
    if tone:
        AM=np.load(RP+'gen/armsB_%s_M.npy'%side)>0.5
        fg,d=tone_match(fg,alpha,m,r['base'],t,arm_mask_crop=AM[y0:y1,x0:x1])
    if flatten>0:
        lab=cv2.cvtColor(np.clip(fg,0,255).astype(np.uint8),cv2.COLOR_RGB2LAB).astype(np.float32)
        skin=((fg[...,0]-fg[...,2])>40)&(m>0)
        Lc=lab[...,0].copy()
        v=skin.astype(np.float32)
        low=cv2.GaussianBlur(Lc*v,(0,0),7)/np.maximum(cv2.GaussianBlur(v,(0,0),7),1e-3)
        AM=np.load(RP+'gen/armsB_%s_M.npy'%side)>0.5
        refL=cv2.cvtColor(np.clip(r['base'],0,255).astype(np.uint8),cv2.COLOR_RGB2LAB).astype(np.float32)[...,0]
        sel=(t>-45)&(t<-12)&(cv2.erode(AM[y0:y1,x0:x1].astype(np.uint8),np.ones((9,9),np.uint8))>0)&((r['base'][...,0]-r['base'][...,2])>45)
        target=refL[sel].mean()
        w=np.clip(t/28.0,0,1)*skin
        lab[...,0]=Lc-flatten*w*(low-target)
        fg=np.where(skin[...,None],cv2.cvtColor(np.clip(lab,0,255).astype(np.uint8),cv2.COLOR_LAB2RGB).astype(np.float32),fg)
    F,A=place(B,fg,alpha,side)
    F2,A2=finish(F,A)
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    J,ax=junction(side)
    tt=(xx-J[0])*ax[0]+(yy-J[1])*ax[1]
    wj=np.clip((tt+ramp)/(2*ramp),0,1)
    return F2,A2*wj
