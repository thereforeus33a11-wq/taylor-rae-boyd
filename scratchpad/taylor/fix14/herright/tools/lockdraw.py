from reink import *
CREAM=np.array([236,213,178],np.float32); KHAKI=np.array([186,152,118],np.float32)
HIL=np.array([252,247,236],np.float32); STRAND=np.array([150,112,80],np.float32)
SKSH=np.array([191,119,96],np.float32)
def arc_resample(pts,N):
    c=catmull([tuple(p) for p in pts],n=30); c=np.asarray(c,np.float32)
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; s=np.linspace(0,d[-1],N)
    return np.c_[np.interp(s,d,c[:,0]),np.interp(s,d,c[:,1])].astype(np.float32)
def comp(img,col,a):
    a=np.clip(a,0,1)[...,None]; return img*(1-a)+np.asarray(col,np.float32)*a
def draw_lock(img, E1p, E2p, mode='clothed', topfade=(215,245), brim=None, N=400):
    E1=arc_resample(E1p,N); E2=arc_resample(E2p,N)
    u=np.linspace(0,1,N)[:,None]
    out=img.copy()
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    def ribbon(t0,t1):
        A=E1+(E2-E1)*np.broadcast_to(t0,(N,1)); Bq=E1+(E2-E1)*np.broadcast_to(t1,(N,1))
        return poly(np.vstack([A,Bq[::-1]]))
    P=ribbon(0.0,1.0)
    # vertical fade (bare: lock grows out of the bangs; clothed: hidden under the brim)
    if mode=='bare':
        vf=np.clip((yy-topfade[0])/(topfade[1]-topfade[0]),0,1)
    else:
        vf=np.ones((H,W),np.float32)
        if brim is not None: vf=(yy>brim(xx)).astype(np.float32); vf=cv2.GaussianBlur(vf,(0,0),0.5)
    # --- cast shadow on the skin below the lock's lower edge (on the cheek) ---
    sk=np.clip((skinness(img)-0.4)/0.4,0,1)*(lum(img)>70)
    n2=np.gradient(E2,axis=0); n2=np.stack([n2[:,1],-n2[:,0]],1); n2/=np.maximum(np.linalg.norm(n2,axis=1,keepdims=True),1e-6)
    # make the normal point away from E1
    if ((E1-E2)*n2).sum()>0: n2=-n2
    sw=np.clip((u[:,0]-0.38)/0.08,0,1)*np.clip((1-u[:,0])/0.12,0,1)*6.0
    S=poly(np.vstack([E2,(E2+n2*sw[:,None])[::-1]]))
    S=cv2.GaussianBlur(S,(0,0),0.6)*sk
    out=out*(1-0.85*S[...,None])+(img*np.array([0.86,0.77,0.76],np.float32))*(0.85*S[...,None])
    # --- fill ---
    fill=P.copy()
    lockimg=np.broadcast_to(CREAM,(H,W,3)).astype(np.float32).copy()
    # shadow along E1 (underside): thin on the upper vertical part, wider on the sweep
    t_sh=np.clip(0.18+0.22*np.clip((u-0.40)/0.25,0,1),0,0.42)
    SH=ribbon(np.zeros((N,1)),t_sh)
    lockimg=comp(lockimg,KHAKI,SH)
    # soft-ish mid tone transition (one cel step, AA only)
    # white highlight streak near E2
    hc=E1+(E2-E1)*0.74
    hw=np.interp(np.linspace(0,1,N),[0,0.18,0.30,0.62,0.80,1],[0,0,2.2,2.0,0.6,0])
    HL=stroke(hc,hw)
    lockimg=comp(lockimg,HIL,HL*0.95)
    # inner strand lines
    for t,a0,a1,wd in [(0.42,0.10,0.92,0.9),(0.60,0.30,0.80,0.7)]:
        sc=E1+(E2-E1)*t
        sw_=np.interp(np.linspace(0,1,N),[0,a0,a0+0.05,a1-0.08,a1,1],[0,0,wd,wd,0,0])
        lockimg=comp(lockimg,STRAND,stroke(sc,sw_)*0.85)
    a=fill*vf
    out=out*(1-a[...,None])+lockimg*a[...,None]
    # --- outlines ---
    w1=np.interp(np.linspace(0,1,N),[0,0.5,0.85,1],[2.7,2.6,1.6,0.5])
    w2=np.interp(np.linspace(0,1,N),[0,0.5,0.85,1],[2.9,2.8,1.8,0.5])
    O=np.maximum(stroke(E1,w1),stroke(E2,w2))*vf
    out=comp(out,INK,O)
    return out, P*vf
