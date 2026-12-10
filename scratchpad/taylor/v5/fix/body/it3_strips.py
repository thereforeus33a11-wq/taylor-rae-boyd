import sys
from lib import *
src,dst=sys.argv[1],sys.argv[2]
a=load(src).astype(float); o=a.copy(); L=lum(a)
R,G,B=a[...,0],a[...,1],a[...,2]
INK=np.array([12,6,6.])
def isskin(y,x): return R[y,x]>=0xA0 and G[y,x]<0.75*R[y,x] and (R[y,x]-B[y,x])>50 and L[y,x]<215
def ispale(y,x): return R[y,x]>=0xB0 and G[y,x]>=0.75*R[y,x] and B[y,x]<R[y,x]-5 and L[y,x]>140
# ---------------- (b) crotch dark strips ----------------
def crotch(x0,x1,y0,y1):
    U=np.zeros(a.shape[:2],bool)
    for x in range(x0,x1+1):
        hem=[y for y in range(y0,y1+1) if L[y,x]<45 or B[y,x]>R[y,x]+5 or ispale(y,x)]
        if not hem: continue
        y=max(hem)+1; ystop=y+14
        while y<=min(y1+12,ystop):
            if isskin(y,x) and R[y,x]>=0xA8: break
            if R[y,x]<0xA8 and L[y,x]>=45 and not ispale(y,x) and not (B[y,x]>R[y,x]+5):
                U[y,x]=True
            y+=1
    return U
UL=crotch(700,778,1160,1201)
URr=crotch(815,860,1160,1201)
U=UL|URr
# the strip pixels running down beside the image-right inner contour (x 815-817, y 1188-1215)
for y in range(1186,1216):
    for x in range(814,819):
        if np.all(a[y,x].astype(int)==[0x7B,0x57,0x49]): U[y,x]=True
print('strip pixels',U.sum())
# harmonic fill from skin sources
src_ok=np.zeros_like(U)
ys,xs=np.nonzero(U)
for y,x in zip(ys,xs):
    for dy,dx in ((1,0),(-1,0),(0,1),(0,-1),(2,0),(0,2)):
        yy,xx=y+dy,x+dx
        if not U[yy,xx] and isskin(yy,xx): src_ok[yy,xx]=True
val=a.copy()
# init with nearest skin below
for y,x in zip(ys,xs):
    yy=y
    while U[yy,x] or not isskin(yy,x):
        yy+=1
        if yy>y+20: break
    val[y,x]=a[min(yy,y+20),x]
for it in range(300):
    nv=val.copy()
    for y,x in zip(ys,xs):
        acc=np.zeros(3); n=0
        for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
            yy,xx=y+dy,x+dx
            if U[yy,xx] or isskin(yy,xx): acc+=val[yy,xx]; n+=1
        if n: nv[y,x]=acc/n
    val=nv
for y,x in zip(ys,xs):
    o[y,x]=val[y,x]
    # AA next to ink core: keep a little ink if the pixel touches ink on the left/right (image-right contour)
    if 814<=x<=818 and y>=1186 and L[y,x-1]<70:
        o[y,x]=0.3*INK+0.7*val[y,x]
# feather 1 px into the tan below: blend first skin pixel under each strip column
for y,x in zip(ys,xs):
    if not U[y+1,x] and isskin(y+1,x):
        o[y+1,x]=0.5*a[y+1,x]+0.5*(0.5*val[y,x]+0.5*a[y+1,x])
# ---------------- (d) inner-thigh rims ----------------
L=lum(o); R,G,B=o[...,0],o[...,1],o[...,2]
def ink_left_leg(y):
    # first ink pixel scanning leftwards from the gap (left leg inner contour)
    for x in range(800,740,-1):
        if L[y,x]<45:
            while L[y,x-1]<60: x-=1
            return x
def ink_right_leg(y):
    for x in range(795,880):
        if L[y,x]<45:
            while L[y,x+1]<60: x+=1
            return x
def paint_rim(side, ys_range, wfun, colfun, box, fit_from=None, fade_start=None, fade_end=None):
    x0b,y0b,x1b,y1b=box
    yv=np.array(list(ys_range))
    yfit=np.array([y for y in yv if fit_from is None or y>=fit_from])
    xi=np.array([ (ink_left_leg(y) if side=='L' else ink_right_leg(y)) for y in yfit],float)
    k=np.polyfit(yfit,xi,3); xs=np.polyval(k,yv)
    pts_in=[];pts_out=[]
    for y,xc in zip(yv,xs):
        w=wfun(y)
        if side=='L': pts_in.append((xc+0.5,y)); pts_out.append((xc-w,y))
        else: pts_in.append((xc+0.5,y)); pts_out.append((xc+1+w,y))
    poly=pts_in+pts_out[::-1]
    al=poly_alpha([poly],box)
    La=lum(a)
    Ra,Ga,Ba=a[...,0],a[...,1],a[...,2]
    def skin0(y,x): return Ra[y,x]>=0xA0 and Ga[y,x]<0.75*Ra[y,x] and (Ra[y,x]-Ba[y,x])>50 and La[y,x]<215
    for y in range(y0b,y1b):
        fade=1.0 if fade_end is None else float(np.clip((fade_end-y)/(fade_end-fade_start),0,1))
        for x in range(x0b,x1b):
            ai=al[y-y0b,x-x0b]
            if ai<=0.003 or fade<=0: continue
            if La[y,x]<45: continue                      # ink core untouched
            rc=colfun(y,x)
            strip=bool(U[y,x])
            if La[y,x]<100 and not strip:
                t=np.clip((150-La[y,x])/(150-12),0,1)
                new=t*INK+(1-t)*rc
                new=ai*new+(1-ai)*o[y,x]
            else:
                new=ai*rc+(1-ai)*o[y,x]
            o[y,x]=o[y,x]+fade*(new-o[y,x])
# image-left leg: rim from crotch (1198) to 1350, width 3 -> 5.5
rimL_lo=h2r('#B3B5C1')
def colL(y,x):
    skin=h2r('#B7766A')
    f=np.clip((y-1196)/14.0,0,1)
    return skin*(1-f)*0.3+rimL_lo*(1-(1-f)*0.3)
def wL(y): return 3.0+2.5*np.clip((y-1199)/110.0,0,1)
paint_rim('L',range(1195,1352),wL,colL,(758,1194,790,1356),fit_from=1200,fade_start=1318,fade_end=1350)
# image-right leg: extend rim up from 1252 to the crotch, width 3 -> 8
rimR=h2r('#B2A8B0')
def colR(y,x):
    skin=h2r('#AE7064')
    f=np.clip((y-1199)/18.0,0,1)
    return skin*(1-f)*0.45+rimR*(1-(1-f)*0.45)
def wR(y): return 3.0+5.0*np.clip((y-1199)/58.0,0,1)
paint_rim('R',range(1199,1262),wR,colR,(808,1196,840,1262))
# stray strip pixels inside the image-right pale sliver
for (x,y) in [(849,1166),(849,1167)]:
    if np.all(a[y,x].astype(int)==[0x7B,0x57,0x49]): o[y,x]=0.5*a[y-1,x]+0.5*a[y+2,x]
save(o,dst)
