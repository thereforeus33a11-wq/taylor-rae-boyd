import sys; sys.path.insert(0,'tools')
import numpy as np
from lib14 import lum, load
from lib import _g1d
img=load(sys.argv[1]); L=lum(img)
def edge_left(y,x0=600,x1=1000,thr=100):
    r=np.nonzero(L[y,x0:x1]<thr)[0]
    if not len(r): return np.nan
    a=x0+r[0]; return a-1+(L[y,a-1]-thr)/max(L[y,a-1]-L[y,a],1e-3)+0.5
def edge_right(y,x0=1120,x1=880,thr=100):
    seg=L[y,x1:x0][::-1]; r=np.nonzero(seg<thr)[0]
    if not len(r): return np.nan
    a=x0-1-r[0]; return a+1-(L[y,a+1]-thr)/max(L[y,a+1]-L[y,a],1e-3)+0.5
for name,f,ys in (('front',edge_left,range(560,2250)),('back',edge_right,range(890,2250))):
    e=np.array([f(y) for y in ys]); ys=np.array(list(ys))
    ok=~np.isnan(e)
    # smooth within continuous runs (skip big jumps = different parts)
    res=np.zeros_like(e)
    sm=e.copy(); 
    for i in range(len(e)):
        lo=max(0,i-4); hi=min(len(e),i+5); w=e[lo:hi]; w=w[~np.isnan(w)]
        if len(w)>=5 and np.ptp(w)<12: sm[i]=np.polyval(np.polyfit(np.arange(len(w)),w,2),i-lo) if False else np.median(w)
    d2=np.full(len(e),np.nan)
    d2[1:-1]=e[2:]-2*e[1:-1]+e[:-2]
    bad=[(int(ys[i]),round(float(e[i]),2),round(float(d2[i]),2)) for i in range(1,len(e)-1) if ok[i] and abs(d2[i])>float(sys.argv[2]) and abs(d2[i])<8]
    print(name,'rows with 2nd diff >1.1:',len(bad)); print('  ',bad[:80])
