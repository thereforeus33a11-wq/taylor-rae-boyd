# s20c (clothed): her right glove cuff top edge was hard-stepped against the background, and one background-grey
# pixel sat inside where the forearm band meets the cuff. Background-side anti-aliasing only (ink unchanged) + fill.
import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/back/tools')
from common14 import *
C,B=stage_load('s20b')
C2=C.copy()
# cuff top edge had no ink line (maroon/pink straight against the background): one thin tapered stroke
cov=stroke_cov([(1210.5,1057.4),(1212.5,1056.5),(1215.5,1055.5),(1218.5,1054.5),(1221.5,1053.4),(1223,1052.8)],[2.4,2.5,2.5,2.5,2.6,2.8],n=10)
paint(C2,cov,INK)
# hole: background-like pixels enclosed between band and cuff ink
reg=box(1198,1057,1206,1065)
hole=reg&(np.abs(C-BG).max(2)<12)
for y,x in zip(*np.nonzero(hole)):
    nb=C[y-1:y+2,x-1:x+2].reshape(-1,3); bl=nb[(nb[:,2]>nb[:,0]-5)&(nb.mean(1)>140)&(np.abs(nb-BG).max(1)>=12)]
    if len(bl): C2[y,x]=np.median(bl,0)
print('hole px',int(hole.sum()))
x0,y0,x1,y1=1196,1044,1238,1050
reg=C2[y0:y1,x0:x1]
bgm=np.abs(reg-BG).max(2)<8
fg=(~bgm).astype(np.float32)
SS=4
up=cv2.resize(cv2.GaussianBlur(fg,(0,0),0.9),((x1-x0)*SS,(y1-y0)*SS),interpolation=cv2.INTER_CUBIC)
covr=cv2.resize((up>0.5).astype(np.float32),(x1-x0,y1-y0),interpolation=cv2.INTER_AREA)
a=np.where(bgm,np.clip(covr,0,1)*0.85,0)[...,None]
C2[y0:y1,x0:x1]=reg*(1-a)+INK*a
print('aa px',int((a[...,0]>0.02).sum()))
stage_save('s20c',C2,B)
