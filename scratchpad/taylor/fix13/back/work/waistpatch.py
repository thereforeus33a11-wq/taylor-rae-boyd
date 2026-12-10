"""Two short waist-outline stretches where the regenerated base broke the body line under the hair tips
(her left ~(690,845), her right ~(968,862)); the geometry there is identical to v12, so the outline strip is taken
from v12 (clothed or bare) before the rim recolour runs. Narrow, feathered strip; skin side limited to 5 px (band)."""
from common import *
V12C='/home/user/kyoko-agent/taylor/back_v12.png'
V12B='/home/user/kyoko-agent/taylor/bare_v12/back_bare.png'
def sm(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def waist_patch(I,bare):
    V=load(V12B if bare else V12C)
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    m=np.zeros((H,W),np.float32)
    # her left: line centre from v12, bg to the left, skin to the right
    for y in range(816,872):
        d=np.nonzero(V[y,686:700].mean(1)<90)[0]
        if len(d)==0: continue
        xc=686+d.mean()
        wy=sm(816,826,y)*(1-sm(862,872,y))
        x=xx[y]; m[y]=np.maximum(m[y],((x>=xc-7)&(x<=xc+5))*wy)
    # her right: junction of the hair tip with the body line; skin to the left, bg to the right
    box=(xx>=961)&(xx<=981)&(yy>=840)&(yy<=880)
    wy=sm(840,846,yy)*(1-sm(872,880,yy))
    m=np.maximum(m,box*wy)
    m=cv2.GaussianBlur(m,(0,0),1.0)
    return I*(1-m[...,None])+V*m[...,None], m

def junction_band(I):
    """Her-right waist: the blue-grey band starts where the hair tip joins the body line (~y 850); taper it in over
    ~16 rows instead of the abrupt start, and clear the pale specks in the skin beside the hair-tip line above it."""
    from rimfix import nblur
    out=I.copy(); l=I.mean(2); rb=I[...,0]-I[...,2]
    yy,xx=np.mgrid[0:H,0:W]
    box=(xx>=955)&(xx<=968)&(yy>=824)&(yy<=850)
    bad=box&(rb<80)&(l>110)
    bad=cv2.dilate(bad.astype(np.uint8),np.ones((3,3),np.uint8))>0
    bad&=box&(l>100)
    good=box&~bad&(rb>80)&(l>100)
    big=(xx>=948)&(xx<=968)&(yy>=816)&(yy<=856)&(rb>80)&(l>100)&~bad
    f=nblur(I,big,1.5); out[bad]=f[bad]
    def inner(y):
        d=np.nonzero(l[y,955:990]<90)[0]; return 955+d.min() if len(d) else None
    rows=range(868,875); P=[]
    for y in rows:
        xi=inner(y); P.append([I[y,xi-k] for k in range(1,10)])
    P=np.mean(np.array(P),0)       # P[k-1] = colour k px inside the line
    W0=int(np.sum(P[:,2]>P[:,0]))
    # taper the band start: trim the existing band to w(y) (band pixels beyond it go back to skin) and, in the rows
    # just under the junction where no band exists yet, paint a thin one from the band profile measured below
    sk=(xx>=940)&(xx<=975)&(yy>=838)&(yy<=885)&(rb>70)&(l>100)
    f2=nblur(out,sk,2.5)
    for y in range(846,870):
        xi=inner(y)
        if xi is None: continue
        bl=[k for k in range(1,13) if rb[y,xi-k]<60]
        We=max(bl) if (len(bl) and y>=858) else W0
        w=We*sm(850,868,y)
        for k in range(1,13):
            x=xi-k; cov=float(np.clip(w-(k-1),0,1)); blue=rb[y,x]<60
            if blue: c=I[y,x]
            else:
                kp=1+(k-1)*(W0-1)/max(w-1,1.0); i0=int(np.floor(kp))-1; t=kp-1-i0
                c=P[min(i0,W0-1)]*(1-t)+P[min(i0+1,W0-1)]*t
            base=f2[y,x] if blue or rb[y,x]<75 else I[y,x]
            if cov<=0 and not blue: continue
            out[y,x]=base*(1-cov)+c*cov
    return out,int(bad.sum()),W0
