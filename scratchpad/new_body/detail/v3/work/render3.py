"""v3 eyes: paint on T5's own pixels (supersampled 4x on a nearest-neighbour copy, so untouched pixels come back exactly).
E1 = T5 eyes finished; E2 = E1 + heavier upper lid in both eyes (T5's own lid stroke warped down), wing, wash.
Usage: python3 render3.py E1 E2 [--dbg]"""
import sys, json, numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
DET='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/detail'
sys.path.insert(0,DET+'/E/code'); from geom import EYES, hair_R
OUT=DET+'/v3'
S=4
T5u8=np.asarray(Image.open(DET+'/../tall5/T5.png').convert('RGB'))
T5=T5u8.astype(np.float32)/255
LUM=lambda a: 0.3*a[...,0]+0.59*a[...,1]+0.11*a[...,2]
L5=LUM(T5)*255
def hexc(s): s=s.lstrip('#'); return np.array([int(s[i:i+2],16) for i in (0,2,4)],np.float32)/255
def ss(a,b,v): t=np.clip((v-a)/(b-a),0,1); return t*t*(3-2*t)
def lerp(a,b,t): return a+(b-a)*t
def mix(img,col,al): al=np.clip(al,0,1)[...,None]; return img*(1-al)+np.asarray(col,np.float32)*al
def ip(p,x): return np.interp(x,p[:,0],p[:,1])
def gb(a,s): return cv2.GaussianBlur(a.astype(np.float32),(0,0),s)
def densify(ctrl,step=0.05):
    ctrl=np.asarray(ctrl,float); seg=np.diff(ctrl,axis=0); Lg=np.hypot(*seg.T); t=np.concatenate([[0],np.cumsum(Lg)])
    s=np.arange(0,t[-1]+1e-9,step); return np.stack([np.interp(s,t,ctrl[:,0]),np.interp(s,t,ctrl[:,1])],1)
def bez(p0,p1,p2,n=90):
    t=np.linspace(0,1,n)[:,None]; return (1-t)**2*p0+2*(1-t)*t*p1+t*t*p2
def stroke_alpha(pts,wid,alp,xx,yy,soft=1.0):
    """anti-aliased variable-width stroke; soft = edge ramp width in 1x px"""
    tr=cKDTree(pts); q=np.stack([xx.ravel(),yy.ravel()],1)
    d,i=tr.query(q,distance_upper_bound=6.0); ok=np.isfinite(d); out=np.zeros(len(q),np.float32)
    ii=i[ok]; out[ok]=np.clip((wid[ii]/2-d[ok])/soft+0.5,0,1)*alp[ii]; return out.reshape(xx.shape)

# ---------- per-eye lid geometry on T5 (1x columns) ----------
DELTA={'L':np.array([(950,0),(970,0),(980,0.8),(988,1.7),(995,2.4),(1003,2.8),(1010,3.0),(1016,3.0),(1022,2.6),(1028,1.9),(1034,1.0),(1038,0.6),(1046,0.45),(1056,0.25),(1070,0)]),
       'R':np.array([(860,1.6),(882,1.8),(888,2.4),(894,2.8),(900,2.8),(906,2.6),(911,2.0),(916,1.0),(921,0.3),(925,0),(940,0)])}
BBX=np.array([882,883,884,886,888,894,895,896,897,900,902,905,909,912,914,916,918],float)
BBY=np.array([348.5,346.5,343.6,342.6,341.6,341.6,343.0,342.4,341.6,341.6,341.0,340.6,340.4,341.6,342.6,343.4,344.0])
BBY=np.convolve(np.pad(BBY,1,mode='edge'),[0.25,0.5,0.25],'valid')
def lockx(y): return 888.3-0.26*(y-308)

def lid_cols(eid):
    E=EYES[eid]; x0,x1,y0,y1=E['box']; top,bot=E['top'],E['bot']
    cols={}
    for x in range(x0,x1+1):
        xin,xout=top[0,0],top[-1,0]
        if eid=='L':
            if xin<=x<=xout:
                B=ip(top,x); Cc=ip(bot,x)-1.0
                y=int(np.floor(B));
                while y>310 and L5[y,x]<120: y-=1
                T=y+0.5
            elif x>xout and x<=1057:
                ys=[y for y in range(318,342) if L5[y,x]<110]
                if not ys: continue
                T=ys[0]-0.5; y=ys[0]
                while L5[y,x]<110: y+=1
                B=y-0.5; Cc=B+6.0
            else: continue
            dl=float(np.interp(x,DELTA['L'][:,0],DELTA['L'][:,1]))
        else:
            if not (881<=x<=919): continue
            B=max(ip(top,x),np.interp(x,BBX,BBY)) if x<=918 else ip(top,x)
            Cc=ip(bot,x)-1.5
            y=int(np.floor(B));
            while y>333 and L5[y,x]<120: y-=1
            T=max(y+0.5,334.0)
            dl=float(np.interp(x,DELTA['R'][:,0],DELTA['R'][:,1]))
        cols[x]=dict(T=T,B=B,C=Cc,d=dl)
    # keep the opening open: delta at most 45% of what is below the stroke; smooth along x
    xs=np.array(sorted(cols)); d=np.array([min(cols[x]['d'],0.45*(cols[x]['C']-cols[x]['B'])) for x in xs])
    d=np.maximum(d,0); d=ndi.gaussian_filter1d(d,1.2,mode='nearest')
    for x,v in zip(xs,d): cols[x]['d']=float(v)
    return cols

def warp_map(eid,cols,variant):
    """1x source-row map for the eye box (identity for E1)."""
    E=EYES[eid]; x0,x1,y0,y1=E['box']; H=y1-y0+1; W=x1-x0+1
    my=np.tile(np.arange(y0,y1+1,dtype=np.float32)[:,None],(1,W)); dmap=np.zeros((H,W),np.float32)
    if variant!='E2': return my,dmap
    for x,c in cols.items():
        T,B,Cc,d=c['T'],c['B'],c['C'],c['d']; A=T-7.0
        if d<=0.01: continue
        j=x-x0
        for i in range(H):
            y=y0+i
            if y<=A: s=y
            elif y<T+d: s=A+(y-A)*(T-A)/(T+d-A)
            elif y<=B+d: s=y-d
            elif y<Cc: s=B+(y-B-d)*(Cc-B)/(Cc-B-d)
            else: s=y
            my[i,j]=s; dmap[i,j]=y-s
    if eid=='R':   # never move the hair lock: fade the warp out over 5 px from the lock edge
        yy,xx=np.mgrid[y0:y1+1,x0:x1+1].astype(np.float32)
        f=ss(lockx(yy)+0.8,lockx(yy)+5.0,xx)
        my=yy+(my-yy)*f; dmap*=f
    if eid=='L':
        yy,xx=np.mgrid[y0:y1+1,x0:x1+1].astype(np.float32)
        f=1-ss(1056.5,1058.5,xx); my=yy+(my-yy)*f; dmap*=f
    return my,dmap

def render_eye(eid,variant,dbg=False):
    E=EYES[eid]; x0,x1,y0,y1=E['box']; E2=(variant=='E2')
    sub=T5[y0:y1+1,x0:x1+1].copy(); H,W=sub.shape[:2]
    cols=lid_cols(eid)
    my,dmap=warp_map(eid,cols,variant)
    mx=np.tile(np.arange(W,dtype=np.float32),(H,1))
    subw=cv2.remap(sub,mx,(my-y0).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    subw=np.where((np.abs(dmap)>1e-4)[...,None],np.clip(subw,0,1),sub)
    base=np.repeat(np.repeat(subw,S,0),S,1)
    h,w=base.shape[:2]
    xs=x0+(np.arange(w)+0.5)/S-0.5; ys=y0+(np.arange(h)+0.5)/S-0.5; xx,yy=np.meshgrid(xs,ys)
    Lb=LUM(base)*255
    L4=np.repeat(np.repeat(L5[y0:y1+1,x0:x1+1],S,0),S,1)
    cx_=np.array(sorted(cols)); dcol=np.array([cols[x]['d'] for x in cx_]) if E2 else np.zeros(len(cx_))
    Dx=lambda x: np.interp(x,cx_,dcol,left=0,right=0)
    Tcol=np.array([cols[x]['T'] for x in cx_])
    top,bot=E['top'],E['bot']; xin,xout=top[0,0],top[-1,0]
    Yt0=ip(top,xx); Yb0=ip(bot,xx)
    if eid=='R': Yt0=np.where((xx>=882)&(xx<=918),np.maximum(Yt0,np.interp(xx,BBX,BBY)),Yt0)
    Yt=Yt0+Dx(xx)
    inx=(xx>=xin)&(xx<=xout)
    # protection (4x)
    if eid=='L': prot=(xx>1058.6)|((L4<150)&(yy<318)&(xx<1000))
    else: prot=hair_R(xx,yy,L4)|(xx<lockx(yy)+0.6)
    img=base.copy()
    rng=np.random.default_rng(5 if eid=='L' else 6)
    # opening coverage (soft): below the (new) lid edge, above the lower lid
    covT=ss(Yt-0.9,Yt+0.9,yy); covB=1-ss(Yb0-(0.9 if eid=='L' else 1.6),Yb0+(0.5 if eid=='L' else -0.4),yy)
    covO=covT*covB*inx
    # ---------- sclera: T5's own shading, recoloured (cool grey-mauve under the lid, warm white below, pink inner corner) ----------
    cx,cy,ax,by=E['iris']; pcx,pcy,pw,ph=E["pupil"]; pw=pw+0.35
    e=np.sqrt(((xx-cx)/ax)**2+((yy-cy)/by)**2)
    t=np.clip((Lb-105)/(232-105),0,1)[...,None]
    tgt=lerp(hexc('8E7F8E'),hexc('ECE3E2'),t**0.9)
    scm=covO*(1-ss(0.92,1.0,e)*0+0)*(Lb>70)*(e>0.97)
    img=mix(img,tgt,scm*0.72)
    # a touch more shadow right under the lid edge (follows the lowered lid in E2), deeper toward the corners
    xin_,xout_=E['eye_x']; tc=np.clip((xx-xin_)/(xout_-xin_),0,1)
    corner=1-np.sin(np.pi*tc)**0.6
    sh=(1-ss(0.0,4.5,yy-Yt))*0.22+corner*0.10
    img=mix(img,hexc('857586'),sh*scm)
    ixx,iyy=E['inner']; ixx+=(2.0 if eid=='L' else -1.8); iyy-=0.8
    pk=np.exp(-((xx-ixx)**2+(yy-iyy)**2)/(2*2.0**2))*ss(90,140,Lb)*covB
    img=mix(img,hexc('DA948F'),pk*0.70)
    # ---------- iris (painted, then softened) ----------
    Ytc=float(ip(top,cx)+(Dx(cx) if E2 else 0))
    if eid=='R': Ytc=float(max(ip(top,cx),np.interp(cx,BBX,BBY))+Dx(cx))
    Hc=float(ip(bot,cx)-Ytc)
    v=np.clip((yy-Yt)/Hc,0,1.2)
    body=lerp(hexc('5C0919'),hexc('7C1428'),ss(0.40,0.85,v)[...,None])
    shc=lerp(hexc('170306'),hexc('420813'),np.clip(v/0.50,0,1)[...,None])
    col=lerp(shc,body,ss(0.34,0.64,v)[...,None])
    hw=np.clip(1-((xx-cx)/(ax*0.88))**2,0,1)**0.6
    pool=lerp(hexc('9A1F35'),hexc('B22F44'),ss(0.80,0.95,v)[...,None])
    col=mix(col,pool,ss(0.62,0.92,v)*hw*(1-ss(0.80,0.92,e))*(0.55+0.45*ss(0.3,0.7,e)))
    th=np.arctan2(yy-pcy,xx-pcx); rp=np.hypot(xx-pcx,(yy-pcy)/1.06); rc=7.8
    frng=np.random.default_rng(23 if eid=='L' else 29); NF=24
    for k in range(NF):
        tk=2*np.pi*k/NF+frng.uniform(-0.12,0.12); wk=frng.uniform(0.6,0.95); ek=frng.uniform(0.70,0.88); ok_=frng.uniform(0.22,0.36)
        r0=rc*frng.uniform(1.02,1.30); cur=frng.uniform(-0.015,0.015)
        ad=np.abs(np.angle(np.exp(1j*(th-tk-cur*(rp-rc)))))*rp
        c=np.exp(-(ad/(0.5*wk))**2)*ss(r0,r0+1.8,rp)*(1-ss(ek-0.18,ek,e))*(0.35+0.65*ss(0.15,0.5,v))*ok_
        col=mix(col,hexc('A01E34') if frng.random()<0.55 else hexc('4E0915'),c)
    # limbal ring: soft inside, a little firmer outside
    col=mix(col,lerp(hexc('480A15'),hexc('33050D'),ss(0.93,1.0,e)[...,None]),ss(0.78,0.93,e)*0.9)
    p1,p2=rng.uniform(0,6.28,2)
    nz=0.6*np.sin(7*th+p1)+0.4*np.sin(12*th+p2)
    dcl=np.abs(rp-rc*(1+0.035*nz)); low=np.sin(th)
    gap=0.45+0.55*ss(-0.9,0.2,np.sin(3*th+p2)+0.4*np.sin(5*th+p1))
    ca2=np.exp(-(dcl/0.6)**2)*gap*(0.24+0.30*ss(-0.3,0.8,low))*(0.3+0.7*ss(0.25,0.55,v))
    col=mix(col,lerp(hexc('B83A4A'),hexc('C84658'),ss(0,1,low)[...,None]),ca2)
    for ang,rad,cc in [(0.45,1.32,'D8646C'),(1.3,1.38,'D8646C'),(2.4,1.30,'C95A3E')]:
        fx=pcx+np.cos(ang)*rc*rad; fy=pcy+np.sin(ang)*rc*rad*1.06
        col=mix(col,hexc(cc),np.exp(-((xx-fx)**2+(yy-fy)**2)/(2*0.45**2))*0.5)
    if eid=='R': col=col*0.86
    pe=np.sqrt(((xx-pcx)/pw)**2+((yy-pcy)/ph)**2)
    col=mix(col,hexc('34050C'),(1-ss(1.0,1.35,pe))*0.7)
    col=mix(col,hexc('14030A'),np.clip((1-pe)*pw*1.6+0.5,0,1))
    # deepen the top again under the lid so it melts into the stroke
    col=mix(col,hexc('16050A'),(1-ss(0.0,0.22,v))*0.75)
    col=mix(col,hexc('2A050B'),ss(Yb0-2.2,Yb0-0.2,yy)*0.9)
    col=cv2.GaussianBlur(col.astype(np.float32),(0,0),1.9)   # ~0.47 px at 1x: painted, not vector
    covI=np.clip((1-e)*ax*1.4+0.5,0,1)
    covI=gb(covI,0.8)
    ia=covI*covO
    if eid=='R': ia=ia*(1-ss(Yb0-2.6,Yb0-1.4,yy))   # keep T5's darker lower contour on his right eye
    img=mix(img,col,ia)
    # ---------- catchlights: one small soft main + soft pink lower ----------
    mcx,mcy=E['catch1']; mcy=mcy+float(Dx(mcx))
    r=np.hypot(xx-mcx,(yy-mcy)*1.08)
    k1=0.95 if eid=='L' else 0.82
    a_core=np.clip((1.45-r)/0.9+0.5,0,1)*k1
    a_halo=np.exp(-(r/2.1)**2)*0.30
    img=mix(img,hexc('F4C4C8'),a_halo*ia)
    img=mix(img,hexc('FFF2EF'),gb(a_core,1.0)*ia)
    c2x,c2y=E['catch2']; s2=np.hypot(xx-c2x,(yy-c2y)*1.2)
    img=mix(img,hexc('E9A6B0'),np.exp(-(s2/1.35)**2)*(0.62 if eid=='L' else 0.50)*ia)
    # ---------- upper lid line: T5's own stroke, with painterly value change; deeper at the outer third ----------
    stm=(Lb<75)&(yy<Yt+1.0)&~prot
    if eid=='L': stm&=(xx>966)&(xx<1058.5)&(yy>318)
    else: stm&=(xx>lockx(yy)+0.6)&(xx<924)&(yy>333.5)
    stf=stm.astype(np.float32); inner_=ss(0.3,0.75,gb(stf,2.2))*stf
    nzr=rng.normal(0,1,(h,w)).astype(np.float32)
    nz1=gb(nzr,1.0); nz1=cv2.GaussianBlur(nz1,(0,0),sigmaX=9.0,sigmaY=1.6); nz1/=max(np.abs(nz1).max(),1e-6)
    lt=np.clip(0.18+0.55*nz1,0,0.4)
    if eid=='L': outer=ss(1022,1036,xx); innerz=1-ss(976,992,xx)
    else: outer=1-ss(886,896,xx); innerz=ss(906,916,xx)
    img=mix(img,hexc('3E1B17'),inner_*lt*(1-outer*0.7)+innerz*stf*0.25)
    img=mix(img,hexc('0A0303'),inner_*outer*0.45)
    # ---------- lower lash line (his left) ----------
    # A: the lash line under the iris/sclera (T5's ridge, y~350-351), drawn broken, darker toward the outer third,
    #    ending thin 1-2 px short of the closing stroke's foot.  B: T5's own lower-rim tail (x 1027-1037.5, curving down
    #    to ~357), kept and gone over with a thin, slightly darker broken stroke.
    if eid=='L':
        def lfn(n,amp,seed):
            g=np.random.default_rng(seed).normal(0,1,n); g=ndi.gaussian_filter1d(g,50); return amp*g/max(np.abs(g).max(),1e-6)
        def ridge(xa,xb,wfun):
            lx=np.arange(xa,xb+1); ry=[]
            for x in lx:
                win=wfun(x); vals=L5[win,x]; j=int(np.argmin(vals))
                if 0<j<len(win)-1:
                    a_,b_,c_=vals[j-1],vals[j],vals[j+1]; den=a_-2*b_+c_; off=0.5*(a_-c_)/den if den!=0 else 0
                else: off=0
                ry.append(win[j]+np.clip(off,-0.5,0.5))
            return lx,ndi.gaussian_filter1d(np.array(ry,float),1.2,mode='nearest')
        lxA,ryA=ridge(975,1025,lambda x: np.arange(int(np.floor(ip(bot,min(x,1017))+0.4)),int(np.floor(ip(bot,min(x,1017))+0.4))+3))
        xA=np.arange(975.0,1024.7,0.05); yA=np.interp(xA,lxA,ryA)+lfn(len(xA),0.15,7)
        tA=(xA-975)/(1024.7-975)
        lr=np.random.default_rng(41); sx=xA-xA[0]; brk=np.full(len(xA),0.30); pos=lr.uniform(0.5,2.0)
        while pos<sx[-1]:
            sl=lr.uniform(4.0,10.5); lv=lr.uniform(0.80,1.0); t0=lr.uniform(0.8,1.6); t1=lr.uniform(0.8,1.8)
            tp=ss(pos,pos+t0,sx)*(1-ss(pos+sl-t1,pos+sl,sx))
            brk=np.maximum(brk,tp*lv); pos+=sl+lr.uniform(0.9,1.6)
        brk=np.maximum(brk,ss(0.80,0.86,tA)*0.92)        # the outer end stays a solid (thin) stroke
        wA=(0.95+0.6*ss(0.45,0.75,tA))*(1+lfn(len(xA),0.22,9))
        wA*=(ss(0.0,0.14,tA)*0.7+0.3)*(1-0.62*ss(0.90,1.0,tA))
        aA=brk*(0.60+0.40*ss(0.35,0.72,tA))*ss(0.0,0.10,tA)
        aL=stroke_alpha(np.stack([xA,yA],1),wA,aA,xx,yy,soft=0.9)
        colL=lerp(hexc('5A3634'),hexc('241010'),ss(0.35,0.72,np.clip((xx-975)/(1024.7-975),0,1))[...,None])
        # the gap: open T5's dark join between the line end and the stroke foot to skin
        skin=np.median(T5[353:356,1027:1031].reshape(-1,3),axis=0)
        gz=np.exp(-(((xx-1025.9)/0.9)**4+((yy-351.0)/1.15)**4))
        img=mix(img,skin*0.93,gz*0.85*~prot)
        img=mix(img,colL,gb(aL,0.9)*~prot)
        # tail (B)
        pB=np.array([(1026.6,352.0),(1028.0,352.35),(1030.0,353.05),(1032.0,354.0),(1034.0,355.05),(1036.0,356.4),(1037.6,357.25)])
        xB=np.arange(1026.6,1037.6,0.05); yB=np.interp(xB,pB[:,0],pB[:,1])+lfn(len(xB),0.08,13); tB=(xB-xB[0])/(xB[-1]-xB[0])
        bB=1-0.62*np.exp(-((xB-1031.4)/0.55)**4)          # one small break
        wB=(0.85+0.2*np.sin(tB*5.0))*(1-0.75*ss(0.80,1.0,tB))*(0.5+0.5*ss(0.0,0.15,tB))
        aB=bB*0.85*ss(0.0,0.12,tB)
        img=mix(img,hexc('2C1414'),gb(stroke_alpha(np.stack([xB,yB],1),wB,aB,xx,yy,soft=0.85),0.8)*~prot)
        ylq=np.where(xx<1025.5,np.interp(xx,xA,yA),np.interp(xx,xB,yB))
    # ---------- upper lashes: a few irregular clumps on the outer third ----------
    def topat(x):
        j=int(np.argmin(np.abs(cx_-x))); return cols[cx_[j]]['T']+(cols[cx_[j]]['d'] if E2 else 0)
    ext=1.4 if E2 else 0.0
    if eid=='L':
        # (base x, [(length, dir-x, curl)...], base width, alpha): wedge-based flicks, the longest at the outer end
        clumps=[(1030.2,[(3.6,0.38,0.2)],1.5,0.82),(1034.0,[(6.2,0.55,0.35),(4.2,1.05,0.25)],2.4,0.95),
                (1043.6,[(6.8,0.80,0.5),(4.6,0.55,0.2)],2.4,0.97),(1048.9,[(8.4,1.30,0.6)],2.6,0.98)]
    else:
        clumps=[(888.6,[(5.0,-0.85,0.45)],2.4,0.92)]
    lsh=np.zeros((h,w),np.float32)
    for bx,hairs,bw,aa in clumps:
        ty=topat(bx)
        for n_,(ln,dx,curl) in enumerate(hairs):
            ln=ln+ext*(0.6 if ln<3.5 else 1.0)
            dv=np.array([dx,-1.0]); dv/=np.linalg.norm(dv); b0=np.array([bx+0.5*n_*np.sign(dx),ty+1.0])
            tip=b0+dv*ln+np.array([np.sign(dx)*curl,curl*0.3])
            p=bez(b0,b0+dv*ln*0.5,tip,140)
            wv=bw*(1-np.linspace(0,1,len(p)))**0.85+0.1
            lsh=np.maximum(lsh,stroke_alpha(p,wv,np.linspace(aa,aa*0.8,len(p)),xx,yy,soft=0.8))
    lsh=gb(lsh,0.7); lsh[prot]=0
    img=mix(img,hexc('170909'),lsh)
    # ---------- E2 only: wing and rose-mauve lid wash, both feathered ----------
    if E2:
        if eid=='L':
            # needle extension of T5's own tip, kept inside the sideburn gap
            tipT=np.array([[1044.0,326.6],[1050.0,329.0],[1055.0,330.8],[1058.3,331.0]]);
            tipB=np.array([[1044.0,334.4],[1050.0,333.4],[1055.0,332.4],[1058.3,331.2]])
            yt_=np.interp(xx,tipT[:,0],tipT[:,1])+np.interp(xx,cx_,dcol); yb_=np.interp(xx,tipB[:,0],tipB[:,1])+np.interp(xx,cx_,dcol)
            wa=ss(yt_-0.45,yt_+0.45,yy)*(1-ss(yb_-0.45,yb_+0.45,yy))*ss(1045,1049,xx)*(1-ss(1057.6,1058.5,xx))
            img=mix(img,hexc('140707'),gb(wa,0.8)*0.95*~prot)
            cr=densify(E['crease'],0.05); ycr=np.interp(xx,cr[:,0],cr[:,1])
            Tl=np.interp(xx,cx_,Tcol)+np.interp(xx,cx_,dcol)
            span=np.clip((yy-ycr)/np.maximum(Tl-ycr,4.0),-1,1.5)
            hf=ss(992,1018,xx)*(1-ss(1044,1054,xx))
            wash=ss(0.05,0.7,span)*(1-ss(Tl-1.2,Tl+0.2,yy))*hf*0.36
        else:
            Tl=np.interp(xx,cx_,Tcol)+np.interp(xx,cx_,dcol)
            span=np.clip((yy-329.5)/np.maximum(Tl-329.5,3.0),-1,1.5)
            hf=ss(lockx(yy)+1.5,lockx(yy)+5,xx)*(1-ss(896,906,xx))
            wash=ss(0.0,0.7,span)*(1-ss(Tl-1.0,Tl+0.2,yy))*hf*0.28
        wash=gb(wash,5.0)
        nonline=ss(95,140,LUM(img)*255)
        img=mix(img,hexc('B77E8C'),wash*nonline*~prot)
        # 15% under the outer third of the lower line (his left only)
        if eid=='L':
            ub=(yy>ylq+0.8)*(1-ss(ylq+1.0,ylq+3.5,yy))*ss(1012,1026,xx)*(1-ss(1034,1040,xx))
            img=mix(img,hexc('B77E8C'),gb(ub*0.15,3.0)*~prot)
    img[prot]=base[prot]
    small=cv2.resize(img,(W,H),interpolation=cv2.INTER_AREA)
    # where nothing was painted, give back the exact (warped) source
    chg=cv2.resize((np.abs(img-base).max(-1)>0.5/255).astype(np.float32),(W,H),interpolation=cv2.INTER_AREA)>0
    res=np.where(chg[...,None],small,subw)
    return res,dict(delta={int(x):round(cols[x]['d'],2) for x in cols} if E2 else {})

def build(variant):
    out=T5.copy(); info={}
    for eid in ('L','R'):
        x0,x1,y0,y1=EYES[eid]['box']
        res,inf=render_eye(eid,variant); out[y0:y1+1,x0:x1+1]=res; info[eid]=inf
    u8=(np.clip(out,0,1)*255+0.5).astype(np.uint8)
    # anything that rounds back to T5 is T5
    Image.fromarray(u8).save(f'{OUT}/eyes_{variant}.png',optimize=True)
    ch=(u8!=T5u8).any(-1); ys,xs=np.nonzero(ch)
    print(variant,'changed px',int(ch.sum()),'bbox x',xs.min(),xs.max(),'y',ys.min(),ys.max())
    json.dump(info,open(f'{OUT}/work/info_{variant}.json','w'))
if __name__=='__main__':
    for v in [a for a in sys.argv[1:] if not a.startswith('--')]: build(v)
