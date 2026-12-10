import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v5/fix/legs')
from common import *
inp = sys.argv[1] if len(sys.argv)>1 else 's2.png'; outn = sys.argv[2] if len(sys.argv)>2 else 's3.png'
src=load(W+inp); out=src.copy(); H,Wd=src.shape[:2]
GROUND=2415.0; R=30.0
def ss(u): u=np.clip(u,0,1); return u*u*(3-2*u)
def make_f(y0,s1):
    t=np.arange(y0,H+1,0.01)
    s=1-(1-s1)*ss((t-y0)/R)
    f=y0+np.concatenate([[0],np.cumsum((s[1:]+s[:-1])/2*0.01)])
    return t,s,f
def solve_s1(y0,bottom):
    lo,hi=0.3,1.0
    for _ in range(50):
        m=(lo+hi)/2; t,s,f=make_f(y0,m)
        if np.interp(bottom,t,f)>GROUND: hi=m
        else: lo=m
    return (lo+hi)/2
def lanczos(x,a=3):
    x=np.asarray(x,float); r=np.sinc(x)*np.sinc(x/a); r[np.abs(x)>=a]=0; return r
def resample_band(img, x0, x1, y0, s1):
    t,s,f=make_f(y0,s1)
    reg=img[:, x0:x1]
    res=reg.copy()
    for yo in range(int(y0), H):
        ys=np.interp(yo, f, t)            # source position of this output row
        if ys>H-1+3: res[yo]=np.nan; continue
        sc=np.interp(ys, t, s)            # local scale
        k=min(1.0,sc)
        rad=3.0/k
        idx=np.arange(int(np.floor(ys-rad)), int(np.ceil(ys+rad))+1)
        w=lanczos((idx-ys)*k); 
        ok=(idx>=0)&(idx<H); 
        if w[ok].sum()<=0: res[yo]=np.nan; continue
        idxc=np.clip(idx,0,H-1)
        # rows beyond canvas: treat as background via clipping (bg there)
        res[yo]=np.tensordot(w/w.sum(), reg[idxc], axes=(0,0))
    return res
cfg={'L':(540,800,2250.0,2506),'R':(800,1160,2265.0,2497)}
for k,(x0,x1,y0,bot) in cfg.items():
    s1=solve_s1(y0,bot); t,s,f=make_f(y0,s1)
    print(k,'s1=%.4f'%s1,'bottom->%.2f'%np.interp(bot,t,f), 'toes 2467->%.1f 2456->%.1f'%(np.interp(2467,t,f),np.interp(2456,t,f)), 'strap 2352->%.1f 2340->%.1f'%(np.interp(2352,t,f),np.interp(2340,t,f)))
    comp=resample_band(src,x0,x1,int(y0),s1)
    reg=src[:,x0:x1]
    nonbg=(np.abs(reg-202).max(-1)>8); nonbg[:int(y0)]=False
    fold=cv2.dilate(nonbg.astype(np.uint8),np.ones((7,7),np.uint8))>0; fold[:int(y0)]=False
    # compress the mask the same way
    full=np.zeros((H,Wd,3)); full[:,x0:x1]=nonbg[...,None]
    mk=np.ascontiguousarray(resample_band(full, x0, x1, int(y0), s1)[...,0])
    mk=np.nan_to_num(mk)
    fnew=cv2.dilate((mk>0.02).astype(np.uint8),np.ones((7,7),np.uint8))>0; fnew[:int(y0)]=False
    K=450 if x0>=800 else -500
    bg=src[:, x0+K:x1+K]
    comp=np.where(np.isnan(comp),bg,comp)
    res=np.where(fnew[...,None],comp,np.where(fold[...,None],bg,reg))
    out[:,x0:x1]=np.clip(res,0,255)
save(out,W+outn)
d=(np.round(out)!=np.round(src)).any(-1); yy,xx=np.where(d); print('changed',d.sum(),'bbox',xx.min(),xx.max(),yy.min(),yy.max())
