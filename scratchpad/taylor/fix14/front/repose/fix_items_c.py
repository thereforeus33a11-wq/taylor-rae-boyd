import numpy as np, sys, cv2
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/tools')
from lib import nc_fill, stroke_cov, INK, BG
def gus(x):  # gusset bottom line (y) between the thighs
    return np.interp(x,[779,790,797,804,813],[1197,1200,1200.8,1199.8,1195.5])
def crotch(C):
    H,W=C.shape[:2]
    out=C.copy()
    Y,X=np.mgrid[0:H,0:W]
    box=(Y>1140)&(Y<1230)&(X>760)&(X<840)
    r,g,b=C[...,0],C[...,1],C[...,2]
    denim=box&(b>r+15)&(C.max(-1)>70)&(C.max(-1)<160)
    F=(X>=782)&(X<=812)&(Y>=1173)&(Y<=gus(X)+1.5)
    out=nc_fill(out,F,valid=denim&~F,scales=(1.5,3,5,8,12,18,26))
    # taper the crease tips that used to run into the old notch
    tip=np.array([800.,1172.])
    dd=np.hypot(X-tip[0],Y-tip[1])
    inkm=(out.max(-1)<110)&(dd<14)
    fillc=nc_fill(out,inkm&(dd<14),valid=denim&~inkm&~F,scales=(1.5,3,5,8))
    wt=np.clip((14-dd)/10,0,1)*inkm
    out=out*(1-wt[...,None])+fillc*wt[...,None]
    G2=(X>=782)&(X<=811)&(Y>gus(X)+1.5)&(Y<=1212)
    out[G2]=np.array(BG,np.float32)
    # inner rim band of the thighs stays; strokes
    ink=np.array(INK,np.float32)
    for pts,w in [([(774,1192.5),(779.5,1197.5),(786,1200),(797,1201.3),(805,1200),(810,1197.5),(812,1193)],4.6),
                  ([(780,1196),(780.2,1204),(780.4,1214),(780.4,1222)],4.4),
                  ([(811.5,1192),(812,1200),(812.6,1210),(812.8,1222)],4.4)]:
        cov=stroke_cov((H,W),pts,lambda t,w=w: np.full_like(t,w))
        out=out*(1-cov[...,None])+ink*cov[...,None]
    return out
if __name__=='__main__':
    from PIL import Image
    C=np.array(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32)
    C=crotch(C)
    Image.fromarray(np.clip(C+0.5,0,255).astype(np.uint8)).save(sys.argv[2])

from lib import reline, curve_field
def corner_R(C):
    H,W=C.shape[:2]
    out,_,_,_=reline(C,1117,1172,1030,1060,'last',[(1117,1040.2),(1125,1041.4),(1140,1044.3),(1155,1047.0),(1172,1049.3)],-1,width=5.0,falloff=8,ramp=6)
    # lining right/bottom edge as one clean thin line
    pts=[(1023.3,1106.0),(1021.3,1116.0),(1019.0,1126.0),(1016.3,1133.5),(1012.0,1138.3),(1004.0,1140.2),(995.0,1141.9),(986.0,1144.0),(978.0,1146.6),(970.0,1149.3)]
    box=(960,1095,1040,1160)
    sd,tp,Lt=curve_field(pts,box,ss=1)
    x0,y0,x1,y1=box
    SD=np.full((H,W),-999.,np.float32); SD[y0:y1,x0:x1]=sd
    TP=np.full((H,W),-1.,np.float32); TP[y0:y1,x0:x1]=tp
    seg=(TP>0.0)&(TP<1.0)
    # which side is the lining? sample a lining pixel (1005,1125)
    s_lin=np.sign(SD[1125,1005])
    lin=seg&(SD*s_lin>4)&(SD*s_lin<12)&(out.max(-1)>150)
    skn=seg&(SD*-s_lin>4)&(SD*-s_lin<12)&(out[...,0]>out[...,2]+30)
    zone=seg&(np.abs(SD)<=4.5)
    f1=nc_fill(out,zone,valid=lin,scales=(1.5,3,5,8))
    f2=nc_fill(out,zone,valid=skn,scales=(1.5,3,5,8))
    side=(SD*s_lin>0)
    o2=out.copy()
    o2[zone&side]=f1[zone&side]; o2[zone&~side]=f2[zone&~side]
    cov=stroke_cov((H,W),pts,lambda t: np.interp(t,[0,0.15,0.85,1],[2.6,3.0,3.2,3.6]))
    o2=o2*(1-cov[...,None])+np.array(INK,np.float32)*cov[...,None]
    # only replace inside the hem (below y 1108) and right of the skin edge
    wt=np.zeros((H,W),np.float32); wt[1108:1160,960:1040]=1
    wt=cv2.GaussianBlur(wt,(0,0),1.0); wt[:1106]=0
    return out*(1-wt[...,None])+o2*wt[...,None]

def band_rebuild(C, pts, inside_pt, box, lw, bw, col, soft=1.6, ramp=8, ink_w=None):
    """rebuild the rim band inside an outline: one band of width bw (px, from the inner ink edge) in colour col,
    soft inner edge, interior beyond re-filled smoothly from the region just further in. Optionally re-ink the outline."""
    H,W=C.shape[:2]; x0,y0,x1,y1=box
    sd,tp,Lt=curve_field(pts,box,ss=1)
    SD=np.full((H,W),-999.,np.float32); SD[y0:y1,x0:x1]=sd
    TP=np.full((H,W),-1.,np.float32); TP[y0:y1,x0:x1]=tp
    sg=np.sign(SD[inside_pt[1],inside_pt[0]]); SD=SD*sg
    e=lw/2.0
    zone=(TP>=0)&(TP<=1)&(SD>e-0.8)&(SD<e+bw+4)
    ring=(TP>=0)&(TP<=1)&(SD>=e+bw+4)&(SD<e+bw+10)
    inner=nc_fill(C,zone,valid=ring,scales=(1.5,3,5,8,12))
    a=np.clip((e+bw-SD)/soft+0.5,0,1)          # 1 inside band, 0 beyond
    new=inner*(1-a[...,None])+np.array(col,np.float32)*a[...,None]
    out=C.copy(); out[zone]=new[zone]
    if ink_w is not None:
        cov=stroke_cov((H,W),pts,lambda t: np.full_like(t,ink_w))
        out=out*(1-cov[...,None])+np.array(INK,np.float32)*cov[...,None]
    Lr=ramp/max(Lt,1)
    wgt=np.clip(np.minimum(TP,1-TP)/Lr,0,1)*((SD>-6)&(SD<e+bw+11))
    return C*(1-wgt[...,None])+out*wgt[...,None]

PTS_SL=[(590.6,1026),(588.7,1032),(586.7,1038),(584.8,1044),(582.9,1050),(581.0,1056),(579.1,1062),(577.2,1068),(575.9,1073),(574.1,1079),(572.3,1085),(570.9,1091),(569.2,1097),(568.0,1103),(566.9,1109)]
def shorts_left(C):
    pts=[(x+0.5,y+0.5) for x,y in PTS_SL]
    return band_rebuild(C,pts,(605,1060),(555,1015,630,1120),3.8,6.5,(160,171,189),ink_w=3.9)

def armpit_R(C):
    H,W=C.shape[:2]
    g=C.mean(-1)
    zone=np.zeros((H,W),bool); skin=np.zeros((H,W),bool)
    for y in range(646,690):
        i=np.nonzero(g[y,940:1000]<60)[0]
        if not len(i): continue
        xl=940+i[0]
        zone[y,xl-6:xl]=True
        skin[y,xl-16:xl-6]=True
    r,gg,b=C[...,0],C[...,1],C[...,2]
    bad=zone&((r-b)<75)&(C.max(-1)>90)
    skin&=((r-b)>75)
    f=nc_fill(C,bad,valid=skin,scales=(1.5,3,5,8))
    out=C.copy(); out[bad]=f[bad]
    return out

from lib import reedge
def strip_R(C):
    pts=[(926,625.5),(935,629.5),(944,634.5),(952,640),(960,646.3),(967,651.8),(973,656.5),(979,661)]
    pts=[(x+0.5,y+0.5) for x,y in pts]
    ink=C.max(-1)<95
    prot=cv2.dilate(ink.astype(np.uint8),np.ones((3,3),np.uint8))>0
    r,g,b=C[...,0],C[...,1],C[...,2]
    cream=(r-b<80)&(r>185); skin=(r-b>=80)
    out,SD=reedge(C,pts,(915,610,990,675),r=3.6,soft=0.6,src_w=6,protect=None,validA=~prot,validB=~prot,ramp_t=0.08)
    # keep the outline/trim ink with its anti-aliasing: re-composite ink over the result
    a=np.clip((130-C.max(-1))/110.0,0,1)
    # ink colour estimate where partially covered
    out=out*(1-a[...,None])+np.array(INK,np.float32)*a[...,None]
    near=(np.abs(SD)<4.5)
    out=np.where(near[...,None],out,C)
    # the strip's end: cream reaches the outline (no skin notch before it)
    cx=np.array([p[0] for p in pts]); cy=np.array([p[1] for p in pts])
    H,W=C.shape[:2]
    Y,X=np.mgrid[640:664,966:984]
    yc=np.interp(X+0.5,cx,cy)
    cov=np.clip((yc-(Y+0.5))/1.0+0.5,0,1)        # 1 above the boundary
    trim_below=Y>=644
    a=np.clip((130-C[640:664,966:984].max(-1))/110.0,0,1)
    seg=out[640:664,966:984]
    skinc=seg.copy()
    cream=np.array([214,172,140],np.float32)
    base=np.where((a<0.98)[...,None]&trim_below[...,None]&(cov>0)[...,None], cream*cov[...,None]+seg*(1-cov[...,None]), seg)
    # undo ink mixing: base already contains ink at AA pixels; recompute from un-inked estimate
    seg2=cream*cov[...,None]+np.array([191,125,100],np.float32)*(1-cov[...,None])
    m=trim_below&(X>=971)
    base=np.where(m[...,None], seg2*(1-a[...,None])+np.array(INK,np.float32)*a[...,None], seg)
    out[640:664,966:984]=base
    return out

KNEE_PTS=[(858,1612),(859.3,1619),(860.4,1626),(861.3,1633),(862.4,1640),(864,1648),(865.6,1656),(867.2,1664),(868.8,1672),
          (870.4,1680),(872.6,1688),(874.8,1696),(877,1703),(879.4,1709),(881.6,1715),(884.2,1721),(886.6,1727),(889.2,1733),
          (891.4,1739),(893.4,1745),(895,1750)]
def knee_L(C):
    """left-knee crease (image-right leg): clear the ragged pale/dark specks around it and redraw it as one clean
    tapered line.  The band-aid and the leg's rim band are protected."""
    H,W=C.shape[:2]
    Y,X=np.mgrid[0:H,0:W].astype(np.float32)
    r,g,b=C[...,0],C[...,1],C[...,2]
    box=(Y>=1600)&(Y<=1760)&(X>=835)&(X<=915)
    # band-aid: cream fill, then grown over its outline
    cream=box&(r>185)&(g>150)&(r-b<60)&(g-b>8)
    nb,lab,st,_=cv2.connectedComponentsWithStats(cream.astype(np.uint8),8)
    keep=np.zeros_like(cream)
    for i in range(1,nb):
        if st[i,4]>300: keep|=lab==i
    band=cv2.dilate(keep.astype(np.uint8),np.ones((5,5),np.uint8))>0
    # crease centreline x(y)
    py=np.array([p[1] for p in KNEE_PTS]); px=np.array([p[0] for p in KNEE_PTS])
    cx=np.interp(Y,py,px)
    dx=X-cx
    # rim band (bluish incl. its light inner edge) and leg outline to the left
    bluish=box&(b>=r-12)
    left=np.zeros((H,W),bool)
    for y in range(1600,1761):
        idx=np.nonzero(bluish[y,835:int(np.interp(y,py,px))])[0]
        if len(idx): left[y,:835+idx.max()+1]=True
    left&=box
    inY=(Y>=1606)&(Y<=1752)
    # zone to rebuild: right of the rim, up to +6 px past the crease (+15 where the dotted streak is)
    reach=np.where((Y>=1686)&(Y<=1720),15.0,7.0)
    Z=box&inY&~left&~band&(dx<=reach)
    # valid skin for the estimate: not ink-dark, not a pale speck, not the crease itself
    lum=C.mean(-1)
    med=cv2.medianBlur(np.clip(lum,0,255).astype(np.uint8),7).astype(np.float32)
    speck=Z&(dx>3.2)&(np.abs(lum-med)>3.5)
    skin=box&~left&~band&(C.max(-1)>150)&(r<205)&(np.abs(dx)>2.6)&~speck
    est=nc_fill(C,~skin,valid=skin,scales=(2,3.5,5,8,12))
    out=C.copy()
    dev=np.abs(lum-est.mean(-1))
    near=np.abs(dx)<=3.2           # crease footprint: always rebuilt
    repl=Z&(near|speck|(dev>7)|(C.max(-1)<150)|(r>=205))
    out[repl]=est[repl]
    # soften the replace edge by a 1-px blend with the estimate on remaining zone pixels
    rest=Z&~repl
    out[rest]=0.5*out[rest]+0.5*est[rest]
    # redraw the crease
    ys=np.array([p[1] for p in KNEE_PTS])
    def wf(t):
        yy=ys[0]+t*(ys[-1]-ys[0])
        return np.interp(yy,[1612,1626,1646,1700,1726,1740,1750],[0.8,1.8,2.4,2.7,2.4,1.5,0.5])
    cov=stroke_cov((H,W),KNEE_PTS,wf)
    cov*=~band
    ink=np.array(INK,np.float32)
    out=out*(1-cov[...,None])+ink*cov[...,None]
    return out

WAIST_R=[(884,955.94),(892,960.02),(900,963.99),(908,967.85),(916,971.6),(924,975.22),(932,978.73),(940,982.1),
         (948,985.36),(956,988.48),(964,991.46),(972,994.31),(980,997.01),(988,999.57),(996,1001.99),(1000,1003.1)]
def waist_R(C):
    """her left waist outline (image-right, y 884-999, exposed by the re-pose): re-ink it as one smooth 4.6 px line
    and re-render the rim band at an even width (was 10 px with a step down to 4 px and ragged edges)."""
    from lib import reline
    ys=np.arange(884,999)
    rw=np.interp(ys,[884,930,972,998],[11.0,10.6,10.4,8.0])
    cols=((208,232,242),(183,198,211),(207,231,240))
    from lib import rim_render
    out,cur,tgt,wdt=reline(C,884,999,940,1012,'last',WAIST_R,-1,width=4.6,falloff=6,ramp=5)
    out=rim_render(out,884,999,940,1012,'last',-1,rw,cols=cols,wclear=None,ramp=5,sm=2.0)
    return out

ELB_R_CO=None
def elbow_R(C):
    """her left upper arm, inner outline against the hair lock (x~1027, y 806-860): clear the dark notch and the
    ragged left edge, refill with the lock's colour and re-ink the outline as one even 3.9 px line."""
    H,W=C.shape[:2]
    yk=np.array([796,802,808,814,820,826,832,838,844,850,856,862,868,874,880],np.float32)
    xk=np.array([1026.75,1026.63,1026.64,1026.78,1027.05,1027.45,1027.98,1028.64,1029.44,1030.36,1031.42,1032.6,1033.92,1035.37,1036.95])
    Y,X=np.mgrid[0:H,0:W].astype(np.float32)
    cx=np.interp(Y,yk,xk); rel=X-cx
    r,g,b=C[...,0],C[...,1],C[...,2]
    rows=(Y>=806)&(Y<=858)
    hair=(r>165)&(r<205)&(g>135)&(g<170)&(b>100)&(b<140)&(r-b>45)
    zone=rows&(rel>=-5.5)&(rel<=-1.2)&~hair
    zone|=(Y>=834)&(Y<=854)&(rel>=-9)&(rel<=-1.2)&(C.max(-1)<160)
    src=(Y>=800)&(Y<=864)&(rel>=-12)&(rel<=-3)&hair
    f=nc_fill(C,zone,valid=src,scales=(1.5,3,5,8))
    out=C.copy(); out[zone]=f[zone]
    pts=[(float(np.interp(y,yk,xk))+0.5,y+0.5) for y in range(804,862,4)]
    cov=stroke_cov((H,W),pts,lambda t: np.full_like(t,3.9))
    out=out*(1-cov[...,None])+np.array(INK,np.float32)*cov[...,None]
    w=np.clip(np.minimum(Y-802,862-Y)/3.0,0,1)*((X>1010)&(X<1045))
    return C*(1-w[...,None])+out*w[...,None]

def speck_shirt(C):
    """single pink pixel on the white shirt at (983,569) (clothed only)."""
    out=C.copy()
    y,x=569,983
    nb=np.concatenate([C[y-1,x-1:x+2],C[y+1,x-1:x+2],C[y,x-1:x],C[y,x+1:x+2]])
    out[y,x]=np.median(nb,0)
    return out

def glove_specks(C):
    """clothed only: magenta-tinted AA pixels outside her right glove's outer outline (481-484, 1069-1080) become
    neutral ink/bg mixes; the 2x3 light island inside the ink V between thumb and index of her left glove
    (1111-1117, 1196-1198) is filled with ink."""
    out=C.copy()
    ink=np.array(INK,np.float32); bg=np.array(BG,np.float32)
    seg=out[1068:1082,478:486]
    lum=seg.mean(-1)
    a=np.clip((lum-ink.mean())/(bg.mean()-ink.mean()),0,1)
    tint=(seg[...,0]-seg[...,1])>5
    neu=ink+a[...,None]*(bg-ink)
    seg[tint]=neu[tint]
    out[1068:1082,478:486]=seg
    isl=out[1196:1199,1111:1118]
    m=isl.max(-1)>60
    isl[m]=ink
    out[1196:1199,1111:1118]=isl
    return out

def ankle_rimstep_L(C):
    """her left leg, inner edge above the ankle (x~917, y 2100-2180): the outline thinned from 3.7 to 2.3 px at
    y~2118 with a visible step; re-ink at an even width along the smooth centre and re-render the 3 px rim."""
    from lib import reline, rim_render
    ys=np.arange(2096,2184)
    yk=[2090,2100,2110,2120,2130,2140,2150,2160,2170,2180,2190]
    xk=[916.3,916.68,917.05,917.25,917.3,917.25,917.12,916.95,916.68,915.85,914.6]
    ctrl=list(zip(yk,xk))
    wdt=np.interp(ys,[2096,2120,2160,2183],[3.65,3.6,3.3,3.3])
    out,_,_,_=reline(C,2096,2184,895,940,'first',ctrl,+1,width=wdt,falloff=4,ramp=8)
    out=rim_render(out,2096,2184,895,940,'first',+1,np.full(len(ys),3.2),wclear=5.5,ramp=8,sm=2.0)
    return out

def _fit_ctrl(C,y0,y1,xa,xb,pick,deg=3,step=6):
    from lib import measure_line
    m=measure_line(C,y0,y1,xa,xb,pick)
    ys=np.array(sorted(m),float); xs=np.array([m[int(y)][0] for y in ys])
    co=np.polyfit(ys,xs,deg)
    yk=list(range(y0,y1,step))+[y1]
    return [(y,float(np.polyval(co,y))) for y in yk]
def ankles_outer(C):
    """outer ankle outlines: her right (x~607, y 2244-2310) thinned to 2.6 px; her left (x~1001, y 2240-2300) has a
    0.6 px jog where the bare feet re-ink starts. Re-ink both as even lines along a smooth fit of their own centre."""
    from lib import reline
    out=C
    ctrl=_fit_ctrl(out,2236,2312,560,640,'first')
    out,_,_,_=reline(out,2240,2310,560,640,'first',ctrl,+1,width=np.interp(np.arange(2240,2310),[2240,2265,2309],[4.2,4.1,4.0]),falloff=5,ramp=8)
    ctrl=_fit_ctrl(out,2232,2302,985,1025,'last')
    out,_,_,_=reline(out,2236,2300,985,1025,'last',ctrl,-1,width=np.interp(np.arange(2236,2300),[2236,2265,2299],[4.2,3.9,4.4]),falloff=5,ramp=8)
    return out
def skin_despeck(C,box,thr=3.0,k=7):
    """remove faint ghost strokes/specks on skin in box: pixels deviating from the local median by > thr are
    refilled from the rest (ink, rim and background excluded on both sides)."""
    x0,y0,x1,y1=box
    H,W=C.shape[:2]
    pad=10
    X0,Y0,X1,Y1=max(x0-pad,0),max(y0-pad,0),min(x1+pad,W),min(y1+pad,H)
    sub=C[Y0:Y1,X0:X1]
    r,g,b=sub[...,0],sub[...,1],sub[...,2]
    skin=(r-b>35)&(sub.max(-1)>120)
    med=np.stack([cv2.medianBlur(np.clip(sub[...,c],0,255).astype(np.uint8),k) for c in range(3)],-1).astype(np.float32)
    dev=np.abs(sub-med).max(-1)
    inb=np.zeros(skin.shape,bool); inb[y0-Y0:y1-Y0,x0-X0:x1-X0]=True
    bad=inb&skin&(dev>thr)
    bad=cv2.dilate(bad.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)&skin&inb
    f=nc_fill(sub,bad,valid=skin&~bad,scales=(1.5,3,5,8))
    out=C.copy(); o=out[Y0:Y1,X0:X1]; o[bad]=f[bad]; out[Y0:Y1,X0:X1]=o
    return out
def ankle_ghosts(C):
    C=skin_despeck(C,(624,2234,648,2278),thr=2.5)
    C=skin_despeck(C,(976,2260,996,2284),thr=2.5)
    return C

def hair_specks_R(C):
    """light specks inside the dark hair wedge beside her left upper arm (1090-1091, 651-654), both images."""
    out=C.copy()
    for (x,y) in [(1090,651),(1091,653),(1091,654)]:
        nb=out[y-1:y+2,x-1:x+2].reshape(-1,3)
        lum=nb.mean(-1)
        keep=lum<170
        out[y,x]=np.median(nb[keep],0) if keep.sum()>=3 else out[y,x]
    return out

def ankle_inner_L2(C):
    """her left inner ankle outline (x~905-915, y 2186-2246) came out ~0.4 px thinner than v13 after the ankle-bump
    redraw; re-ink it along its own smoothed centre at v13's weight, tapering into the existing taper at y~2250."""
    import sys
    from lib import measure_line, smooth1d, reline
    y0,y1=2186,2246
    m=measure_line(C,y0-6,y1+6,880,945,'first')
    ys=np.arange(y0-6,y1+6); ky=sorted(m)
    xs=smooth1d(np.interp(ys,ky,[m[k][0] for k in ky]),3.0)
    ctrl=[(int(y),float(x)) for y,x in zip(ys,xs) if (y-y0)%4==0 and y0<=y<=y1]
    w=np.interp(np.arange(y0,y1),[y0,2200,2232,y1-1],[4.0,4.2,4.2,3.2])
    out,_,_,_=reline(C,y0,y1,880,945,'first',ctrl,+1,width=w,falloff=4,ramp=6)
    return out
