"""v14 feet. Bare feet = the clothed feet with the flip-flops removed (DECISIONS E): same silhouette, same toes,
the sole contour on the clothed footbed line. Shared sole band (clothed + bare) and the bare Y-strap marks."""
import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/herleft/tools')
from lib14 import *
from lib import _g1d
def median_filter(v,k):
    r=k//2; vp=np.r_[np.full(r,v[0]),v,np.full(r,v[-1])]
    return np.array([np.median(vp[i:i+k]) for i in range(len(v))],np.float32)
BGC=np.array([201,201,201],np.float32)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
X=np.arange(W,dtype=np.float32)
ff=mask('ff'); P=ff>0.5
n,lab,st,_=cv2.connectedComponentsWithStats(P.astype(np.uint8),8)
FARSTRAP=lab==1
def sm(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
# ---------- geometry (all measured on the clothed drawing) ----------
ys_=np.full(W,np.nan,np.float32)
for x in range(645,990):
    r=np.nonzero(P[2330:2405,x])[0]
    if not len(r): continue
    s=np.split(r,np.nonzero(np.diff(r)>1)[0]+1)[-1]
    if s[-1]+2330>=2380: ys_[x]=2330+s[0]
bad=((X>=812)&(X<=862))|(X<665)
ok=~np.isnan(ys_)&~bad&(X<=948)
YS=np.interp(X,X[ok],ys_[ok]).astype(np.float32)
YS=median_filter(YS,5)
YS[673:745]=_g1d(YS,0.9)[673:745]
YS[745:956]=_g1d(YS,2.0)[745:956]
def ysl(x): return np.interp(x,X,YS)+1.3          # near sole ink centre
# near-foot top contour: big toe top -> (under the strap) -> near leg front line
NT=[(664.0,2343.5),(668,2340.6),(676,2339.6),(688,2338.6),(700,2338.2),(712,2333.0),(724,2327.0),(736,2320.5),(750,2311.8),(765,2303.3),(780,2295.6),(792,2287.6),(804,2279.6),(816,2271.2),(828,2260.6)]
NTx=np.array([p[0] for p in NT],np.float32); NTy=np.array([p[1] for p in NT],np.float32)
def nt(x): return np.interp(x,NTx,NTy)
# near big toe tip: front line (kept as drawn, x~664) -> bottom
TIP=[(663.8,2350.5),(664.6,2354.5),(667.0,2357.2),(670.5,2358.8),(673.5,2360.6)]
# far foot: sole (on the far footbed top) and the dorsum under the far strap
FS=[(651.5,2298.5),(652.5,2305),(655.5,2311),(661,2315.6),(672,2317.6),(690,2317.4),(705,2318.3),(720,2319.0),(733,2319.3),(742,2318.6)]
FSc=catmull(FS,n=20)
def fs(x): return np.interp(x,FSc[:,0],FSc[:,1])
FD=[(684,2283.6),(692,2281.9),(700,2278.9),(710,2275.3),(720,2271.8),(726,2269.6),(734,2265.8)]
FDx=np.array([p[0] for p in FD],np.float32); FDy=np.array([p[1] for p in FD],np.float32)
def fd(x): return np.interp(x,FDx,FDy)
HEEL=[(935,None),(946,None),(955,2357.5),(961,2350.5),(963.6,2342),(964.2,2332),(962.2,2318)]
def heelx(y):   # heel back line centre, rows 2290-2345 (measured rightmost dark run centre)
    return np.interp(y,[2290,2305,2320,2335,2345],[954.5,959.0,962.5,964.5,962.5])
def run(T, log=True):
    out=T.copy(); L=lum(T); sk=skinness(T)
    zone=(yy>=2255)&(yy<=2405)&(xx>=630)&(xx<=995)
    bgT=bgmask(T)
    plumish=(ff>0.03)
    # ---- regions that stay body ----
    near_in=(yy<ysl(X)[None,:]-0.2)&(yy>nt(np.clip(X,664,828))[None,:]+0.2)&(xx>=652)&(xx<=heelx(np.clip(yy,2290,2345))+1.0)
    near_in&=(yy>=2338)|(xx>=700)
    far_in=(yy<fs(np.clip(X,651.5,742))[None,:]-0.2)&(xx>=650)&(xx<=800)&(yy>=2255)
    far_in&=~((xx>=684)&(xx<=734)&(yy<fd(np.clip(X,684,734))[None,:]-0.2))
    far_in&=(yy<nt(np.clip(X,664,828))[None,:]-0.2)|(xx<652)
    # strap pixels inside each foot become skin
    rimz=(yy>nt(np.clip(X,664,828))[None,:]-2.0)&(yy<nt(np.clip(X,664,828))[None,:]+9)&(xx>=744)&(xx<=830)
    rimpx=rimz&(((T[...,2]>T[...,0]-12)&(L>150)) | ((L<70)&(np.abs(yy-nt(np.clip(X,664,828))[None,:])<2.5)))
    ntY=nt(np.clip(X,664,828))[None,:]
    online=np.abs(yy-ntY)<2.2
    d5=lambda m,k: cv2.dilate(m.astype(np.uint8),np.ones((k,k),np.uint8)).astype(bool)
    nearstrap=(plumish|(d5(P&~FARSTRAP,5)&(yy>=2318)&(xx>=700)))&zone&near_in&(xx>=690)&~rimpx&~online
    farstrap=(plumish|d5(FARSTRAP,5))&zone&far_in&(xx>=670)&~nearstrap&~rimpx&~online
    farstrap|=far_in&zone&(xx>=725)&(xx<=800)&(yy>ntY-9)&~online&~rimpx&((L<110)|plumish)
    nearstrap|=near_in&zone&(xx>=725)&(xx<=800)&(yy<ntY+12)&(yy>ntY+2.2)&~rimpx&((L<110)|plumish)
    keep=(~plumish&~bgT&zone)|nearstrap|farstrap|rimpx
    keep&=~((xx>=652)&(yy>=2337)&~near_in&(yy>=ysl(X)[None,:]-2))   # below the near sole
    hcp=catmull([(935,ysl(935)),(946,ysl(946)-0.4),(955,2357.5),(961,2350.5),(963.6,2342),(964.2,2332),(962.2,2318)],n=30)
    solep=[(x,ysl(x)+0.2) for x in np.arange(673,935,1.0)]
    polyp=solep+[(float(a),float(b)+0.2) for a,b in hcp]+[(966.0,2318),(964.8,2310),(963.5,2300),(1000,2300),(1000,2410),(640,2410),(640,ysl(673)+0.2)]
    below=poly(polyp)>0.5
    keep&=~(below&zone&(xx>=660))
    nk,lk,sk2,_=cv2.connectedComponentsWithStats((keep|~zone).astype(np.uint8),8)
    mainc=1+np.argmax(sk2[1:,4]); keep&=(lk==mainc)
    remove=zone&~keep
    # ---- skin fills ----
    def fill(img,reg,src,sig):
        # column-wise: interpolate between the clean skin just above and just below each run of the region
        o=img.copy(); c=src&~reg
        num=cv2.GaussianBlur(img*c[...,None].astype(np.float32),(0,0),sig); den=cv2.GaussianBlur(c.astype(np.float32),(0,0),sig)[...,None]
        ref=num/np.maximum(den,1e-4)
        for x in np.nonzero(reg.any(0))[0]:
            col=np.nonzero(reg[:,x])[0]
            for r in np.split(col,np.nonzero(np.diff(col)>1)[0]+1):
                a,b=r[0],r[-1]
                up=[y for y in range(a-1,max(a-14,0),-1) if c[y,x]][:3]
                dn=[y for y in range(b+1,min(b+14,H)) if c[y,x]][:3]
                if up: cu=img[up,x].mean(0); yu=np.mean(up)
                if dn: cd=img[dn,x].mean(0); yd=np.mean(dn)
                for y in r:
                    if up and dn: t=(y-yu)/max(yd-yu,1); v=cu*(1-t)+cd*t
                    elif up: v=cu
                    elif dn: v=cd
                    else: v=ref[y,x]
                    o[y,x]=v
        # light smoothing across columns inside the region only
        bl=cv2.GaussianBlur(o,(0,0),1.2); w=cv2.erode(reg.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)
        o[w]=bl[w]
        return o
    regN=cv2.dilate(nearstrap.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)&near_in&~(L<70)
    regN|=nearstrap
    nearskin=(sk>0.6)&(L>120)&~cv2.dilate(plumish.astype(np.uint8),np.ones((5,5),np.uint8)).astype(bool)&near_in&(xx>=680)&(xx<=900)
    out=harmonic_fill(out,regN,nearskin,iters=500)
    regF=cv2.dilate(farstrap.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)&far_in
    regF|=farstrap
    farskin=(sk>0.6)&(L>110)&~cv2.dilate(plumish.astype(np.uint8),np.ones((5,5),np.uint8)).astype(bool)&far_in&(xx>=690)&(yy<=2312)
    out=harmonic_fill(out,regF,farskin,iters=500)
    out[remove]=BGC
    # ---- junction: near dorsum line between the toe and x 800 (both straps used to cross it) ----
    RIMP=np.array([(2.6,(150,150,158)),(3.4,(210,208,216)),(4.5,(205,201,208)),(5.5,(198,192,199)),(6.5,(212,201,204)),(7.5,(205,172,166)),(8.5,(190,130,110))],dtype=object)
    rk=np.array([r[0] for r in RIMP],np.float32); rc=np.array([r[1] for r in RIMP],np.float32)
    src=out.copy()
    for x in range(700,801):
        n0=float(nt(x)); taper=float(np.clip((x-705)/40.0,0,1))
        upc=[src[y,x] for y in range(int(n0-16),int(n0-5)) if far_in[y,x] and skinness(src[y:y+1,x:x+1])[0,0]>0.6 and lum(src[y:y+1,x:x+1])[0,0]>110 and not remove[y,x]]
        dnc=[src[y,x] for y in range(int(n0+11),int(n0+20)) if skinness(src[y:y+1,x:x+1])[0,0]>0.6 and lum(src[y:y+1,x:x+1])[0,0]>120]
        fu=np.median(np.array(upc),0) if len(upc)>=2 else None
        nd=np.median(np.array(dnc),0) if len(dnc)>=2 else src[int(n0+14),x]
        for y in range(int(n0-10),int(n0+12)):
            k=y-n0
            if k< -2.0:
                if fu is not None and far_in[y,x] and not remove[y,x] and (k>-6 or lum(out[y:y+1,x:x+1])[0,0]<110): out[y,x]=fu
            elif k<=2.6:
                out[y,x]=fu if (fu is not None and k<0 and not remove[y,x]) else (out[y,x] if k<0 else rc[0])
            else:
                kk=2.6+(k-2.6)/max(taper,0.15) if taper<1 else k
                if kk<8.5:
                    c=np.array([np.interp(kk,rk,rc[:,j]) for j in range(3)],np.float32)
                    a=float(np.clip((8.5-kk)/1.0,0,1))*min(1.0,taper*1.5+0.2)
                    out[y,x]=c*a+nd*(1-a) if kk>7.5 else c*min(1.0,taper*1.5+0.2)+nd*(1-min(1.0,taper*1.5+0.2))
                else:
                    out[y,x]=nd
    # ---- ink ----
    ink=np.zeros((H,W),np.float32)
    xs=np.arange(673,950,dtype=np.float32)
    ink=np.maximum(ink,stroke(np.stack([xs,ysl(xs)],1),np.interp(xs,[673,745,760,950],[2.5,2.6,2.9,2.9])))
    tip=catmull(TIP,n=12); ink=np.maximum(ink,stroke(tip,np.interp(np.linspace(0,1,len(tip)),[0,0.3,1],[2.4,2.9,2.9])))
    hc=catmull([(935,ysl(935)),(946,ysl(946)-0.4),(955,2357.5),(961,2350.5),(963.6,2342),(964.2,2332),(962.2,2318)],n=30)
    ink=np.maximum(ink,stroke(hc,np.interp(np.linspace(0,1,len(hc)),[0,0.6,1],[2.9,3.3,3.3])))
    ntp=np.array([(x,nt(x)+0.3) for x in np.arange(664,808,0.5)],np.float32)
    ink=np.maximum(ink,stroke(ntp,np.interp(ntp[:,0],[664,668,700,760,808],[2.2,2.6,2.8,3.6,3.7])))
    ink=np.maximum(ink,stroke(FSc,np.interp(np.linspace(0,1,len(FSc)),[0,0.1,0.85,1],[2.2,2.6,2.6,1.2])))
    fdp=np.array([(x,fd(x)) for x in np.arange(684,734,0.5)],np.float32)
    ink=np.maximum(ink,stroke(fdp,2.6))
    out=out*(1-ink[...,None])+INK*ink[...,None]
    if log: print('feet14 bare: remove',int(remove.sum()),'nearstrap',int(nearstrap.sum()),'farstrap',int(farstrap.sum()))
    return out, dict(nearstrap=nearstrap,farstrap=farstrap,near_in=near_in,far_in=far_in)

# ---------------- sole band + strap marks (applied after the body pale map) ----------------
PINK=np.array([0.99,0.96,0.965],np.float32)
def band_masks():
    # near sole band: thin rim under the toes, ~9 px along the outer edge, rising up the heel back
    w=4.0*(1-sm(742,792,X))+9.0*sm(742,792,X)
    w=w+17.0*sm(905,962,X)
    top=ysl(X)-1.0-w
    near=np.clip(yy-top[None,:]+0.5,0,1)*(yy<ysl(X)[None,:]+2)*((xx>=655)&(xx<=968)&(yy>=2300))
    # far foot: thin rim under the toes along the far sole line
    fsx=np.clip(X,651.5,742); wf=3.8
    far=np.clip(yy-(fs(fsx)-1.0-wf)[None,:]+0.5,0,1)*(yy<fs(fsx)[None,:]+2)*((xx>=653)&(xx<=742)&(yy>=2290))
    return np.clip(cv2.GaussianBlur(near.astype(np.float32),(0,0),0.55),0,1), np.clip(cv2.GaussianBlur(far.astype(np.float32),(0,0),0.55),0,1)
def revert_old_band(img, region):
    """take the old (v12, stair-stepped) pale sole/toe band back to tan: pale skin pixels in `region` are replaced
    by a harmonic fill from the tan skin around them; ink kept"""
    L=lum(img); sk=skinness(img)
    tan=(sk>0.7)&(img[...,1]<168)&(L>100)
    old=region&(sk>0.3)&(img[...,1]>=168)&(L>140)
    old=cv2.dilate(old.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)&region&(L>95)&~(L<80)
    return harmonic_fill(img,old,tan&~old,iters=300), old
def paint_pale(img, cov, pink=True):
    sk=skinness(img)
    p=pale_of(img)*(PINK if pink else 1.0)
    w=(cov*np.clip((sk-0.3)/0.4,0,1))[...,None]
    return img*(1-w)+p*w
def strap_marks(m):
    """pale Y-strap marks (bare): the strap shapes on the skin, drawn with a crisp 1-2 px edge"""
    s=(m['nearstrap']|m['farstrap']).astype(np.uint8)
    s=cv2.morphologyEx(s,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    s=cv2.erode(s,np.ones((2,2),np.uint8))
    sm_=cv2.GaussianBlur(s.astype(np.float32),(0,0),1.2)
    return np.clip((sm_-0.5)*2.2+0.5,0,1)
