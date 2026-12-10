import sys, json, numpy as np, cv2
sys.path.insert(0,sys.argv[0].rsplit('/',1)[0] if '/' in sys.argv[0] else '.')
from fig import *
from align import ecc, warp
ORIG='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/user_front_clothed_51489.png'
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def feather(m,s):
    return cv2.GaussianBlur(m.astype(np.float32),(0,0),s)
def head_mask(o):
    fo=figure_mask(o)
    go=o.mean(2); so=o.max(2)-o.min(2)
    encl=((go<24)&(so<12))&(((xx>=690)&(xx<790))|((xx>=885)&(xx<980)))&(yy>=380)&(yy<470)
    encl=ndi.binary_opening(encl,iterations=1)
    fo=fo&~encl
    m=np.zeros((H,W),np.float32)
    m[(yy<462)&fo]=1
    # neck + choker column, full strength to 532, ramp to 0 by 546
    col=(xx>=781)&(xx<=896)&(yy>=440)
    ramp=np.clip((546-yy)/14,0,1)
    m=np.maximum(m,np.where(col,ramp,0))
    # left red hair strand that hangs beside the collar
    r,g,b=o[...,0],o[...,1],o[...,2]
    strand=(xx>=650)&(xx<760)&(yy>=460)&(yy<535)&(((r-b)>22)&(r<200))
    strand=ndi.binary_dilation(strand,iterations=1)
    m=np.maximum(m,strand.astype(np.float32))
    m=feather(m,1.5)
    m[(yy<458)&fo]=np.maximum(m[(yy<458)&fo],1.0)  # interior of head stays exact
    m[(col)&(yy<528)]=1.0
    return np.clip(m,0,1)
def tri(p0,p1,p2):
    def side(a,b): return (xx-a[0])*(b[1]-a[1])-(yy-a[1])*(b[0]-a[0])
    s1,s2,s3=side(p0,p1),side(p1,p2),side(p2,p0)
    return ((s1>=0)&(s2>=0)&(s3>=0))|((s1<=0)&(s2<=0)&(s3<=0))
def choker_spikes():
    m=tri((790,494),(790,520),(760,507))|tri((889,491),(889,519),(921,507))
    return ndi.binary_dilation(m,iterations=3)
SPIKES=[(318,1058),(408,1122),(1256,1118),(1348,1062),(772,507),(906,507)]
def protect_zone(r=30):
    m=np.zeros((H,W),bool)
    for x,y in SPIKES: m|=((xx-x)**2+(yy-y)**2)<r*r
    return m
def hand_mask():
    m=np.zeros((H,W),np.float32)
    # cut along the top edge of each original wrist cuff, so the seam hides under the cuff's own line
    for c,d,xlim in (((368,1067),(-0.57,0.82),lambda x:x<470),((1269,1071),(0.59,0.81),lambda x:x>1195)):
        s=(xx-c[0])*d[0]+(yy-c[1])*d[1]
        reg=np.clip((s+7)/4,0,1)*(xlim(xx)).astype(np.float32)*(yy<1320)
        m=np.maximum(m,reg)
    # soften the vertical/horizontal box borders (they fall in background)
    return np.clip(m,0,1)
BGTEX=None
def background_texture(c):
    """full-canvas background texture: mirror-tile the candidate's empty left margin (no seams)"""
    left=c[:, 8:150]; tiles=[left if i%2==0 else left[:, ::-1] for i in range(13)]
    return np.concatenate(tiles,axis=1)[:, :W]
def outline_style(o):
    a=o; g=a.mean(2); sat=a.max(2)-a.min(2); m=figure_mask(a); d=ndi.distance_transform_edt(m)
    sel=m&(d<=12)&(g>60)&(sat<16)&(np.arange(H)[:,None]>600)
    edge=m&(d<=1)&(np.arange(H)[:,None]>600)
    T=sel.sum()/max(edge.sum(),1)
    col=np.percentile(a[sel&(d>=2)&(d<=T)],60,axis=0)
    return float(T),col.astype(np.float32)
def blend(base,top,m):
    return base*(1-m[...,None])+top*m[...,None]
def redraw_outline(a,T=6,color=None,prot=None,ytop=0,force=None):
    g=a.mean(2); sat=a.max(2)-a.min(2)
    fig=figure_mask(a)
    if force is not None:
        base=fig|force; filled=ndi.binary_fill_holes(base); holes=filled&~base
        lab,n=ndi.label(holes)
        for i in range(1,n+1):
            h=lab==i
            if h.sum()>150 and g[h].mean()<30: filled[h]=False
        fig=filled
        lab,n=ndi.label(fig); sz=ndi.sum(fig,lab,range(1,n+1)); fig=lab==(1+np.argmax(sz))
    bgd=ndi.distance_transform_edt(fig)       # distance inside figure to background
    bright=(g>60)&(sat<16)
    if prot is not None: bright[prot]=((g>188)&(sat<25))[prot]
    near=fig&(bgd<=14)
    seed=near&bright&(bgd<=3)
    lab,n=ndi.label(near&bright)
    keep=np.isin(lab,np.unique(lab[seed]))&(lab>0)
    interior=fig&~keep
    interior=ndi.binary_opening(interior,iterations=1)
    gaps=ndi.binary_fill_holes(fig)&~fig
    interior=ndi.binary_fill_holes(interior)&~gaps
    lab,n=ndi.label(interior)
    if n>1:
        sz=ndi.sum(interior,lab,range(1,n+1)); interior=np.isin(lab,1+np.where(sz>2000)[0])
    # close thin cracks the edit model left in the silhouette (real gaps are far wider)
    cl=ndi.binary_closing(np.pad(interior,10),iterations=6)[10:-10,10:-10]
    cl[:ytop+20]=interior[:ytop+20]
    interior=cl
    hl=ndi.binary_fill_holes(interior)&~interior; lab,n=ndi.label(hl)
    if n:
        sz=ndi.sum(hl,lab,range(1,n+1))
        for i in np.where(sz<1500)[0]: interior[lab==i+1]=True
    hole=ndi.binary_fill_holes(interior)&~interior
    d=ndi.distance_transform_edt(~interior)
    if color is None: color=np.array([205,205,205],np.float32)
    bgval=np.median(a[~ndi.binary_dilation(fig,iterations=20)],axis=0)
    out=a.copy()
    old=keep|(fig&~interior)                      # old outline pixels outside new interior
    old[:ytop]=False
    band=np.clip(T+0.5-d,0,1)*(d>0)              # AA outer edge
    band[:ytop]=0
    rr=np.clip((np.arange(H)-ytop)/6.0,0,1)[:,None]; band=band*rr
    # leftovers outside the new outline (old outlines, stray bits) are inpainted from the surrounding background
    outside=(d>T+0.5)
    if force is not None: outside&=~ndi.binary_dilation(force,iterations=2)
    stray=outside&((g>22)|old)&(d<60)
    stray=ndi.binary_dilation(stray,iterations=2)&outside
    a8=np.clip(out,0,255).astype(np.uint8)
    out=cv2.inpaint(a8,stray.astype(np.uint8)*255,7,cv2.INPAINT_TELEA).astype(np.float32)
    # add back background grain so the filled areas are not flat
    noise=BGTEX-cv2.GaussianBlur(BGTEX,(0,0),3)
    out[stray]+=noise[stray]
    out=out*(1-band[...,None])+color*band[...,None]
    return out,interior
if __name__=='__main__':
    cand,outp=sys.argv[1],sys.argv[2]
    torso=sys.argv[3] if len(sys.argv)>3 and sys.argv[3]!='-' else None
    o=load(ORIG); c=load(cand)
    cc,Wm=ecc(o,c,(560,60,1060,480)); cw=warp(c,Wm)
    info={'cand':cand,'ecc_head':round(float(cc),4),'warp':Wm.round(5).tolist()}
    hm=head_mask(o); hdm=hand_mask()
    BGTEX0=background_texture(cw)
    OT,OC=outline_style(o); OT=max(OT,5.0); OC=np.maximum(OC,170).astype(np.float32); info['outline_T']=round(OT,2); info['outline_rgb']=OC.round().tolist()
    comp=blend(cw,o,hm)
    # clear the candidate's own choker spikes/outline beside the neck, then paste the original spikes
    bgval=np.median(o[:150,:250].reshape(-1,3),axis=0)
    zone=(((xx>=738)&(xx<781))|((xx>896)&(xx<=945)))&(yy>=458)&(yy<=544)
    zone=zone&(hm<0.5)
    fc=figure_mask(cw)
    for x in np.where(zone.any(0))[0]:
        col_=fc[520:600,x]; r=520+int(np.argmax(col_)) if col_.any() else 600
        zone[r-1:,x]=False
    shifted=np.roll(cw,-500,axis=1)  # plain background patch from the same rows (x 245-440 is empty background there)
    comp[zone]=shifted[zone]
    sp=choker_spikes(); comp[sp]=o[sp]
    # hands: original figure pixels on top of the candidate's background (candidate hand inpainted away)
    hreg=hdm>0.001
    cf=ndi.binary_dilation(figure_mask(cw),iterations=5)&ndi.binary_dilation(hreg,iterations=6)
    cw_clean=cv2.inpaint(np.clip(cw,0,255).astype(np.uint8),cf.astype(np.uint8)*255,9,cv2.INPAINT_TELEA).astype(np.float32)
    nz=BGTEX0-cv2.GaussianBlur(BGTEX0,(0,0),3); cw_clean[cf]+=nz[cf]
    fo_h=figure_mask(o)
    fmask=cv2.GaussianBlur(ndi.binary_dilation(fo_h,iterations=2).astype(np.float32),(0,0),1.2)
    top=cw_clean*(1-fmask[...,None])+o*fmask[...,None]
    comp=blend(comp,top,hdm)
    import __main__; __main__.BGTEX=background_texture(cw); BGTEX=__main__.BGTEX
    go=o.mean(2); so=o.max(2)-o.min(2)
    encl=((go<24)&(so<12))&(((xx>=690)&(xx<790))|((xx>=885)&(xx<980)))&(yy>=380)&(yy<470)
    fo=figure_mask(o)&~ndi.binary_opening(encl,iterations=1)
    force=((hm>0.5)&fo)|choker_spikes()
    force[488:531,781:897]=True
    comp,interior=redraw_outline(comp,prot=protect_zone(),ytop=466,T=OT,color=OC,force=force)
    # stray outline fragments left inside the jeans by the edit model -> inpaint
    g=comp.mean(2); sat=comp.max(2)-comp.min(2)
    din=ndi.distance_transform_edt(interior)
    fleck=(g>115)&(sat<18)&(din>7)&(yy>1150)&(yy<2150)&(hdm<0.01)
    fleck=ndi.binary_dilation(fleck,iterations=2)
    info['flecks_px']=int(fleck.sum())
    if fleck.any():
        comp=cv2.inpaint(np.clip(comp,0,255).astype(np.uint8),fleck.astype(np.uint8)*255,5,cv2.INPAINT_TELEA).astype(np.float32)
    # restore exact head/hands interior after outline redraw (outline only touches the rim)
    exact=(hm>=0.999)|(hdm>=0.999)|choker_spikes()
    inner=ndi.binary_erosion(interior,iterations=9)
    comp[exact&inner]=o[exact&inner]
    Image.fromarray(np.clip(comp,0,255).round().astype(np.uint8)).save(outp)
    print(json.dumps(info))
