"""gluteal fold (review: pale wedge -> v14 fold fix). Two follow-ups:
 - the harmonic fill above the crease picked up the old lavender rim's tint (grey-mauve triangle):
   keep its luminance, give it the chroma of the clean skin beside it (a warm, darker fold shadow)
 - the rim band's inner edge below the fold tapers in 1 px steps: re-sample each row so the edge follows a
   smooth curve (ink untouched)"""
import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/herleft/tools')
from lib14 import *
from lib import _g1d
def fold_chroma(c, x0=936, x1=970, y0=1276, y1=1326, log=True):
    L=lum(c); o=c.copy(); n=0
    dk=cv2.distanceTransform((L>=60).astype(np.uint8),cv2.DIST_L2,3)
    dr=cv2.distanceTransform((L<=155).astype(np.uint8),cv2.DIST_L2,3)
    for y in range(y0,y1):
        ref=c[y,920:934].mean(0); Lr=lum(ref[None,None])[0,0]
        for x in range(x0,x1):
            p=c[y,x]; Lp=L[y,x]
            if Lp<70 or Lp>150 or dk[y,x]<3.0 or dr[y,x]<2.0: continue
            tint=(p[2]-p[0])-(ref[2]-ref[0])
            if tint<=2: continue
            k=float(np.clip((tint-2)/6.0,0,1))
            new=ref*(Lp/max(Lr,1))
            o[y,x]=p*(1-k)+new*k; n+=1
    if log: print('fold chroma px',n)
    return o
def rim_edge(c, y0=1299, y1=1346, xlo=950, xhi=976, sig=4.0, log=True):
    L=lum(c); ys=np.arange(y0,y1); ks=[]; es=[]
    for y in ys:
        r=np.nonzero(L[y,xlo:xhi]<100)[0]; k=xlo+r[0]
        # rim inner edge: scan left from the ink for the crossing of the skin/rim mid level
        sk=np.median(L[y,k-18:k-12]); rm=np.max(L[y,k-6:k]); mid=0.5*(sk+rm)
        x=k-1
        while x>k-14 and L[y,x-1]>=mid: x-=1
        e=x-1+(mid-L[y,x-1])/max(L[y,x]-L[y,x-1],1e-3)+0.5   # sub-pixel boundary
        ks.append(k); es.append(e)
    es=np.array(es,np.float32)
    # one smooth taper from the cusp to the full rim width (power curve between the measured end values)
    ya,yb=y0+1,1336
    ea=float(np.mean(es[:3])); eb=float(np.mean(es[(ys>=yb-2)&(ys<=yb+2)]))
    tgt=es.copy(); m=(ys>=ya)&(ys<=yb)
    tgt[m]=eb+(ea-eb)*((yb-ys[m])/float(yb-ya))**1.5
    tgt[ys<ya]=es[ys<ya]
    if log: print('rim edge measured',np.round(es[::3],1).tolist())
    o=c.copy(); X=np.arange(W,dtype=np.float32)
    for y,k,e,t in zip(ys,ks,es,tgt):
        A=min(e,t)-9.0; K=k-1.0
        xs=np.arange(int(A),int(K)+1,dtype=np.float32)+0.0
        src=np.where(xs<=t, A+(xs-A)*(e-A)/max(t-A,1e-3), e+(xs-t)*(K-e)/max(K-t,1e-3))
        src=np.where((xs<A)|(xs>K),xs,src)
        for ch in range(3): o[y,xs.astype(int),ch]=np.interp(src,X,c[y,:,ch])
    if log: print('rim edge max shift',round(float(np.abs(tgt-es).max()),2))
    return o
