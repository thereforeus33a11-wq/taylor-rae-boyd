import numpy as np, sys
from scipy.optimize import brentq
sys.path.insert(0,'tools')
from curves import Curves
C=Curves()
def sst(a,b,v):
    t=np.clip((np.asarray(v,float)-a)/(b-a),0,1); return t*t*(3-2*t)
def build(XK,yp,yc,dx=0.05,tr=(0,14)):
    t=C.v14['top']; xv=C.xv
    y0=float(np.interp(XK,xv,t)); s0=float((np.interp(XK+2,xv,t)-np.interp(XK-2,xv,t))/4)
    k=s0*s0/(2*(y0-yp)); xp=XK-s0/k
    xs=np.arange(XK,800+1e-9,dx)
    def integ(cM):
        c=k+(cM-k)*sst(xp+tr[0],xp+tr[1],xs)
        s=s0+np.concatenate([[0],np.cumsum((c[1:]+c[:-1])/2*dx)])
        y=y0+np.concatenate([[0],np.cumsum((s[1:]+s[:-1])/2*dx)])
        return y,s,c
    cM=brentq(lambda m: integ(m)[0][-1]-yc,-0.05,0.05)
    y,s,c=integ(cM)
    return xs,y,s,k,cM,xp,y0,s0
for XK in (664,668,672,676):
    xs,y,s,k,cM,xp,y0,s0=build(XK,604.8,613.0)
    print(XK,'y0 %.2f s0 %.3f k %.4f (r %.0f) cM %.4f xp %.1f'%(y0,s0,k,1/k,cM,xp), ' '.join('%d:%.1f'%(x,np.interp(x,xs,y)) for x in (672,680,690,700,709,712,720,730,740,760,780,800)), 's800 %.3f'%s[-1])
    print('    v14 ', ' '.join('%d:%.1f'%(x,np.interp(x,C.xv,C.v14['top'])) for x in (672,680,690,700)))
