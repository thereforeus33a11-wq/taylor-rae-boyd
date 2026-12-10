from common import *
from rimfix import rim_delta, rim_zone, along_edge_smooth, despeck_band
from highlights import fix_highlights
from specks import edge_smooth
from masks import garment_masks
g,al=garment_masks()
C=load('C_raw.png'); B=load('Bare_raw.png')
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
# no glow outside the line: background-side pixels never get lighter than the plain background
def dehalo_bg(I):
    bgl=bgmask2(I,tol=14)
    sat=I.max(2)-I.min(2)
    adj=(cv2.dilate(bgl.astype(np.uint8),np.ones((3,3),np.uint8))>0)&(sat<25)&(I.mean(2)>150)
    m=bgl|adj
    out=I.copy(); out[m]=np.minimum(I[m],bgi[m])
    return out,int((np.abs(out-I).max(2)>2).sum())
Bf,nb=dehalo_bg(Bf); Cf,nc=dehalo_bg(Cf); print('dehalo',nb,nc)
save(Bf,'Bare_f.png'); save(Cf,'C_f.png')
