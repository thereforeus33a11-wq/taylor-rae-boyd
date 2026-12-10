import numpy as np, cv2
from PIL import Image
from scipy import ndimage as ndi
L=lambda p: np.array(Image.open(p).convert('RGB')).astype(int)
T=L('../../../tall5/T5.png'); A=L('../../cand_A.png'); X=L('../cand_A3.png'); R0=L('../fix1/cand_A3_r0.png')
H,W=T.shape[:2]; YY,XX=np.mgrid[0:H,0:W]
dT=np.abs(X-T).max(2); dA=np.abs(X-A).max(2); dR=np.abs(X-R0).max(2)
def bb(m):
    ys,xs=np.nonzero(m); return (xs.min(),ys.min(),xs.max(),ys.max(),m.sum()) if len(xs) else None
print('vsT5',bb(dT>0)); print('vsA',bb(dA>0)); print('vsR0',bb(dR>0))
print('A vs T5', bb(np.abs(A-T).max(2)>0))
eyes=((XX>=862)&(XX<946)&(YY>=292)&(YY<372))|((XX>=952)&(XX<1068)&(YY>=276)&(YY<364))
print('eye boxes diff vs T5', (dT[eyes]>0).sum())
g=T.mean(2); sat=T.max(2)-T.min(2)
# background: dark connected to border
bgc=(g<40)
lab,n=ndi.label(bgc); bl=set(np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]]))-{0}
bg=np.isin(lab,list(bl))
print('background px',bg.sum(),'changed vs T5',(dT[bg]>0).sum())
# grey outline (neutral 130-215)
ol=(sat<16)&(g>120)&(g<215)
print('neutral grey px changed vs T5',(dT[ol]>0).sum(), 'of', ol.sum())
# dark pixels (clothes, hair, lines)
dk=g<60
print('T5 g<60 changed vs T5',(dT[dk&~eyes]>0).sum(),' vs A',(dA[dk&~eyes]>0).sum())
dk2=g<90
print('T5 g<90 changed vs A',(dA[dk2&~eyes]>0).sum(), 'vsT5',(dT[dk2&~eyes]>0).sum())
# skin-ish mask of changed
m=dA>0
print('changed vs A whose T5 pixel is low-sat (<20) & g<120', (m&(sat<20)&(g<120)).sum())
# silhouette: non-background mask
def sil(I): 
    gg=I.mean(2); return gg>40
print('silhouette flips vs T5', (sil(X)!=sil(T)).sum())
# below 1470
print('below y1470 diff vs T5',(dT[1470:]>0).sum())
# tee region: big black region above hem; check dark pixels in torso box
tee=(XX>600)&(XX<1350)&(YY>560)&(YY<1050)
print('tee box changed vs T5',(dT[tee]>0).sum())
np.save('dA.npy',dA.astype(np.uint8)); np.save('dT.npy',dT.astype(np.uint8))
