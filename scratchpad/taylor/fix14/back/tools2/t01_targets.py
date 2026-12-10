# symmetric target curves for the hem edge (clothed), the crescent tan line and the waist tan line (bare)
import sys, json; sys.path.insert(0,sys.path[0])
import numpy as np
from scipy.signal import savgol_filter
from scipy.interpolate import UnivariateSpline
c=828.5
g=json.load(open(sys.path[0]+'/../r2/geom_raw.json'))
G={k:{int(a):b for a,b in v.items()} for k,v in g.items()}
def series(d, xs):
    ks=np.array(sorted(d)); vs=np.array([d[k] for k in ks])
    return np.interp(xs, ks, vs)
from scipy.ndimage import median_filter
def smooth(xs, v, s):
    v=median_filter(np.asarray(v,float),size=9,mode='nearest')
    sp=UnivariateSpline(xs, v, s=s*len(xs)); return sp(xs)
xsL=np.arange(600,809)          # left x
# hem edges: drop the cuff-corner part (x<622 left, x>1035 right): the leg opening proper
xe=np.arange(622,807)
eL_raw=series(G['eL'],xe); eR_raw=series(G['eR'],2*c-xe)   # right mirrored onto left x
from scipy.signal import savgol_filter
def light(v): return savgol_filter(median_filter(np.asarray(v,float),size=5,mode='nearest'),9,2)
eLs=light(eL_raw); eRs=light(eR_raw)
E=0.5*(smooth(xe,eL_raw,1.0)+smooth(xe,eR_raw,1.0))
# taper: no change near the cuff corner (622-640) and in the crotch (794-806)
tap=np.clip((xe-622)/18,0,1)*np.clip((806-xe)/12,0,1); tap=tap*tap*(3-2*tap)
EL=eLs+(E-eLs)*tap; ER=eRs+(E-eRs)*tap      # final edges (ER on mirrored x)
# tan line (crescent bottom)
xt=np.arange(600,807)
tL_raw=series(G['tL'],xt); tR_raw=series(G['tR'],2*c-xt)
T=0.5*(smooth(xt,tL_raw,0.6)+smooth(xt,tR_raw,0.6))
# waist tan line: waistband top - 18 (both sides averaged)
xw=np.arange(660,829)
wbL=series(G['wb'],xw); wbR=series(G['wb'],2*c-xw)
wbA=median_filter(0.5*(wbL+wbR),size=11,mode='nearest')
keep=xw<798          # the belt loop (x 800-857) hides the waistband top there
sp=UnivariateSpline(xw[keep],wbA[keep],s=1.0*keep.sum(),k=3)
# continue to the centre with a flat tangent (the waist top is symmetric about c)
Wt=sp(xw)-18.0
x0=790; y0=float(sp(x0)); d0=float(sp.derivative()(x0))
# cubic Hermite from (x0,y0,d0) to (c, yc, 0) with yc chosen to keep the curvature small
yc=y0+d0*(c-x0)/2
t=(xw-x0)/(c-x0); h00=2*t**3-3*t**2+1; h10=t**3-2*t**2+t; h01=-2*t**3+3*t**2
herm=h00*y0+h10*(c-x0)*d0+h01*yc
Wt=np.where(xw>x0,herm-18.0,Wt)
out=dict(c=c,xe=xe.tolist(),eLs=eLs.tolist(),eRs=eRs.tolist(),EL=EL.tolist(),ER=ER.tolist(),
         xt=xt.tolist(),T=T.tolist(),tL=tL_raw.tolist(),tR=tR_raw.tolist(),xw=xw.tolist(),Wt=Wt.tolist(),
         wl_old=series(G['wl'],xw).tolist())
json.dump(out,open(sys.path[0]+'/../r2/targets.json','w'))
for i in range(0,len(xe),12): print('hem',xe[i],round(eLs[i],1),round(eRs[i],1),'->',round(EL[i],1),round(ER[i],1))
for i in range(0,len(xt),12): print('tan',xt[i],round(tL_raw[i],1),round(tR_raw[i],1),'->',round(T[i],1))
for i in range(0,len(xw),10): print('waist',xw[i],round(out['wl_old'][i],1),'->',round(Wt[i],1))

for nm,xx_,yy_ in (('EL',xe,EL),('ER',xe,ER),('T',xt,T),('Wt',xw,Wt)):
    d2=np.abs(np.diff(yy_,2)); print(nm,'max |d2| %.3f at x=%d'%(d2.max(),xx_[1:-1][d2.argmax()]))
