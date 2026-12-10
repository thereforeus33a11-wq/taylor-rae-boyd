import numpy as np, sys, cv2
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/tools')
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/repose')
from lib import rim_render, nc_fill, INK
def forearm_rim_L(B):
    ys=np.arange(960,1200)
    rw=np.interp(ys,[960,1085,1200],[6.5,6.0,3.0])
    return rim_render(B,960,1200,455,560,'first',+1,rw,ramp=10)

def feet_lines(B, box=(560,2260,1050,2425), width=4.4, ss=4, y_ramp=(2290,2315)):
    """thin the heavy, soft outer outline of both bare feet to the leg line weight (crisp AA edge, ink band ~4.4 px)."""
    x0,y0,x1,y1=box
    sub=B[y0:y1,x0:x1].copy()
    bgc=np.array([202,202,202.],np.float32)
    nb=(np.abs(sub-bgc).max(-1)>14).astype(np.uint8)
    nb=cv2.morphologyEx(nb,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
    h,w=nb.shape; ff=nb.copy(); mk=np.zeros((h+2,w+2),np.uint8); cv2.floodFill(ff,mk,(0,h-1),2); sil=(ff!=2).astype(np.float32)
    mb=cv2.resize(sil,None,fx=ss,fy=ss,interpolation=cv2.INTER_LINEAR); mb=cv2.GaussianBlur(mb,(0,0),0.9*ss)
    hard=(mb>0.5).astype(np.uint8)
    din=cv2.distanceTransform(hard,cv2.DIST_L2,5)/ss
    down=lambda v: cv2.resize(v,(w,h),interpolation=cv2.INTER_AREA)
    cov=down(hard.astype(np.float32)); inkc=down(((din>0)&(din<width)).astype(np.float32)); dpx=down(din)
    ink=np.clip((110-sub.max(-1))/70.0,0,1)
    # inward direction
    gy,gx=np.gradient(cv2.GaussianBlur(dpx,(0,0),1.5)); gn=np.hypot(gx,gy)+1e-6; gx/=gn; gy/=gn
    Y,X=np.mgrid[0:h,0:w].astype(np.float32)
    step=np.maximum(10.5-dpx,0)
    deeper=cv2.remap(ink.astype(np.float32),X+gx*step,Y+gy*step,cv2.INTER_LINEAR)
    cand=(dpx>=width-0.6)&(dpx<8.5)&(ink>0.03)&(deeper<0.25)
    valid=(dpx>=width)&(ink<0.03)&(cov>0.99)
    fill=nc_fill(sub,~valid,valid=valid,scales=(1.5,3,5,8))
    out=sub.copy()
    a=np.clip(ink,0,1)[...,None]
    out[cand]=fill[cand]
    # crisp outer band + bg outside
    out=out*cov[...,None]+bgc*(1-cov[...,None])
    out=out*(1-inkc[...,None])+np.array(INK,np.float32)*inkc[...,None]
    wy=np.clip((Y+y0-y_ramp[0])/(y_ramp[1]-y_ramp[0]),0,1)[...,None]
    res=B.copy(); res[y0:y1,x0:x1]=sub*(1-wy)+out*wy
    return res

from lib import reedge
def underbust_R(B):
    pts=[(688,636.5),(696,633.2),(704,630.3),(712,627.8),(720,625.8),(730,623.9),(745,622.7),(760,622.4),(780,622.9),(798,623.8)]
    ink=B.max(-1)<120
    prot=cv2.dilate(ink.astype(np.uint8),np.ones((5,5),np.uint8))>0
    r,g,b=B[...,0],B[...,1],B[...,2]
    rim=(b>r-20)   # blue-grey rim pixels near the outline
    prot|=cv2.dilate(rim.astype(np.uint8),np.ones((3,3),np.uint8))>0
    out,SD=reedge(B,pts,(680,600,805,650),r=3.0,soft=0.6,src_w=5,protect=prot,ramp_t=0.06)
    return out

def mauve_R(B, box=(955,636,995,680)):
    x0,y0,x1,y1=box
    H,W=B.shape[:2]
    m=np.zeros((H,W),bool); v=np.zeros((H,W),bool)
    sub=B[y0:y1,x0:x1]; r,g,b=sub[...,0],sub[...,1],sub[...,2]
    mv=((b-g)>-12)&(r<205)&(sub.max(-1)>110)
    ok=~mv&(sub.max(-1)>120)
    m[y0:y1,x0:x1]=mv; v[y0:y1,x0:x1]=ok
    f=nc_fill(B,m,valid=v,scales=(1.5,3,5))
    out=B.copy(); out[m]=f[m]
    return out

def forearm_outer_bare(B):
    """bare: the outer outlines of both forearms where the arm layer meets the generated bare hand
    (her right y 1045-1185, her left y 1045-1212) had a jog, aliased edges and a broken doubled rim
    ("#sbsbbb"). Re-ink along a smoothed copy of the measured centre and re-render one even rim band."""
    import sys
    sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/tools')
    from lib import measure_line, smooth1d, reline, rim_render
    out=B
    for (y0,y1,xa,xb,pick,side,rwk) in [(1045,1186,440,520,'first',+1,([1045,1095,1185],[6.0,4.6,3.6])),
                                          (1045,1213,1130,1200,'last',-1,([1045,1130,1212],[3.6,3.4,3.0]))]:
        m=measure_line(out,y0-10,y1+10,xa,xb,pick)
        ys=np.arange(y0-10,y1+10); ky=sorted(m)
        xs=np.interp(ys,ky,[m[k][0] for k in ky])
        xs=smooth1d(xs,6.0)
        ctrl=[(int(y),float(x)) for y,x in zip(ys,xs) if (y-y0)%5==0 and y0<=y<=y1]
        out,_,_,_=reline(out,y0,y1,xa,xb,pick,ctrl,side,width=4.2,falloff=5,ramp=6)
        rr=np.arange(y0,y1)
        out=rim_render(out,y0,y1,xa,xb,pick,side,np.interp(rr,*rwk),ramp=6,sm=2.0)
    return out

def forearm_inner_bare(B):
    """bare: the inner (body-side) wrist outlines of both forearms had a ragged background-side fringe from the
    hand re-ink. Re-ink them at their own width (4.8 px) along a lightly smoothed centre (wrist shape kept)."""
    import sys
    sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/tools')
    from lib import measure_line, smooth1d, reline
    out=B
    for (y0,y1,xa,xb,pick,side) in [(1052,1180,525,560,'first',-1),(1026,1206,1060,1125,'first',+1)]:
        m=measure_line(out,y0-6,y1+6,xa,xb,pick)
        ys=np.arange(y0-6,y1+6); ky=sorted(m)
        xs=smooth1d(np.interp(ys,ky,[m[k][0] for k in ky]),2.5)
        ctrl=[(int(y),float(x)) for y,x in zip(ys,xs) if (y-y0)%4==0 and y0<=y<=y1]
        out,_,_,_=reline(out,y0,y1,xa,xb,pick,ctrl,side,width=4.8,falloff=4,ramp=6)
    return out

def foot_edge_R(B):
    """bare: outer edge of her left foot (x~1001-1005, y 2286-2380) wobbled in and out after the feet re-ink;
    re-ink it along a smoothed copy of its centre (the widening toward the little toe is kept)."""
    import sys
    sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/tools')
    from lib import measure_line, smooth1d, reline
    y0,y1=2284,2382
    m=measure_line(B,y0-8,y1+4,975,1025,'last')
    ys=np.arange(y0-8,y1+4); ky=[k for k in sorted(m) if m[k][1]<8]
    xs=smooth1d(np.interp(ys,ky,[m[k][0] for k in ky]),7.0)
    ctrl=[(int(y),float(x)) for y,x in zip(ys,xs) if (y-y0)%6==0 and y0<=y<=y1]
    out,_,_,_=reline(B,y0,y1,975,1025,'last',ctrl,-1,width=4.4,falloff=5,ramp=8)
    return out
