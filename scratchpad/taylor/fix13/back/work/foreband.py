"""Forearm / hand silhouette bands below y~980: the global rim pass stops there (hands were excluded), so three forearm
edges had the blue-grey band end abruptly mid-forearm. Continue each band along its own silhouette line."""
from common import *
from rimfix import nblur, FILL_L, FILL_D, E_INK
def sm(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def find_runs(I,y0,y1,side,x0,x1):
    """per row: the silhouette ink run on the given side (side='R': skin left of the line, bg right)"""
    l=I.mean(2); sat=I.max(2)-I.min(2); R,G,B_=I[...,0],I[...,1],I[...,2]
    runs={}
    for y in range(y0,y1):
        xs=range(x1-1,x0-1,-1) if side=='R' else range(x0,x1)
        a=None
        for x in xs:
            if l[y,x]<100: a=x; break
            if not (sat[y,x]<40): break   # must reach the line through background/AA only
        if a is None: continue
        b=a; st=-1 if side=='R' else 1
        while l[y,b+st]<100: b+=st
        runs[y]=(min(a,b),max(a,b))
    return runs
def measure(I,runs,side,rows):
    R,B_=I[...,0],I[...,2]; out=[]
    for y in rows:
        if y not in runs: continue
        a,b=runs[y]; n=0
        xs=range(a-1,a-16,-1) if side=='R' else range(b+1,b+16)
        for x in xs:
            if B_[y,x]>R[y,x]-5: n+=1
            else: break
        out.append(n)
    return np.array(out)
if __name__=='__main__':
    B=load('Bare_f.png'); C=load('C_f.png')
    for nm,I in (('B',B),('C',C)):
        for (lab,side,x0,x1) in (('Rout','R',1150,1300),('Rin','L',1080,1200),('Lin','R',480,600),('Lout','L',380,520)):
            runs=find_runs(I,940,1200,side,x0,x1)
            ws=measure(I,runs,side,range(950,1200,10))
            print(nm,lab,len(runs),min(runs) if runs else None,max(runs) if runs else None,ws)

def edge_band(I,side,x0,x1,y0,y1,wfun,ystart,blend=12):
    l=I.mean(2); R,G,B_=I[...,0],I[...,1],I[...,2]; rb=R-B_
    runs=find_runs(I,y0,y1,side,x0,x1)
    yy,xx=np.mgrid[0:H,0:W]; yf=yy.astype(np.float32)
    edge=np.zeros((H,W),bool); strip=np.zeros((H,W),bool)
    glove=(R>110)&(G<0.45*R)
    for y,(a,b) in runs.items():
        xin=a-5 if side=='R' else b+5
        if glove[y,xin] or glove[y,xin-2 if side=='R' else xin+2]: continue
        edge[y,a:b+1]=True
        if side=='R': strip[y,max(a-14,0):a]=True
        else: strip[y,b+1:b+15]=True
    ink=l<100
    strip&=~ink
    # never reach into glove / garment
    strip&=~(cv2.dilate(glove.astype(np.uint8),np.ones((5,5),np.uint8))>0)
    d=cv2.distanceTransform((~edge).astype(np.uint8),cv2.DIST_L2,3)
    w=wfun(yf)
    skin=(rb>30)&(G>0.45*R)&(l>90)&~ink
    ok=skin&(B_<R-15)&(d>6)&(yy>=y0-15)&(yy<=y1+15)&(np.abs(xx-(x0+x1)/2)<(x1-x0))
    Sk=nblur(I,ok,5.0)
    out=I.copy()
    # leftover band beyond the new width goes back to skin
    fl=strip&(d>w+0.5)&(d<=10)&(B_>R-15)
    den=cv2.GaussianBlur(ok.astype(np.float32),(0,0),3.5)
    fl&=den>0.01
    f=nblur(I,ok,3.5); out[fl]=f[fl]
    lit=np.clip((Sk.mean(2)-150)/45,0,1)[...,None]
    FILL=FILL_D*(1-lit)+FILL_L*lit
    T=FILL+(E_INK[None,None,:]-FILL)*np.clip(2.1-d,0,1)[...,None]
    cov=np.clip(w+0.5-d,0,1)*strip*sm(ystart,ystart+blend,yf)
    out=out*(1-cov[...,None])+T*cov[...,None]
    return out,len(runs),int(fl.sum())

def interp_w(pts,taper=None):
    ys=np.array([p[0] for p in pts],np.float32); ws=np.array([p[1] for p in pts],np.float32)
    def f(yf):
        w=np.interp(yf,ys,ws)
        if taper: w=w*(1-sm(taper[0],taper[1],yf))
        return w.astype(np.float32)
    return f

def forearm_bands(I,bare):
    tot=[]
    # her right forearm, outer edge (image right): band ~5 px narrowing to 3.2 on the hand, ending at the knuckle
    I,n,c=edge_band(I,'R',1150,1300,948,1196 if bare else 1100,interp_w([(975,5.0),(1040,4.0),(1070,3.2)],(1174,1194) if bare else None),950); tot.append((n,c))
    # her right forearm, inner edge
    I,n,c=edge_band(I,'L',1080,1200,965,1126 if bare else 1075,interp_w([(985,3.8),(1060,3.2)],(1100,1124) if bare else None),970); tot.append((n,c))
    # her left forearm, inner edge (image right of the left forearm)
    I,n,c=edge_band(I,'R',470,575,940,1058,interp_w([(960,3.2)],(1036,1057) if bare else None),945); tot.append((n,c))
    return I,tot
