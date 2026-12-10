# s7a: navel in profile (DECISIONS E): a small notch in the belly contour with the piercing through its
# upper rim (silver ball on the skin above the notch, short bar through the rim, red gem hanging below).
# The old dark-red oval remnant on the contour (995-999, 906-930) is removed. Same geometry in both images.
import sys; sys.path.insert(0,'tools')
from lib14 import *
from lib13 import _g1d
Y0,Y1=862,938
ctl=np.array([[846,997.41],[850,997.06],[854,996.76],[858,996.33],[862,996.01],[866,995.97],[870,995.88],
              [895,995.6],[915,996.6],[930,998.22],[934,999.01],[938,999.48],[942,1000.01]])
yy=np.arange(Y0,Y1+1)
cur=np.asarray(catmull([tuple(p[::-1]) for p in ctl],n=30),np.float32)   # (x,y) pairs
xc=np.interp(yy,cur[:,1],cur[:,0])
def notch(y):
    a=888.0; d=4.6
    s=2.4 if y<a else 3.6
    return d*np.exp(-0.5*((y-a)/s)**2)
o=np.array([notch(y) for y in yy])
xl=xc-o
W=3.0
BG=np.array(BGC,np.float32)
def render(I):
    O=I.copy().astype(np.float32)
    rimc=[]
    for i,y in enumerate(yy):
        xs_=np.arange(int(round(xc[i]-W/2-6)),int(round(xc[i]-W/2-3)))
        rimc.append(np.median(I[y,xs_].astype(np.float32),axis=0))
    rimc=np.array(rimc); rimc=np.stack([_g1d(rimc[:,k],2.0) for k in range(3)],1)
    for i,y in enumerate(yy):
        c=xl[i]; sh=o[i]
        row=I[y].astype(np.float32)
        for x in range(int(c)-18,int(c)+9):
            # inner content shifted by the notch depth, tapering to 0 over 16 px inward
            t=np.clip((x-(c-16))/12.0,0,1); t=t*t*(3-2*t); src=x+sh*t
            xi=int(np.floor(src)); f=src-xi
            base=(1-f)*row[xi]+f*row[xi+1]
            if x>=c-W/2-2.6: base=rimc[i]
            # no rim light inside the concavity: fade rim-coloured px toward the skin further in
            k=np.clip(sh/3.0,0,1)
            if k>0 and x>c-12:
                sk=row[int(round(xc[i]-9))]
                sat_=base.max()-base.min()
                if sat_<60: base=(1-k)*base+k*sk
            if x>c: base=BG
            cn=np.clip(W/2+0.5-abs(x-c),0,1)
            col=cn*INK+(1-cn)*base
            # fade the edit in/out at the ends of the row range
            w=min(1.0,(y-Y0)/4.0,(Y1-y)/4.0)
            O[y,x]=w*col+(1-w)*O[y,x]
    return O
def disc(O,cx,cy,rx,ry,fill_fn,outline=(38,36,44),ow=0.9,ss=6):
    x0,x1=int(cx-rx-2),int(cx+rx+3); y0,y1=int(cy-ry-2),int(cy+ry+3)
    for y in range(y0,y1):
        for x in range(x0,x1):
            sx=(np.arange(ss)+0.5)/ss-0.5
            gx,gy=np.meshgrid(x+sx,y+sx)
            r=np.sqrt(((gx-cx)/rx)**2+((gy-cy)/ry)**2)
            cov=(r<=1).mean()
            if cov<=0: continue
            inner=(r<=1-ow/min(rx,ry)).mean()
            u=(x-cx)/rx; v=(y-cy)/ry
            fc=np.array(fill_fn(u,v),np.float32)
            col=(inner*fc+(cov-inner)*np.array(outline,np.float32))/cov
            O[y,x]=cov*col+(1-cov)*O[y,x]
def silver(u,v):
    l=0.55-0.35*(u*0.6+v*0.8)
    base=np.array([150,153,162])*(0.75+0.5*l)
    if (u+0.38)**2+(v+0.42)**2<0.08: base=np.array([250,250,255])
    return np.clip(base,0,255)
def gem(u,v):
    l=0.5-0.4*(u*0.5+v*0.85)
    base=np.array([215,28,36])*(0.75+0.5*l)
    if (u+0.3)**2+(v+0.45)**2<0.07: base=np.array([255,175,175])
    return np.clip(base,0,255)
def line(O,p,q,w,col):
    p=np.array(p,np.float32); q=np.array(q,np.float32)
    x0,x1=int(min(p[0],q[0])-3),int(max(p[0],q[0])+4); y0,y1=int(min(p[1],q[1])-3),int(max(p[1],q[1])+4)
    for y in range(y0,y1):
        for x in range(x0,x1):
            P=np.array([x,y],np.float32); d=q-p; t=np.clip(((P-p)*d).sum()/(d*d).sum(),0,1)
            dist=np.linalg.norm(P-(p+t*d)); cov=np.clip(w/2+0.5-dist,0,1)
            O[y,x]=cov*np.array(col,np.float32)+(1-cov)*O[y,x]
def piercing(O):
    iu=list(yy).index(883); ig=list(yy).index(898)
    line(O,(xc[iu]+0.9,883.0),(xc[ig]+0.3,894.5),1.3,(112,114,124))
    disc(O,xc[list(yy).index(879)]+2.2,879.3,3.4,3.4,silver)
    disc(O,xc[ig]+0.3,898.0,2.8,3.8,gem,outline=(70,12,18))
    # navel hollow: short tapered crease from the notch apex inward
    for k in range(10):
        t=k/9.0; x=xl[list(yy).index(888)]-0.5-2.0*t; y=888.0-0.6*t
        line(O,(x,y),(x-0.25,y-0.08),1.4*(1-0.6*t),INK)
C=load('w/s6a_C.png'); B=load('w/s6a_B.png')
C2=render(C); B2=render(B)
piercing(C2); piercing(B2)
save(np.clip(C2,0,255).astype(np.uint8),'w/s7a_C.png'); save(np.clip(B2,0,255).astype(np.uint8),'w/s7a_B.png')
