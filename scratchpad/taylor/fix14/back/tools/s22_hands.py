# s22: hands redone for DECISIONS H2 + I (2026-12-04 night).
#  H2: seen from behind, relaxed hands show the little-finger edge and part of the palm, thumbs on the body side,
#      curled fingertips visible. That is the v12/v13 drawing, so the v14a hands (backs facing the viewer, thumbs
#      outward, made for the old E rule) are replaced by the v12 hands (crisp v12 linework, A).
#  I:  bare hands fully tan from the wrist to the fingertips: no glove tan anywhere. The v12 bare hand's pale glove
#      area is re-rendered as tan skin with a gradient-domain (Poisson) solve: its own form shading (gain-boosted to
#      the tan contrast) with the surrounding tan (forearm, fingers, thumb) as fixed boundary, so no step can remain
#      at the old wrist or knuckle tan lines. Glove-seam ghost lines are dropped; palm creases are kept.
#      The palm (where it shows) is a little lighter and pinker, as a soft gradient (no edge).
#  The forearm above y~1012 stays as it is (it already matches v12 there); a short feather joins the two.
import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/back/tools')
from common14 import *
import scipy.sparse as sp, scipy.sparse.linalg as spl
from scipy import ndimage as ndi
C,B=stage_load('s20c'); c12=load('c12'); b12=load('b12')
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
HB={'L':(330,1000,580,1335),'R':(1090,1000,1345,1335)}
def gr(p): return p[...,1]/np.maximum(p[...,0],1)

# ---------- 1. v12 hands under the seam ----------
def compose(cur,src):
    out=cur.copy()
    for k,(x0,y0,x1,y1) in HB.items():
        w=np.clip((yy[y0:y1,x0:x1]-1010)/8.0,0,1); w=w*w*(3-2*w)
        out[y0:y1,x0:x1]=cur[y0:y1,x0:x1]*(1-w[...,None])+src[y0:y1,x0:x1]*w[...,None]
    return out

# ---------- 2. halo cleanup outside the outline (only light/tinted pixels outside the black line) ----------
def outside_mask(I):
    L=lum(I); ink=L<105
    n,lab=cv2.connectedComponents((~ink).astype(np.uint8),connectivity=4)
    bgl=np.abs(I-BG).max(2)<5
    brd=np.zeros(bgl.shape,bool); brd[0,:]=brd[-1,:]=brd[:,0]=brd[:,-1]=True
    ids=np.unique(lab[bgl&(~ink)&brd]); ids=ids[ids>0]
    return np.isin(lab,ids)
def dehalo(img,src_mask):
    out=img.copy(); l=lum(img)
    for k,(x0,y0,x1,y1) in HB.items():
        y0=1006
        I=img[y0:y1,x0:x1]; L=l[y0:y1,x0:x1]
        outs=outside_mask(I)
        sel=outs&src_mask[y0:y1,x0:x1]&(sat(I)<35)
        lb=lum(BG[None,None])[0,0]
        light=sel&(L>=lb-1.5)
        dark=sel&(L<lb-1.5)
        I2=I.copy()
        core=(L<105).astype(np.uint8)
        dist=cv2.distanceTransform(1-core,cv2.DIST_L2,3)
        far=sel&(dist>1.6)
        light|=far; dark&=~far
        I2[light]=BG
        t=np.clip((L-lum(INK[None,None])[0,0])/(lb-lum(INK[None,None])[0,0]),0,1)
        grey=INK[None,None]*(1-t[...,None])+BG[None,None]*t[...,None]
        I2[dark]=grey[dark]
        out[y0:y1,x0:x1]=I2
    return out

hand=np.zeros((H,W),bool)
for k,(x0,y0,x1,y1) in HB.items(): hand[max(y0,1010):y1,x0:x1]=True

if __name__=='__main__' and 'clothed' in sys.argv:
    C2=compose(C,c12); C2=dehalo(C2,hand)
    save(C2,D+'/work/s22_C_try.png'); print('ok')

# ---------- 3. bare: pale glove area -> tan (Poisson) ----------
GHOST={'L':[(408,1196,458,1242)],'R':[(1198,1200,1254,1242)]}
def poisson(Om,dirich,T,gx_guid,gy_guid,anchor=None):
    """solve for f on Om: sum_q (f_p-f_q) = sum_q v_pq ; q in Om or Dirichlet (value T). v_pq given as
    guidance for the pair (p,q) with q=p+(0,1) -> gx_guid[p] = v(p,p+x) ; q=p+(1,0) -> gy_guid[p]."""
    h,w=Om.shape; idx=-np.ones((h,w),np.int64); P=np.nonzero(Om); n=len(P[0]); idx[P]=np.arange(n)
    rows=[];cols=[];vals=[]; b=np.zeros((n,3))
    diag=np.zeros(n)
    for dy,dx in ((0,1),(0,-1),(1,0),(-1,0)):
        py,px=P; qy,qx=py+dy,px+dx
        ok=(qy>=0)&(qy<h)&(qx>=0)&(qx<w)
        qy=np.clip(qy,0,h-1); qx=np.clip(qx,0,w-1)
        inO=ok&Om[qy,qx]; inD=ok&dirich[qy,qx]&~Om[qy,qx]
        # guidance v(p->q)
        if (dy,dx)==(0,1): v=gx_guid[py,px]
        elif (dy,dx)==(0,-1): v=-gx_guid[qy,qx]
        elif (dy,dx)==(1,0): v=gy_guid[py,px]
        else: v=-gy_guid[qy,qx]
        use=inO|inD
        diag+=use
        i=np.nonzero(inO)[0]; rows+=list(i); cols+=list(idx[qy[i],qx[i]]); vals+=[-1.0]*len(i)
        b[use]+=v[use]
        j=np.nonzero(inD)[0]; b[j]+=T[qy[j],qx[j]]
    eps=1e-3
    if anchor is not None: b+=eps*anchor[P]
    rows+=list(range(n)); cols+=list(range(n)); vals+=list(diag+eps)
    A=sp.csr_matrix((vals,(rows,cols)),shape=(n,n))
    f=np.zeros((h,w,3),np.float32)
    lu=spl.splu(A.tocsc())
    for c in range(3): f[...,c][P]=lu.solve(b[:,c])
    return f
CEL={'L':dict(shade=(176,109,85),lit=None),
     'R':dict(shade=(173,106,83),lit=(227,163,139),edge=None)}
_rp=catmull([(1152,1020),(1177,1070),(1202,1120),(1222,1162),(1230,1188),(1226,1214),(1217,1242),(1214,1262)],16)
_o=np.argsort(_rp[:,1]); CEL['R']['edge']=lambda y: np.interp(y,_rp[_o,1],_rp[_o,0])
def bare_hand(cur,src,k,dbg=None):
    x0,y0,x1,y1=HB[k]; y0=1030
    I=src[y0:y1,x0:x1].copy(); L=lum(I); g_r=gr(I)
    outs=outside_mask(I); inside=~outs
    ink=L<105
    outline=ink&dil(outs,3)
    skin=inside&~ink&(I[...,0]-I[...,2]>25)&(L>=110)
    bandish=inside&~ink&(sat(I)<40)&(L>140)
    pale=skin&(g_r>=0.755)
    tan=skin&(g_r<0.735)&~dil(pale,1)
    ghost=np.zeros_like(pale)
    for (a,b_,c,d) in GHOST[k]: ghost[b_-y0:d-y0,a-x0:c-x0]=True
    ghost&=inside&~outline
    Om=inside&~outline&dil(pale,3)&~tan
    Om|=ghost
    pure=pale&~dil(ink|bandish,1)&~ghost
    gs,ws=smooth_field(I,pure,2.0); gl,_=smooth_field(I,pure,5.0)
    g=np.where(pure[...,None],I,np.where((ws>0.05)[...,None],gs,gl))
    # designed cel target (flat tones, anti-aliased edge)
    c=CEL[k]; Y=yy[y0:y1,x0:x1]; X=xx[y0:y1,x0:x1]
    T=np.zeros_like(I); T[:]=np.array(c['shade'],np.float32)
    if c['lit'] is not None:
        cov=np.zeros(Om.shape,np.float32)
        for sy in (-0.375,-0.125,0.125,0.375):
            for sx in (-0.375,-0.125,0.125,0.375):
                cov+=((X+sx)>c['edge'](Y+sy)).astype(np.float32)/16
        T=T*(1-cov[...,None])+np.array(c['lit'],np.float32)*cov[...,None]
    gx=np.zeros_like(T); gy=np.zeros_like(T)
    gx[:,:-1]=T[:,:-1]-T[:,1:]; gy[:-1]=T[:-1]-T[1:]
    bothx=np.zeros_like(Om); bothx[:,:-1]=Om[:,:-1]&Om[:,1:]
    bothy=np.zeros_like(Om); bothy[:-1]=Om[:-1]&Om[1:]
    gx[~bothx]=0; gy[~bothy]=0
    dirich=tan&~dil(ink,1)&~Om
    f=poisson(Om,dirich,I,gx,gy,anchor=T)
    out=I.copy()
    a=np.clip((lum(g)-L)/np.maximum(lum(g)-lum(INK[None,None])[0,0],1),0,1)
    crease=Om&(lum(g)-L>20)&~dil(tan,2)&~ghost&~bandish
    keep=crease|(Om&dil(ink,1)&~ghost)
    rep=Om&~keep
    out[rep]=f[rep]
    out[keep]=(I+(1-a[...,None])*(f-g))[keep]
    res=cur.copy(); res[y0:y1,x0:x1]=out
    if dbg is not None: dbg[k]=dict(Om=Om,pure=pure,tan=tan,dirich=dirich,ghost=ghost,f=f,g=g,crease=crease)
    return res

if __name__=='__main__' and 'bare' in sys.argv:
    B2=compose(B,b12)
    for k in 'LR': B2=bare_hand(B2,B2,k)
    B2=dehalo(B2,hand)
    save(B2,D+'/work/s22_B_try.png'); print('ok')


# ---------- 3b. bare fingers and thumb = the clothed fingers (crisper v12 clothed drawing; C/B identical there) ----------
def fingers_from_clothed(Bimg,Cimg):
    """fingertips and thumb tips from the clothed image (crisper v12 linework), blended in below the zone where the
    clothed fingers carry the glove's cast shadow; above that the bare image's own fingers are kept."""
    out=Bimg.copy(); Lc=lum(Cimg)
    gl=(Cimg[...,0]>110)&(Cimg[...,1]<95)&(Cimg[...,0]-Cimg[...,1]>60)
    skin=(Lc>100)&(Cimg[...,0]-Cimg[...,2]>25)&~gl&(np.abs(Cimg-BG).max(2)>=10)
    m=np.zeros((H,W),bool)
    for k,(x0,y0,x1,y1) in HB.items(): m[1185:y1,x0:x1]=True
    fs=skin&m
    n_,lab,st,_=cv2.connectedComponentsWithStats(fs.astype(np.uint8),connectivity=8)
    w=np.zeros((H,W),np.float32); tot=0
    for i in range(1,n_):
        if st[i,4]<40: continue
        comp=dil(lab==i,3)&~dil(gl,4)&m
        ytop=st[i,1]
        ys0=1206 if ytop<1215 else 1248
        t=np.clip((yy-ys0)/8.0,0,1); t=t*t*(3-2*t)
        w=np.maximum(w,comp*t); tot+=int(comp.sum())
    out=Bimg*(1-w[...,None])+Cimg*w[...,None]
    print('finger px from clothed',int((w>0).sum()))
    return out

# ---------- 4. finger division lines: tapered tops where the ghost box ended ----------
def finger_tips_up(img,k):
    x0,y0,x1,y1=HB[k]; gb=GHOST[k][0]; yb=gb[3]
    out=img.copy()
    sub=img[gb[1]-30:yb+14,gb[0]-4:gb[2]+4]; oy,ox=gb[1]-30,gb[0]-4
    L=lum(sub); outs=outside_mask(img[y0:y1,x0:x1])[oy-y0:oy-y0+sub.shape[0],ox-x0:ox-x0+sub.shape[1]]
    ink=(L<100)&~dil(outs,4)
    n,lab,st,_=cv2.connectedComponentsWithStats(ink.astype(np.uint8),connectivity=8)
    made=[]
    for i in range(1,n):
        ys,xs=np.nonzero(lab==i)
        top=ys.min()
        if not (yb-oy-3<=top<=yb-oy+3) or len(ys)<6: continue
        rows=[];cx=[];wd=[]
        for r in range(top,top+7):
            sel=xs[ys==r]
            if len(sel): rows.append(r); cx.append(sel.mean()); wd.append(len(sel))
        if len(rows)<4: continue
        a,b=np.polyfit(rows,cx,1); w=float(np.median(wd))
        col=sub[lab==i].reshape(-1,3); col=col[np.argsort(col.mean(1))[:max(3,len(col)//3)]].mean(0)
        ytop=top+0.5; xtop=a*ytop+b
        L_=9.0; dy=-L_/np.sqrt(1+a*a); dx=a*dy
        pts=[(xtop-3*a*(-1)+ox, ytop+3+oy),(xtop+ox,ytop+oy),(xtop+dx*0.5+ox,ytop+dy*0.5+oy),(xtop+dx+ox,ytop+dy+oy)]
        pts=[(a*(ytop+3)+b+ox,ytop+3+oy),(xtop+ox,ytop+oy),(xtop+dx*0.5+ox,ytop+dy*0.5+oy),(xtop+dx+ox,ytop+dy+oy)]
        cov=stroke_cov(pts,[w*0.9,w*0.85,w*0.5,0.15],n=10)
        cov*=box(gb[0]-6,gb[1],gb[2]+6,yb+8)
        paint(out,cov*0.9,col,mode='darken'); made.append((round(xtop+ox,1),round(ytop+oy,1),round(a,2),w))
    print(k,'finger line tops extended',made)
    return out

# ---------- 5. the s6 butt repaint had leaked onto both forearms (two flat rectangles at y 926-952) ----------
def arm_rects(cur,n):
    s5=load(ST+f'/{n}_s5.png'); s6=load(ST+f'/{n}_s6a.png'); out=cur.copy()
    for (x0,y0,x1,y1) in [(555,920,580,960),(1080,920,1105,960)]:
        d=np.abs(s6-s5).max(2)>3; m=box(x0,y0,x1,y1)&d
        out[m]=s5[m]
    return out

if __name__=='__main__' and 'bare2' in sys.argv:
    B2=compose(B,b12)
    for k in 'LR': B2=bare_hand(B2,B2,k)
    for k in 'LR': B2=finger_tips_up(B2,k)
    B2=dehalo(B2,hand)
    save(B2,D+'/work/s22_B_try.png'); print('ok')

# ---------- 6. rim band continued from the forearm (profile measured on the s20c forearm rows 996-1012) ----------
def trace_local(img,ys,x0,half=5,thr=100):
    xc=x0; pts=[]
    for y in ys:
        a=ink_centre(img,y,xc,half,thr=thr)
        if a and a[1]<=9: xc=a[0]; pts.append((y,a[0]))
    p=np.array(pts,float)
    # local quadratic smoothing (window 17 rows) with one outlier pass
    def sm(p):
        out=[]
        for y,_ in p:
            sel=np.abs(p[:,0]-y)<=8
            cf=np.polyfit(p[sel,0],p[sel,1],2 if sel.sum()>5 else 1); out.append(np.polyval(cf,y))
        return np.array(out)
    s1=sm(p); ok=np.abs(s1-p[:,1])<1.5; p=p[ok]; s2=sm(p)
    return lambda y: float(np.interp(y,p[:,0],s2))
def rim_band(img,ref_img,y0,y1,x_at_ref,skin_side,taper=0,protect_extra=None):
    s=1 if skin_side=='right' else -1
    l=lum(img); out=img.copy()
    cx=trace_local(img,range(990,y1+3),x_at_ref)
    cr=trace_local(ref_img,range(990,1016),x_at_ref)
    bins=np.arange(0,12.01,0.25); acc=np.zeros((len(bins),3)); cnt=np.zeros(len(bins))
    for y in range(996,1012):
        for kk in range(-3,14):
            x=int(round(cr(y)))+s*kk; d=(x-cr(y))*s
            if d<0 or d>12: continue
            i=int(round(d/0.25)); acc[i]+=ref_img[y,x]; cnt[i]+=1
    ok=cnt>0; P=np.zeros_like(acc)
    for c in range(3): P[:,c]=np.interp(bins,bins[ok],acc[ok,c]/cnt[ok])
    Pl=P.mean(1); isb=(P[:,2]>P[:,0]-5)&(Pl>140)
    d0=bins[np.argmax(Pl>150)]; dend=bins[np.nonzero(isb)[0].max()]+1.0
    Pf=lambda d: np.array([np.interp(d,bins,P[:,c]) for c in range(3)])
    ink=l<110
    outl=np.zeros((H,W),bool)
    for y in range(y0,y1+1): outl[y,max(0,int(cx(y))-12):int(cx(y))+13]=True
    # other lines are protected only when they are real strokes (component of >=12 dark px), not specks
    oth=(ink&~outl)
    n_,lab_,st_,_=cv2.connectedComponentsWithStats((l<110).astype(np.uint8),connectivity=8)
    big=np.isin(lab_,np.nonzero(st_[:,4]>=12)[0])&(lab_>0)
    protect=dil(oth|(ink&outl&big&~dil(np.isin(lab_,[lab_[int(round(y)),int(round(cx(y)))] for y in range(y0,y1+1)]),0)),1)
    if protect_extra is not None: protect|=protect_extra
    bad=((sat(img)<40)&(l>90)&(l<235))|(l>234)|((img[...,2]>img[...,0]-5)&(l>140))
    skin_ok=~bad&~ink&(l>100)
    f,w=smooth_field(img,skin_ok,2.5)
    n=0
    for y in range(y0,y1+1):
        sc=1.0 if taper<=0 else float(np.clip((y1-y)/taper,0,1))
        for kk in range(0,16):
            x=int(round(cx(y)))+s*kk; d=(x-cx(y))*s
            if d<0 or protect[y,x]: continue
            if d<d0: continue
            if l[y,x]<60: continue
            if d<=dend:
                dd=d0+(d-d0)/max(sc,1e-3) if sc<1 else d
                col=Pf(min(dd,12))
                if dd>dend: col=f[y,x] if w[y,x]>0.02 else img[y,x]
                out[y,x]=col; n+=1
            elif d<=dend+6 and (bad[y,x] or (d<=dend+4 and l[y,x]<lum(f[y:y+1,x:x+1])[0,0]-15)) and w[y,x]>0.02:
                out[y,x]=f[y,x]; n+=1
    print('rim_band d0 %.2f dend %.2f painted %d'%(d0,dend,n))
    return out

# ---------- 7. palm: a little lighter and pinker on the body side of the hand body, soft ----------
PALM={'L':dict(side=+1,x_out=lambda y: 470-(y-1010)*0.40,rows=(1098,1236),thumb=(455,1183)),
      'R':dict(side=-1,x_out=lambda y: 1190+(y-1010)*0.36,rows=(1098,1236),thumb=(1198,1183))}
def palm_tint(img,k,amt=(1.065,1.055,1.11)):
    x0,y0,x1,y1=HB[k]; c=PALM[k]; out=img.copy()
    I=img[y0:y1,x0:x1]; L=lum(I); Y=yy[y0:y1,x0:x1]; X=xx[y0:y1,x0:x1]
    outs=outside_mask(I)
    skin=~outs&(L>105)&(I[...,0]-I[...,2]>25)
    # distance (px) from the outer (little-finger) edge line, across the hand toward the body side
    dx=(X-np.vectorize(c['x_out'])(Y))*c['side']
    wx=np.clip((dx-14)/26.0,0,1); wx=wx*wx*(3-2*wx)
    r0,r1=c['rows']; wy=np.clip((Y-r0)/22.0,0,1)*np.clip((r1-Y)/22.0,0,1); wy=wy*wy*(3-2*wy)
    tx,ty=c['thumb']; notthumb=~(((X-tx)*c['side']>0)&(Y>ty))
    wgt=cv2.GaussianBlur((wx*wy*notthumb).astype(np.float32),(0,0),3.0)*skin
    fac=1+(np.array(amt,np.float32)-1)[None,None]*wgt[...,None]
    out[y0:y1,x0:x1]=np.where(skin[...,None],I*fac,I)
    return out

if __name__=='__main__' and 'all' in sys.argv:
    glove=lambda im: (im[...,0]>110)&(im[...,1]<95)&(im[...,0]-im[...,1]>60)
    # clothed
    C2=compose(C,c12); C2=arm_rects(C2,'C')
    gm=dil(glove(C2),2)
    C2=rim_band(C2,C,1010,1043,475.5,'right',protect_extra=gm)
    C2=rim_band(C2,C,1010,1066,541.0,'left',protect_extra=gm)
    C2=rim_band(C2,C,1010,1046,1188.0,'left',protect_extra=gm)
    C2=rim_band(C2,C,1010,1070,1119.5,'right',protect_extra=gm)
    C2=dehalo(C2,hand)
    # bare
    B2=compose(B,b12); B2=arm_rects(B2,'B')
    B2=fingers_from_clothed(B2,compose(C,c12))
    for k in 'LR': B2=bare_hand(B2,B2,k)
    for k in 'LR': B2=finger_tips_up(B2,k)
    B2=rim_band(B2,B,1010,1186,475.5,'right',taper=16)
    B2=rim_band(B2,B,1010,1098,541.0,'left',taper=14)
    B2=rim_band(B2,B,1010,1186,1188.0,'left',taper=16)
    B2=rim_band(B2,B,1010,1150,1119.5,'right',taper=16)
    for k in 'LR': B2=palm_tint(B2,k)
    B2=dehalo(B2,hand)
    # leftover fingertips of the v14a (spread) hands outside the hand boxes -> background (v13/v12 are empty there)
    c13=load('c13'); strip=box(270,960,330,1360)&(np.abs(c13-BG).max(2)<=12)
    C2[strip]=BG; B2[strip]=BG
    # one faint inherited halo pixel column beside the hair outline (677,315-322)
    fp=box(677,312,680,326)&(lum(C2)>185); C2[fp]=BG
    fp=box(677,312,680,326)&(lum(B2)>185); B2[fp]=BG
    stage_save('s22',C2,B2); print('saved s22')
