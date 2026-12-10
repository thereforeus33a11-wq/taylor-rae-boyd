# s14: wrists and hand edges
#  A clothed her-left wrist: 1-px pale fringe between the tan and the glove cuff line -> tan (the tan meets the cuff)
#  B clothed her-right wrist: aliased stair-step on the cuff's shade edge -> smooth anti-aliased cel edge
#  C bare wrists: tan line exactly where the glove cuff edge is, one crisp anti-aliased step (was stair-stepped and
#    4 px too high on her right wrist); stray tan/pink specks inside the pale area near it removed
#  D bare hand edges: rim band rebuilt as one clean band (no grey smudges, white flecks or bg-coloured pixels)
#  E both images: background specks away from the figure -> background; near-background noise -> exact background
import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/back/tools')
from common14 import *
C,B=stage_load('s13')
C2=C.copy(); B2=B.copy()
yy,xx=np.mgrid[0:H,0:W]
def gr(p): return p[...,1]/np.maximum(p[...,0],1)
def cuff_fit(img,xa,xb,ya,yb,fa,fb,deg=2):
    T=img.transpose(1,0,2).copy(); xs=[]; ys=[]
    for x in range(xa,xb+1):
        g=ya+(yb-ya)*(x-xa)/(xb-xa); a=ink_centre(T,x,g,5,thr=90)
        if a and fa<=x<=fb and a[1]<=7: xs.append(x); ys.append(a[0])
    cf=np.polyfit(xs,ys,deg); r=np.abs(np.polyval(cf,xs)-ys)
    print('cuff fit resid max %.2f'%r.max()); return cf
cfL=cuff_fit(C,458,502,1051,1083,461,495)
cfR=cuff_fit(C,1158,1206,1084,1061,1166,1206)
# ---- A
L=lum(C)
for x in range(461,497):
    yc=np.polyval(cfL,x); r=None
    for y in range(int(yc)-5,int(yc)+3):
        if L[y,x]<70: r=y; break
    if r is None: continue
    tans=[C[y,x] for y in range(r-10,r-3) if gr(C[y,x])<0.66 and L[y,x]>110]
    if not tans: continue
    tanref=np.median(tans,0)
    for y in range(r-3,r):
        p=C[y,x]
        if gr(p)>0.66 and L[y,x]>150: C2[y,x]=tanref
        elif gr(p)>0.66 and L[y,x]>=70:
            a=np.clip((178-L[y,x])/(178-20),0,1); C2[y,x]=tanref*(1-a)+INK*a
# ---- B
L=lum(C2); tr={}
for x in range(1176,1200):
    yc=np.polyval(cfR,x)
    for y in range(int(yc)-16,int(yc)-2):
        if L[y,x]>165 and L[y+1,x]<150 and L[y+1,x]>110: tr[x]=y+1; break
xs=sorted(tr); cfS=np.polyfit(xs,[tr[x] for x in xs],1)
print('shadow edge rows',[tr[x] for x in xs])
for x in range(1175,1201):
    yb=np.polyval(cfS,x); yc=np.polyval(cfR,x)
    lit=[C[y,x] for y in range(int(yb)-6,int(yb)-1) if L[y,x]>165]
    sh=[C[y,x] for y in range(int(yb)+2,int(yc)-1) if 112<L[y,x]<150]
    if not lit or not sh: continue
    lr=np.median(lit,0); sr=np.median(sh,0)
    for y in range(int(yb)-3,int(yb)+4):
        if L[y,x]<112 or isband(C[y:y+1,x:x+1])[0,0]: continue
        f=np.clip(yb-y,0,1)          # share of the pixel above the edge
        C2[y,x]=lr*f+sr*(1-f)
# ---- C
def tanline(img,out,cf,xa,xb):
    l=lum(img)
    for x in range(xa,xb+1):
        yc=float(np.polyval(cf,x)); y0=int(np.floor(yc))
        col=img[:,x]
        istan=lambda y: gr(col[y])<0.745 and l[y,x]>110 and not (col[y,2]>col[y,0]-5)
        ispale=lambda y: gr(col[y])>0.765 and l[y,x]>150
        ta=[col[y] for y in range(y0-12,y0-1) if istan(y)][-3:]
        pa=[col[y] for y in range(y0+2,y0+12) if ispale(y)][:3]
        if not ta or not pa: continue
        tref=np.median(ta,0); pref=np.median(pa,0)
        for y in range(y0-8,y0+9):
            if l[y,x]<120 or (col[y,2]>col[y,0]-5 and l[y,x]>140): continue
            if y<y0:
                if not istan(y): out[y,x]=tref
            elif y>y0:
                if not ispale(y): out[y,x]=pref
            else:
                f=yc-y0; out[y,x]=tref*f+pref*(1-f)
tanline(B,B2,cfL,462,496)
tanline(B,B2,cfR,1166,1203)
# ---- D
def rim_clean(img,y0,y1,xguess,skin_side,bw,depth=9,seg=None):
    """one clean rim band of width bw(y) inside the outline traced from xguess(y0); smudges in the skin next to it refilled"""
    out=img.copy(); l=lum(img); xc=xguess; cps=[]
    for y in range(y0,y1):
        a=ink_centre(img,y,xc,5,thr=100)
        if a: xc=a[0]
        cps.append((xc,y))
    s=-1 if skin_side=='left' else 1
    strip=poly([(x,y) for (x,y) in cps]+[(x+s*(depth+6),y) for (x,y) in cps[::-1]])
    ink=(l<110)
    dist=cv2.distanceTransform((~ink).astype(np.uint8),cv2.DIST_L2,5)
    reg=strip&~ink
    bwm=np.zeros((H,W),np.float32)
    for (x,y) in cps: bwm[y,:]=bw(y)
    bad=((sat(img)<28)&(l>90)&(l<215))|(l>234)|((img[...,2]>img[...,0]-5)&(l>140))|(np.abs(img-BG).max(2)<10)
    good=reg&(dist>bwm+1.5)&~bad
    f,w=smooth_field(img,good,2.5); f2,w2=smooth_field(img,good,6.0)
    skin=np.where((w>0.05)[...,None],f,f2)
    t=np.clip((gr(skin)-0.72)/0.06,0,1)[...,None]
    band=np.array([188,197,209.])*(1-t)+np.array([203,213,221.])*t
    cov=np.clip(bwm-dist+1.0,0,1)*reg
    zone=reg&(dist<=depth)
    fix=zone&(bad|(cov>0))
    res=skin*(1-cov[...,None])+band*cov[...,None]
    out[fix]=res[fix]
    return out,int(fix.sum())
taper=lambda y,a,b,w,r=8: w*np.clip(min(y-a,b-y)/r,0,1)
B2,n1=rim_clean(B2,1056,1100,1211,'left',lambda y: taper(y,1050,1100,2.6,10))
B2,n2=rim_clean(B2,1110,1184,486,'left',lambda y: taper(y,1108,1184,2.6,10))
print('rim fixed px',n1,n2)
# ---- E
def bg_clean(img):
    out=img.copy()
    d=np.abs(img-BG).max(2)
    nb=(d>=12).astype(np.uint8)
    n,lab,st,_=cv2.connectedComponentsWithStats(nb,8)
    fig=np.zeros((H,W),bool)
    for i in range(1,n):
        if st[i][4]>5000: fig|=(lab==i)
    # outside = the near-background region connected to the image border
    nbg=(d<12).astype(np.uint8)
    n2,lab2,st2,_=cv2.connectedComponentsWithStats(nbg,4)
    outside=np.zeros((H,W),bool)
    for i in range(1,n2):
        x,y,w,h,a=st2[i]
        if x==0 or y==0 or x+w==W or y+h==H: outside|=(lab2==i)
    near=dil(fig,2)
    spk=((d>=3)&outside&~near)
    # small non-background islands that are not part of the figure (specks outside the outline)
    isl=nb.astype(bool)&~fig&~dil(fig,3)
    out[spk|isl]=BG
    flat=(d<=2)&outside
    out[flat]=BG
    return out,int(spk.sum()),int(isl.sum())
C2,s1,i1=bg_clean(C2); B2,s2,i2=bg_clean(B2)
print('bg specks C',s1,i1,'B',s2,i2)
stage_save('s14',C2,B2)
