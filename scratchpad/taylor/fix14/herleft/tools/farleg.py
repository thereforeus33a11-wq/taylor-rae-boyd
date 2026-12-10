"""hide the far leg's thin sliver along the near thigh/knee/shin (DECISIONS E); the far shin line emerges from
behind the near shin at the lower shin and is unchanged from there down (ankle, far foot)."""
import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/herleft/tools')
from lib14 import *
from lib import _g1d
BGC=np.array([201,201,201],np.float32)
Y0,YE,Y1=1385,2050,2150     # start of the hide, emergence point of the far shin line, end of the reshaped zone
TH=105
def runs_of(Lrow,x0,thr=80):
    xs=np.nonzero(Lrow<thr)[0]
    if not len(xs): return []
    return [(x0+r[0],x0+r[-1]) for r in np.split(xs,np.nonzero(np.diff(xs)>1)[0]+1) if Lrow[r].min()<66]
def crossings(L,y,a,b):
    lc=a-0.5; rc=b+0.5
    for k in range(a,a-4,-1):
        if L[y,k]<TH<=L[y,k-1]: lc=k-1+(L[y,k-1]-TH)/max(L[y,k-1]-L[y,k],1)+0.5; break
    for k in range(b,b+4):
        if L[y,k]<TH<=L[y,k+1]: rc=k+(TH-L[y,k])/max(L[y,k+1]-L[y,k],1)+0.5; break
    return lc,rc
def measure(K):
    L=lum(K); ys=np.arange(Y0-20,Y1+40); R=[];Wd=[];fl=[];fc=[];lcs=[]
    for y in ys:
        rr=runs_of(L[y,680:880],680)
        if not rr: R.append(np.nan);Wd.append(np.nan);fl.append(np.nan);fc.append(np.nan);lcs.append(np.nan); continue
        two=len(rr)>=2 and rr[1][0]-rr[0][1]<=24
        near=rr[1] if two else rr[0]
        lc,rc=crossings(L,y,near[0],near[1])
        R.append(rc); Wd.append(rc-lc if two else np.nan); lcs.append(lc if two else np.nan)
        if two:
            flc,frc=crossings(L,y,rr[0][0],rr[0][1]); fcv=0.5*(flc+frc)-0.5
        fl.append(rr[0][0] if two else np.nan); fc.append(fcv if two else np.nan)
    R=np.array(R,np.float32); Wd=np.array(Wd,np.float32)
    ok=~np.isnan(R); R=np.interp(ys,ys[ok],R[ok])
    sm=_g1d(R,3.0)
    for it in range(3):
        bad=np.abs(R-sm)>1.2; R2=R.copy(); R2[bad]=sm[bad]; sm=_g1d(R2,3.0)
    wd=np.nanmedian(Wd)
    # the far line centre: sub-pixel and smoothed (the integer-run midpoint drew a 0.5 px staircase)
    fc=np.array(fc,np.float32); okf=~np.isnan(fc)
    if okf.sum()>4:
        fi=np.interp(ys,ys[okf],fc[okf]); fs=_g1d(fi,2.5); fc=np.where(okf,fs,np.nan).astype(np.float32)
    return ys,sm,float(wd),np.array(fl,np.float32),fc,np.array(lcs,np.float32)
def apply(K, log=True):
    out=K.copy(); ys,rc,WN,fl,fc,lcs=measure(K)
    WN=max(WN,3.2)
    xn=rc-WN/2
    yi=lambda y:int(y-ys[0])
    new=out.copy(); paint=np.zeros((H,W),np.float32)
    def prof(y):   # ease-out separation of the far shin line, 0 at YE .. 1 at Y1
        t=np.clip((y-YE)/(Y1-YE),0,1); return 1-(1-t)**2
    def wfar(y): return 3.0*np.clip((y-YE)/22.0,0,1)
    for y in range(Y0,Y1+20):
        i=yi(y)
        right=int(np.floor(xn[i]-WN/2+0.5))
        left=int(np.floor(xn[i]-30))
        if y<YE:
            new[y,left:right]=BGC; paint[y,left:right]=1
        else:
            s=prof(y); fcur=fc[i]; wfn=wfar(y)
            nl=xn[i]-WN/2                       # near line left edge
            xfn=nl-wfn/2-s*(nl-wfn/2-fcur)      # new far line centre
            lsrc=lcs[i] if not np.isnan(lcs[i]) else nl
            a_s,b_s=fcur+2.5,lsrc-1.2; a_t,b_t=xfn+wfn/2+0.5,nl-0.3
            row=K[y].copy()
            for x in range(left,right+1):
                if x<xfn-wfn/2-1.0: new[y,x]=BGC
                elif y>=Y1: new[y,x]=row[x]
                elif x>=a_t and b_t-a_t>0.5:
                    u=np.clip((x-a_t)/(b_t-a_t),0,1); sx=a_s+u*(b_s-a_s); x0_=int(np.floor(sx)); fr=sx-x0_
                    new[y,x]=row[x0_]*(1-fr)+row[x0_+1]*fr
                else: new[y,x]=row[int(round(fcur+3))]
                paint[y,x]=1
    ysn=np.arange(Y0,Y1+20,dtype=np.float32)
    ln=stroke(np.stack([xn[[yi(y) for y in ysn.astype(int)]],ysn],1),WN)
    ys2=np.arange(YE,Y1+21,dtype=np.float32)
    xf2=[];wf2=[]
    for y in ys2:
        i=yi(int(y)); nl=xn[i]-WN/2; wfn=wfar(y); s=prof(y)
        xf2.append(nl-wfn/2-s*(nl-wfn/2-fc[i])); wf2.append(max(wfn,0.01))
    lf=stroke(np.stack([np.array(xf2),ys2],1),np.array(wf2))
    new=new*(1-ln[...,None])+INK*ln[...,None]
    new=new*(1-lf[...,None])+INK*lf[...,None]
    w=np.maximum(paint,np.maximum(ln,lf))
    w[:Y0]=0; w[Y1+20:]=0
    for k in range(6): w[Y0+k]*=k/6
    for k in range(8): w[Y1+12+k]*=1-k/8
    out=out*(1-w[...,None])+new*w[...,None]
    if log: print('farleg: near width',round(WN,2),'near x@1500',round(float(xn[yi(1500)]),1),'@2000',round(float(xn[yi(2000)]),1))
    return out
