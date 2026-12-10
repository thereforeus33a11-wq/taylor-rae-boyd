"""pubic tuft in profile, herleft. Same wisp layout as the her-right view (same seed and rules, mirrored), placed
on this view's own measured mons contour and groin crease. Work is done in mirrored coordinates u = 1663 - x."""
import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/herleft/tools')
from lib14 import *
from lib import _g1d
CORE=np.array([0xE4,0xD0,0xAA],np.float32); EDGE=np.array([0xC4,0xA8,0x86],np.float32)
MX=W-1
def measure(b):
    L=lum(b); cy=[]; cx=[]; ry=[]; rx=[]
    for y in range(1012,1192,2):
        r=np.nonzero(L[y,650:740]<70)[0]
        if not len(r): continue
        rr=np.split(r,np.nonzero(np.diff(r)>1)[0]+1); cen=[]
        for q in rr:
            lo=650+q[0]-1; hi=650+q[-1]+2; w=np.clip(130-L[y,lo:hi],0,None)
            cen.append(lo+(w*np.arange(hi-lo)).sum()/w.sum()+0.5)
        cy.append(y); cx.append(cen[0])
        if len(cen)>1 and y>=1088 and cen[1]-cen[0]>3: ry.append(y); rx.append(cen[1])
    cx=_g1d(np.array(cx,np.float32),1.5)
    ry=[1080,1086]+ry; rx=[713.2,712.2]+rx
    return np.array(cy,np.float32),cx,np.array(ry,np.float32),np.array(rx,np.float32)
def layout(cy,cx,ry,rx):
    ct=np.stack([cy,MX-cx],1); cr=np.stack([ry,MX-rx],1)
    xct=lambda y: np.interp(y,ct[:,0],ct[:,1])
    xcr=lambda y: np.interp(y,cr[:,0],cr[:,1],left=940)
    rng=np.random.default_rng(7321)
    def depth(y): return np.interp(y,[1046,1070,1110,1164],[10,16,12,4])
    WS=[]
    def add(y0,d0,ln,th,wb,amp,k,ph,bend,al): WS.append(dict(y0=y0,d0=d0,ln=ln,th=th,wb=wb,amp=amp,k=k,ph=ph,bend=bend,al=al))
    def rc(): return dict(wb=rng.uniform(1.05,1.35),amp=rng.uniform(0.6,1.4),k=rng.uniform(0.9,1.7),ph=rng.uniform(0,6.28),
                          bend=rng.uniform(-1.6,1.6),al=rng.uniform(0.82,1.0))
    for y0,d0 in [(1047,3.0),(1049,7.5),(1051,11.5),(1053,4.5),(1055,8.5),(1057,2.5),(1052,14.0)]:
        add(y0+rng.uniform(-0.6,0.6),d0+rng.uniform(-0.5,0.5),rng.uniform(12,16),np.radians(rng.uniform(-8,12)),**rc())
    n=0
    while n<34:
        y0=rng.uniform(1056,1158)
        if rng.uniform()>depth(y0)/16: continue
        d0=1.8+depth(y0)*rng.uniform()**1.5
        if y0>=1084 and xct(y0)-d0<xcr(y0)+3.5: continue
        th=np.radians(rng.uniform(-12,10)+np.interp(y0,[1056,1160],[2,-8]))
        ln=rng.uniform(11,18)*np.interp(y0,[1056,1160],[1.0,0.65])
        add(y0,d0,ln,th,**rc()); n+=1
    for y0 in np.linspace(1062,1150,9)+rng.uniform(-3,3,9):
        add(y0,rng.uniform(1.6,3.6),rng.uniform(10,14),np.radians(rng.uniform(16,30)),**rc())
    def curve(w):
        x0=xct(w['y0'])-w['d0']; t=np.linspace(0,1,int(w['ln']*4)+2)
        dirv=np.array([np.sin(w['th']),np.cos(w['th'])]); nrm=np.array([dirv[1],-dirv[0]])
        off=w['amp']*np.sin(np.pi*w['k']*t+w['ph'])-w['amp']*np.sin(w['ph'])*(1-t)+w['bend']*t*t
        pts=np.array([x0,w['y0']])[None]+t[:,None]*w['ln']*dirv[None]+off[:,None]*nrm[None]
        return pts,t
    for w in WS:
        for _ in range(40):
            pts,t=curve(w)
            past=pts[:,0]-(xct(pts[:,1])+1.6)
            lo=pts[:,0]-(xcr(pts[:,1])+1.5); lo[pts[:,1]<1084]=99
            if past.max()<=4.0 and pts[-1,1]<=1168 and lo.min()>=0: break
            if past.max()>4.0: w['th']-=np.radians(2.0)
            if lo.min()<0: w['th']+=np.radians(2.0)
            if pts[-1,1]>1168: w['ln']*=0.9
    out=[]
    for w in WS:
        pts,t=curve(w); p=pts.copy(); p[:,0]=MX-p[:,0]       # back to herleft x
        out.append((p,t,w))
    return out
def render(img, wisps, clipfn=None, Lref=None):
    out=img.copy()
    for pts,t,w in wisps:
        x0,x1=int(pts[:,0].min()-3),int(pts[:,0].max()+4); y0,y1=int(pts[:,1].min()-3),int(pts[:,1].max()+4)
        gy,gx=np.mgrid[y0:y1,x0:x1]
        P=np.stack([gx.ravel()+0.5,gy.ravel()+0.5],1).astype(np.float32)
        d=np.sqrt(((P[:,None,:]-pts[None,:,:])**2).sum(-1)); j=d.argmin(1); dm=d[np.arange(len(P)),j]
        tt=t[j]; wd=w['wb']*(1-tt)**0.75+0.28*tt
        fade=np.clip(tt/0.14,0,1); fade=fade*fade*(3-2*fade)
        ce=np.clip((wd+0.9)/2+0.5-dm,0,1)*fade*0.80*w['al']
        cc=np.clip(wd/2+0.5-dm,0,1)*fade*w['al']
        ce=ce.reshape(y1-y0,x1-x0); cc=cc.reshape(y1-y0,x1-x0)
        if Lref is not None:
            k=np.where(Lref[y0:y1,x0:x1]<110,0.45,1.0); ce*=k; cc*=k
        if clipfn is not None:
            m=clipfn(gx+0.5,gy+0.5); ce*=m; cc*=m
        sub=out[y0:y1,x0:x1]
        sub=sub*(1-ce[...,None])+EDGE*ce[...,None]
        sub=sub*(1-cc[...,None])+CORE*cc[...,None]
        out[y0:y1,x0:x1]=sub
    return out
def waist_edge(c, x0=678, x1=716):
    """upper edge of the clothed waistband's top outline: sub-pixel row per column (L crosses 120 going down)"""
    L=lum(c); xs=[]; ys=[]
    for x in range(x0,x1):
        col=L[1020:1080,x]
        r=np.nonzero(col<60)[0]
        if not len(r): continue
        y=1020+r[0]
        e=y-1+(L[y-1,x]-120)/max(L[y-1,x]-L[y,x],1)+0.5
        xs.append(x); ys.append(e)
    k=np.polyfit(xs,ys,2)
    return k,np.array(xs),np.array(ys)
