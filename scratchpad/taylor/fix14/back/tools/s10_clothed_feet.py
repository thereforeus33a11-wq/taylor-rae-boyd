# s10: clothed feet. (1) clean the two busy ankle/strap junctions (her-left outer, her-right outer) as one outline
# that runs into the strap's outer edge plus one tapered inner line; (2) restore soft anti-aliasing on the
# BACKGROUND side of the flip-flop outlines only (ink pixels are never changed).
import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/back/tools')
from common14 import *
C,B=stage_load('s9')
C2=C.copy()
yy,xx=np.mgrid[0:H,0:W]
# ---- (1) junctions
# outline paths = the bare foot outline (same silhouette in both images)
JL=dict(path=[(643.2,2296),(644.3,2300),(645.4,2305),(645.7,2309),(645.0,2313),(643.6,2316.6),(641.6,2319.6),(639.0,2322.4),(636.3,2325.2),(633.6,2328.0)],
        wid=[3.0,3.1,3.2,3.3,3.4,3.5,3.6,3.6,3.6,3.6],
        wedge=poly([(645.0,2309),(647.5,2309),(647.5,2321.5),(643.0,2321.5)]), wcol=(214,176,168))
JR=dict(path=[(1008.0,2296),(1006.8,2300),(1005.6,2305),(1005.6,2310),(1006.8,2314.4),(1008.8,2318),(1011.4,2321),(1014.4,2323.8),(1017.4,2326.6)],
        wid=[3.0,3.1,3.2,3.3,3.4,3.5,3.6,3.6,3.6],
        wedge=poly([(1004.5,2310),(1006.6,2310),(1010.2,2320.5),(1009.8,2325.6),(1004.6,2325.6)]), wcol=(228,178,158))
for J in (JL,JR):
    wm=J['wedge']&~isbg(C,8)
    # fill the wedge from the clean skin just below it (vertical gradient kept by a smooth field of the rows below)
    src=box(0,2326,W,2333)&dil(wm,6)&~(lum(C)<120)&~isbg(C,8)
    f,w=smooth_field(C,src,4.0)
    fill=np.where((w>1e-3)[...,None],f,np.array(J['wcol'],np.float32))
    C2[wm]=fill[wm]
    cov=stroke_cov(J['path'],J['wid'],n=10); paint(C2,cov,INK)
# ---- (2) background-side anti-aliasing of the flip-flop outlines
for (x0,x1) in ((585,770),(885,1070)):
    y0,y1=2300,2445
    reg=C2[y0:y1,x0:x1]
    bgm=np.abs(reg-BG).max(2)<8
    fg=(~bgm).astype(np.float32)
    SS=4
    up=cv2.resize(cv2.GaussianBlur(fg,(0,0),0.9),((x1-x0)*SS,(y1-y0)*SS),interpolation=cv2.INTER_CUBIC)
    hard=(up>0.5).astype(np.float32)
    covr=cv2.resize(hard,(x1-x0,y1-y0),interpolation=cv2.INTER_AREA)
    a=np.where(bgm,np.clip(covr,0,1)*0.85,0)[...,None]
    # colour of the nearest outline ink
    ink=np.where((lum(reg)<70)[...,None],reg,0); wi=(lum(reg)<70).astype(np.float32)
    inkf=cv2.GaussianBlur(ink,(0,0),1.5)/np.maximum(cv2.GaussianBlur(wi,(0,0),1.5),1e-4)[...,None]
    inkf=np.where((cv2.GaussianBlur(wi,(0,0),1.5)>1e-3)[...,None],inkf,INK)
    C2[y0:y1,x0:x1]=reg*(1-a)+inkf*a
stage_save('s10',C2,B)
d=np.abs(C2-C).max(2)>3
print('changed px',int(d.sum()))
