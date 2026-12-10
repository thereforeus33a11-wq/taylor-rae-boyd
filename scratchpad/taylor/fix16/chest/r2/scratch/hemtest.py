import numpy as np
from scipy.optimize import brentq
def sst(a,b,v):
    t=np.clip((np.asarray(v,float)-a)/(b-a),0,1); return t*t*(3-2*t)
def build(XK,y0,s0,c0,ramp,yt_x,yt,yc,dx=0.05,trans=(6,10)):
    xs=np.arange(XK,800+1e-9,dx)
    def integ(cL,cM,xp):
        c=c0+(cL-c0)*sst(XK,XK+ramp,xs)
        c=c+(cM-c)*sst(xp-trans[0],xp+trans[1],xs)
        s=s0+np.concatenate([[0],np.cumsum((c[1:]+c[:-1])/2*dx)])
        y=y0+np.concatenate([[0],np.cumsum((s[1:]+s[:-1])/2*dx)])
        return y,s,c
    xp=712.0; cM=0.002
    for it in range(30):
        f=lambda cL: np.interp(yt_x,xs,integ(cL,cM,xp)[0])-yt
        cL=brentq(f,0.001,0.08)
        g=lambda cM_: integ(cL,cM_,xp)[0][-1]-yc
        cM=brentq(g,-0.01,0.05)
        y,s,c=integ(cL,cM,xp)
        xp_new=float(np.interp(0,s,xs)) if s[-1]>0 else 790
        if abs(xp_new-xp)<1e-3: break
        xp=xp_new
    return xs,y,s,c,cL,cM,xp
for XK,y0,s0 in ((672,616.23,-0.61),(676,613.92,-0.556),(682,610.68,-0.519)):
    for ramp in (8,14):
        xs,y,s,c,cL,cM,xp=build(XK,y0,s0,0.006,ramp,711.0,604.9,613.0)
        print(XK,ramp,'cL %.4f (r %.0f) cM %.4f xp %.1f ymin %.2f'%(cL,1/cL,cM,xp,y.min()), ' '.join('%d:%.1f'%(x,np.interp(x,xs,y)) for x in (676,680,684,690,700,709,712,720,730,740,760,780,800)), 'slope800 %.3f'%s[-1])
