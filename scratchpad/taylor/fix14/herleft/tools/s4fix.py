"""v14 stage-4 local garment / line repairs"""
import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/herleft/tools')
from lib14 import *
from lib import _g1d
import fixes14 as fx, garm14 as gm
yy,xx=fx.yy,fx.xx
def waist_corner(c, C=(669.8,1076.0), log=True):
    """clothed: the waistband's front corner no longer juts out as a spike: the corner is pulled in to C and the
    shorts' front contour runs straight from C down to its existing line; left of the new outline = background."""
    L=lum(c)
    # existing front contour centres (rows 1088..1110): the left dark run
    rows=np.arange(1088,1111); cx=[]
    for y in rows:
        r=np.nonzero(L[y,664:690]<60)[0]; runs=np.split(r,np.nonzero(np.diff(r)>1)[0]+1); q=runs[0]+664
        w=np.clip((120-L[y,q[0]-1:q[-1]+2])/120,0,1); cx.append((q[0]-1)+(w*np.arange(len(w))).sum()/w.sum()+0.5)
    cx=np.array(cx); k=np.polyfit(rows,cx,1)
    # top line: existing centres from row 1060 to 1068 (the run right of the belly contour)
    tx=gm.line_centres(c,[(690,1054),(684.4,1060),(681.5,1064),(673.5,1071),(667.8,1078)],1054,1080,thr=40,win=3)
    C=(float(tx[1076-1054]),1076.0)
    front=[C,(np.polyval(k,1086),1086.0),(np.polyval(k,1096),1096.0),(np.polyval(k,1106),1106.0)]
    if log: print('waist corner: front line',[(round(float(p[0]),1),p[1]) for p in front])
    fpts=catmull(front,20); tpts=np.stack([tx[4:23],np.arange(1058,1077,dtype=np.float32)],1)
    # outside = left of the front line (rows >= C.y) / below-left of the top line (rows < C.y)
    xf=np.interp(yy,fpts[:,1],fpts[:,0])
    xt=np.interp(yy,tpts[:,1],tpts[:,0])
    out=np.zeros((H,W),bool)
    out|=(yy>=C[1])&(yy<=1106)&(xx<xf-0.2)
    out|=(yy>=1066)&(yy<C[1])&(xx<xt-0.2)&(xx<672)
    out&=fx.box(655,1066,680,1106)
    bg=np.array([202,202,202],np.float32)
    o=c.copy(); o[out]=bg
    # interior just inside the new outline: waistband / shorts colour from the inside
    inner=fx.box(664,1068,682,1106)&~out&(L>110)&(xx<np.maximum(xf,xt)+3.5)
    val=fx.box(664,1068,690,1110)&~out&~inner&(L>60)&(L<=110)
    o=harmonic_fill(o,inner,val,iters=200)
    ln=np.maximum(stroke(tpts,2.9),stroke(fpts,np.linspace(3.0,2.8,len(fpts))))
    ln*=fx.box(655,1060,690,1104)
    o=o*(1-ln[...,None])+INK*ln[...,None]
    w=fx.box(655,1060,690,1104).astype(np.float32)
    w=cv2.GaussianBlur(w,(0,0),1.0)
    if log: print('corner bg px',int(out.sum()),'inner px',int(inner.sum()))
    return blend(c,o,w)
def sleeve_tip(c, log=True):
    """clothed: white speck inside the arm outline under the sleeve tip, and the light-tan blob / halo in the hair
    shadow right of the back line"""
    o=c.copy(); L=lum(c)
    sp=fx.box(940,576,947,585)&(L>235)
    for y,x in zip(*np.nonzero(sp)): o[y,x]=(c[y-1,x]+c[y+1,x])/2 if L[y-1,x]<235 and L[y+1,x]<235 else c[y,x-1]
    reg=np.zeros((H,W),bool); val=np.zeros((H,W),bool)
    for y in range(566,608):
        r=np.nonzero(L[y,944:962]<40)[0]
        if not len(r): continue
        xr=944+r[-1]                        # right edge of the back line ink
        for x in range(xr+1,968):
            if x>=xr+2 and not (136<=L[y,x]<=147.5): reg[y,x]=True
            elif x==xr+1 and L[y,x]>147.5: reg[y,x]=True
        for x in range(xr+4,975):
            if 136<=L[y,x]<=147.5 and not reg[y,x]: val[y,x]=True
    o=harmonic_fill(o,reg,val,iters=300)
    if log: print('sleeve tip: speck',int(sp.sum()),'hair blob px',int(reg.sum()))
    return o
def belly_line(c, log=True):
    """the far-side belly contour line (730,868)->(704,1021) was a 1 px aliased stroke that broke into dashes:
    old pixels refilled from the skin beside them, one smooth tapered line drawn along the fitted centre"""
    L=lum(c); ys=[]; xs=[]
    for y in list(range(870,950))+list(range(966,1019)):
        g=730-0.171*(y-868); a=int(g-5); row=L[y,a:a+11]
        i=int(np.argmin(row)); 
        if row[i]>np.median(row)-8: continue
        lo=max(i-2,0); seg=row[lo:i+3]; wv=np.clip(np.median(row)-seg,0,None)
        xs.append(a+lo+(wv*np.arange(len(seg))).sum()/wv.sum()+0.5); ys.append(y)
    k=np.polyfit(ys,xs,2)
    xc=lambda y: np.polyval(k,y)
    res=np.array(xs)-xc(np.array(ys))
    if log: print('belly line fit: resid max',round(float(np.abs(res).max()),2),'ends',round(float(xc(866)),1),round(float(xc(1021)),1))
    reg=np.zeros((H,W),bool); val=np.zeros((H,W),bool)
    sk=skinness(c)
    for y in range(864,1005):
        x0=xc(y)
        for x in range(int(x0-8),int(x0+9)):
            d=abs(x+0.5-x0); dr=(x+0.5-x0)
            wide=4.8 if 945<=y<=985 else 2.6
            if d<=2.6 or (0<dr<=wide): reg[y,x]=True
            elif d<=7+(2.2 if 945<=y<=985 else 0) and sk[y,x]>0.35: val[y,x]=True
    # start of the old lower stroke, offset right of the fitted line where the two old strokes overlapped
    rem=fx.box(715,948,724,962)&(L<146)&(xx>np.polyval(k,yy)+1.5)
    reg|=rem; val&=~fx.dil(rem,1)
    o=harmonic_fill(c,reg,val,iters=400)
    yv=np.arange(866,1021.01,0.5,dtype=np.float32)
    pts=np.stack([xc(yv),yv],1)
    t=(yv-866)/(1021-866)
    wd=np.interp(t,[0,0.22,0.55,0.85,0.95,1],[0.3,0.8,1.15,1.45,1.3,0.6])
    op=np.interp(yv,[866,895,935,965,1000,1021],[0.15,0.4,0.55,0.8,0.88,0.85])
    col=np.array([66,24,14],np.float32)
    # opacity along the line: stroke the segments with their own opacity
    acc=np.zeros((H,W),np.float32)
    for j in range(0,len(pts)-1,8):
        seg=pts[j:j+9]
        if len(seg)<2: continue
        s=stroke(seg,wd[j:j+9])
        acc=np.maximum(acc,s*float(op[j:j+9].mean()))
    o=o*(1-acc[...,None])+col*acc[...,None]
    w=np.zeros((H,W),np.float32); w[862:1024,690:740]=1
    w=np.maximum(np.where(yy<=1005,w,0),(acc>0.01)*w)
    if log: print('belly line px refilled',int(reg.sum()))
    return blend(c,o,w)
def row_seam(c, y, x0, x1, R=10, log=True):
    """a straight horizontal seam between rows y and y+1 (block boundary in the skin): the excess step is spread
    over 2R rows (gradient-domain), so the texture is kept and the edge disappears"""
    sk=skinness(c)>0.5
    st=c[y+1]-c[y]
    exp_=((c[y]-c[y-2])+(c[y+3]-c[y+1]))/4.0
    s=st-exp_
    ok=sk[y]&sk[y+1]&(np.arange(W)>=x0)&(np.arange(W)<x1)
    s=s*ok[:,None]
    wsum=cv2.GaussianBlur(ok.astype(np.float32)[None,:],(0,0),3.0)[0]
    s=np.stack([cv2.GaussianBlur(s[:,ch][None,:].astype(np.float32),(0,0),3.0)[0] for ch in range(3)],1)/np.maximum(wsum,1e-3)[:,None]
    s*=ok[:,None]
    o=c.copy()
    for k in range(R):
        f=0.5*(1-k/R)
        m=sk[y+1+k][:,None]; o[y+1+k]-=s*f*m
        m=sk[y-k][:,None]; o[y-k]+=s*f*m
    if log: print('row seam',y,'mean |step| removed',round(float(np.abs(s[ok]).mean()),2),'cols',int(ok.sum()))
    return o
def morph_rows(c, y0, y1, x0, x1, log=True):
    """rows y0+1..y1-1 of a near-vertical outline + rim are replaced by a sub-pixel morph between rows y0 and y1
    (removes a 1-row jog / seam in the line and its rim band)"""
    L=lum(c)
    def centre(y):
        seg=L[y,x0:x1]; w=np.clip(120-seg,0,None); return x0+(w*np.arange(len(seg))).sum()/w.sum()
    a,b=centre(y0),centre(y1); s=(b-a)/(y1-y0)
    o=c.copy(); X=np.arange(x0,x1,dtype=np.float32)
    def samp(y,xs):
        return np.stack([np.interp(xs,np.arange(W),c[y,:,ch]) for ch in range(3)],-1)
    for y in range(y0+1,y1):
        t=(y-y0)/(y1-y0)
        o[y,x0:x1]=(1-t)*samp(y0,X-s*(y-y0))+t*samp(y1,X-s*(y-y1))
    if log: print('morph rows',y0,y1,'centres',round(float(a),2),round(float(b),2))
    return o
# ---------------- navel in profile (DECISIONS E): notch + piercing through its upper rim ----------------
NAV_Y0,NAV_Y1=862,938
def _contour_centre(c, y, x0=658, x1=676):
    L=lum(c); seg=L[y,x0:x1]; w=np.clip(110-seg,0,None)
    return x0+(w*np.arange(len(seg))).sum()/max(w.sum(),1e-3)+0.5
def navel_geom(c):
    clean=[y for y in range(846,943) if not (871<=y<=903)]
    xs=[_contour_centre(c,y) for y in clean]
    k=np.polyfit(clean,xs,3)
    return lambda y: np.polyval(k,y)
def notch_depth(y, a=888.0, d=4.6):
    s=2.4 if y<a else 3.6
    return d*np.exp(-0.5*((y-a)/s)**2)
def navel(c, xc=None, log=True):
    if xc is None: xc=navel_geom(c)
    L=lum(c)
    # template profile across the outline (background, outer light edge, ink, rim) from clean rows, sub-pixel
    clean=[y for y in range(848,872)]+[y for y in range(904,930)]
    dxs=np.arange(-10,7.01,0.25)
    T=np.zeros((len(dxs),3),np.float32)
    for y in clean:
        X=xc(y)+dxs
        T+=np.stack([np.interp(X-0.5,np.arange(W),c[y,:,ch]) for ch in range(3)],-1)
    T/=len(clean)
    o=c.copy()
    for y in range(NAV_Y0,NAV_Y1+1):
        sh=notch_depth(y); cn=xc(y)+sh; row=c[y]
        k=np.clip(sh/1.4,0,1)
        skin=np.median(row[int(xc(y)+9):int(xc(y)+14)],0)
        for x in range(int(xc(y))-11,int(xc(y))+22):
            dx=x+0.5-cn
            if dx<1.6:
                base=np.array([np.interp(dx,dxs,T[:,ch]) for ch in range(3)],np.float32)
            else:
                rimv=np.array([np.interp(dx,dxs,T[:,ch]) for ch in range(3)],np.float32) if dx<7.0 else row[x]
                if x+0.5<xc(y)+8.5:
                    base=(1-k)*rimv+k*skin
                    base=base*(1-0.07*k*np.exp(-(dx-1.6)/2.0))   # soft shade inside the hollow
                else: base=row[x]
            w=min(1.0,(y-NAV_Y0)/4.0,(NAV_Y1-y)/4.0)
            o[y,x]=w*base+(1-w)*c[y,x]
    if log: print('navel: contour x at 879/888/898',[round(float(xc(v)),1) for v in (879,888,898)])
    return o
def _disc(O,cx,cy,rx,ry,fill_fn,outline=(38,36,44),ow=0.9,ss=6):
    for y in range(int(cy-ry-2),int(cy+ry+3)):
        for x in range(int(cx-rx-2),int(cx+rx+3)):
            s=(np.arange(ss)+0.5)/ss
            gx,gy=np.meshgrid(x+s,y+s)
            r=np.sqrt(((gx-cx)/rx)**2+((gy-cy)/ry)**2)
            cov=(r<=1).mean()
            if cov<=0: continue
            inner=(r<=1-ow/min(rx,ry)).mean()
            u=(x+0.5-cx)/rx; v=(y+0.5-cy)/ry
            fc=np.array(fill_fn(u,v),np.float32)
            col=(inner*fc+(cov-inner)*np.array(outline,np.float32))/cov
            O[y,x]=cov*col+(1-cov)*O[y,x]
def _silver(u,v):
    l=0.55-0.35*(-u*0.6+v*0.8)
    base=np.array([150,153,162])*(0.75+0.5*l)
    if (u-0.38)**2+(v+0.42)**2<0.08: base=np.array([250,250,255])
    return np.clip(base,0,255)
def _gem(u,v):
    l=0.5-0.4*(-u*0.5+v*0.85)
    base=np.array([215,28,36])*(0.75+0.5*l)
    if (u-0.3)**2+(v+0.45)**2<0.07: base=np.array([255,175,175])
    return np.clip(base,0,255)
def _seg(O,p,q,w,col):
    p=np.array(p,np.float32); q=np.array(q,np.float32); d=q-p
    for y in range(int(min(p[1],q[1])-3),int(max(p[1],q[1])+4)):
        for x in range(int(min(p[0],q[0])-3),int(max(p[0],q[0])+4)):
            P=np.array([x+0.5,y+0.5],np.float32); t=np.clip(((P-p)*d).sum()/max((d*d).sum(),1e-6),0,1)
            cov=np.clip(w/2+0.5-np.linalg.norm(P-(p+t*d)),0,1)
            O[y,x]=cov*np.array(col,np.float32)+(1-cov)*O[y,x]
def piercing(O, xc):
    """mirror of the her-right geometry: silver ball on the skin above the notch, bar through the upper rim,
    red gem hanging below; a short tapered crease into the hollow"""
    xl=lambda y: xc(y)+notch_depth(y)
    for kk in range(10):
        t=kk/9.0; x=xl(888)+0.5+2.0*t; y=888.0-0.6*t
        _seg(O,(x,y),(x+0.25,y-0.08),1.4*(1-0.6*t),INK)
    _seg(O,(xc(883)-0.9,883.0),(xc(898)-0.3,894.5),1.3,(112,114,124))
    _disc(O,xc(879)-2.2,879.3,3.4,3.4,_silver)
    _disc(O,xc(898)-0.3,898.0,2.8,3.8,_gem,outline=(70,12,18))
    return O
