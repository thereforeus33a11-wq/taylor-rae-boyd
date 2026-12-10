from common import *
from rimfix import rim_delta, rim_zone, along_edge_smooth, despeck_band
from highlights import fix_highlights
from specks import edge_smooth
from masks import garment_masks
g,al=garment_masks()
C=load('C_raw.png'); B=load('Bare_raw.png')
from waistpatch import waist_patch
C,_=waist_patch(C,False); B,_=waist_patch(B,True)
hs=np.load('dbg_hs.npy')
hx=cv2.dilate(hs.astype(np.uint8),np.ones((5,5),np.uint8))>0
DB,zB=rim_zone(B,hx)
Bf=along_edge_smooth(B+DB,zB&~(cv2.dilate((np.abs(B+DB-B).max(2)<0).astype(np.uint8),np.ones((1,1),np.uint8))>0))
exC=hx|(cv2.dilate((al>0.3).astype(np.uint8),np.ones((3,3),np.uint8))>0)
DC,zC=rim_zone(C,exC)
Cf=along_edge_smooth(C+DC,zC&~exC)
Bf,okB=despeck_band(Bf,zB&~hx); Cf,okC=despeck_band(Cf,zC&~exC); print('despeck',okB.sum(),okC.sum())
Bf=fix_highlights(Bf)
# bare hands (from Q): dashed marks and flecks inside the lit edge bands
Bf=edge_smooth(Bf,(1203,1098,1245,1172),(24,55))
Bf=edge_smooth(Bf,(1238,1186,1262,1226),(2,32))
Bf=edge_smooth(Bf,(402,1060,468,1135),(-30,75))
Bf=edge_smooth(Bf,(402,1120,450,1192),(-15,70))
# her right wrist: the arm outline breaks where the glove cuff used to start (A's line ends, Q's starts 1 px over)
from strokes import tapered_stroke
bgi=bgimg()
yy,xx=np.mgrid[0:H,0:W]
fl=(yy>=1032)&(yy<=1050)&(xx>=1197)&(xx<=1203)&((Bf[...,2]>Bf[...,0]+2)|(np.abs(Bf-bgi).max(2)>6))&(Bf.mean(2)>120)
Bf[fl]=bgi[fl]
fl2=(yy>=1030)&(yy<=1037)&(xx>=1198)&(xx<=1201)
Bf[fl2]=bgi[fl2]
st=tapered_stroke([(1194.0,1025.0),(1195.0,1030.0),(1195.9,1034.0),(1196.3,1040.0),(1196.6,1046.0),(1196.8,1050.0),(1197.2,1054.0)],2.3,2.3,wmid=2.4)
Bf=Bf*(1-st[...,None])+INK*st[...,None]
from shoulderwarp import shoulder_warp
Bf,ml,mr=shoulder_warp(Bf); print('shoulder warp max',round(ml,1),round(mr,1))
from waistpatch import junction_band
Bf,n1,w1=junction_band(Bf); Cf,n2,w2=junction_band(Cf); print('junction',n1,w1,n2,w2)
from handfix import left_wrist, wrist_warp
from handfix import hand_band
Bf=left_wrist(Bf); Bf,uw=wrist_warp(Bf); np.save('dbg_pre_hb.npy',Bf); Bf,nfl=hand_band(Bf); print('wrist warp',round(uw,1),'hand flecks',nfl)
from handfix import knuckle
Bf,nk=knuckle(Bf); print('knuckle',nk)
from handfix import repaint_line, right_hand_warp
Bf,urw=right_hand_warp(Bf); Bf,j0=repaint_line(Bf,'R',1183,1228,1022,1062); print('right hand warp',round(urw,1),j0)
Bf,j1=repaint_line(Bf,'L',1128,1172,1054,1076); Bf,j2=repaint_line(Bf,'R',492,534,1054,1078); print('inner wrists',j1,j2)
from foreband import forearm_bands
Bf,tb=forearm_bands(Bf,True); Cf,tc=forearm_bands(Cf,False); print('forearm bands',tb,tc)
# stray pink tick on the background beside her left waist (also in v12)
tk=(xx>=899)&(xx<=904)&(yy>=2340)&(yy<=2358); Bf[tk]=bgi[tk]   # faint grey tick on the bg beside her left heel (bare)
tk=(xx>=688)&(xx<=690)&(yy>=816)&(yy<=832)&(np.abs(Bf-bgi).max(2)>3); Bf[tk]=bgi[tk]
tk=(xx>=688)&(xx<=690)&(yy>=816)&(yy<=832)&(np.abs(Cf-bgi).max(2)>3); Cf[tk]=bgi[tk]
# no glow outside the line: background-side pixels never get lighter than the plain background
def dehalo_bg(I):
    bgl=bgmask2(I,tol=14)
    sat=I.max(2)-I.min(2)
    adj=(cv2.dilate(bgl.astype(np.uint8),np.ones((3,3),np.uint8))>0)&(sat<25)&(I.mean(2)>150)
    m=bgl|adj
    out=I.copy(); out[m]=np.minimum(I[m],bgi[m])
    return out,int((np.abs(out-I).max(2)>2).sum())
Bf,nb=dehalo_bg(Bf); Cf,nc=dehalo_bg(Cf); print('dehalo',nb,nc)
# enclosed background gaps between fingers (not border-connected, so dehalo_bg misses them): no cyan glow on the bg side
def dehalo_holes(I,boxes):
    out=I.copy(); n=0
    for (x0,y0,x1,y1) in boxes:
        sub=I[y0:y1,x0:x1]; bsub=bgi[y0:y1,x0:x1]
        cand=(np.abs(sub-bsub).max(2)<14).astype(np.uint8)
        k,lab,st,_=cv2.connectedComponentsWithStats(cand,connectivity=4)
        hole=np.isin(lab,[i for i in range(1,k) if st[i,4]>=20])
        adj=(cv2.dilate(hole.astype(np.uint8),np.ones((3,3),np.uint8))>0)&~hole
        cy=adj&(sub[...,2]>sub[...,0]+8)&(sub.mean(2)>170)
        o=out[y0:y1,x0:x1]; o[cy]=bsub[cy]; n+=int(cy.sum())
    return out,n
Bf,nh=dehalo_holes(Bf,[(1170,1080,1280,1265),(390,1040,485,1300)]); print('holes',nh)
save(Bf,'Bare_f.png'); save(Cf,'C_f.png')
