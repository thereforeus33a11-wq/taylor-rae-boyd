import numpy as np
from PIL import Image
from scipy import ndimage as ndi
B='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/'
T=np.array(Image.open(B+'tall5/T5.png').convert('RGB')).astype(int)
A=np.array(Image.open(B+'detail/cand_A.png').convert('RGB')).astype(int)
C=np.array(Image.open(B+'detail/v3/cand_A3.png').convert('RGB')).astype(int)
im=Image.open(B+'detail/v3/cand_A3.png'); print(im.mode, im.size, im.info)
print(T.shape,C.shape)
dT=np.abs(C-T).max(2); dA=np.abs(C-A).max(2)
print('changed vs T5',(dT>0).sum(),' vs A',(dA>0).sum())
ys,xs=np.nonzero(dA); print('bbox vs A', xs.min(),xs.max(),ys.min(),ys.max())
ys,xs=np.nonzero(dT); print('bbox vs T', xs.min(),xs.max(),ys.min(),ys.max())
# eye boxes
H,W=T.shape[:2]; YY,XX=np.mgrid[0:H,0:W]
def box(x0,y0,x1,y1): return (XX>=x0)&(XX<x1)&(YY>=y0)&(YY<y1)
EY=box(862,292,946,372)|box(952,276,1068,364)
print('eye vs T5',(dT[EY]>0).sum())
g=T.mean(2)
bg=(T.max(2)<8)
print('bg changed', (dT[bg]>0).sum(), 'bgcount',bg.sum())
outline=(np.abs(T[...,0]-T[...,2])<16)&(np.abs(T[...,0]-T[...,1])<16)&(g>120)&(g<215)
print('neutral-grey px changed vs T5', (dT[outline]>0).sum())
nb=g<60; print('near-black(<60) changed vs T5',(dT[nb]>0).sum(), 'max', dT[nb].max())
print('below y1470 vs T5',(dT[1470:]>0).sum())
# changes by label of T5 pixel class, for changed px vs T
ch=dT>0
sat=T.max(2)-T.min(2)
print('changed px where T5 is low-sat (<20):', (ch&(sat<20)).sum())
lo=ch&(sat<20); yy,xx=np.nonzero(lo); 
if len(yy): print(' coords sample', list(zip(xx[:30],yy[:30])))
# dark-ish changed px (T5 gray<90)
d=ch&(g<90); yy,xx=np.nonzero(d); print('changed where T5 gray<90:', d.sum())
lab,n=ndi.label(d); 
for s in ndi.find_objects(lab)[:40]:
    print('  ', s[1].start,s[0].start,s[1].stop,s[0].stop)
# silhouette: nonblack
sT=T.max(2)>8; sC=C.max(2)>8; print('silhouette flips',(sT!=sC).sum())
