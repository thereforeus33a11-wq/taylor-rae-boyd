# s5c: clothed rear hem: remove the stray grey vertical line (709-714, 1096-1130), redraw the cuff band's
# lower ink line as one crisp stroke from the buttock contour to the glove (it went weak/broken at x>700)
import sys; sys.path.insert(0,'tools')
from lib14 import *
import reink as RK
C=load('w/s5b_C.png').astype(np.float32); B=load('w/s5b_B.png').astype(np.float32)
L=lum(C)
# 1. stray line: pixels in x 709-715 that differ from the average of their +-3 px neighbours (away from the ink line)
M=np.zeros(L.shape,np.float32)
for y in range(1094,1132):
    for x in range(709,716):
        l1=L[y,x-3]; l2=L[y,x+3]
        if min(l1,l2)>150 and abs(L[y,x]-0.5*(l1+l2))>5: M[y,x]=1
M=cv2.dilate(M,np.ones((1,3),np.uint8))
M[L<150]=0
print('stray px',int(M.sum()))
for y,x in zip(*np.nonzero(M)):
    C[y,x]=0.5*(C[y,x-3]+C[y,x+3])
# stray-line residue on the skin just below the band (706-717, 1112-1131): refill from the surrounding skin
Ls=lum(C)
box_=np.zeros(L.shape,np.float32); box_[1112:1132,706:718]=1
valid=(Ls>185)&(box_==0)
M2=box_*(Ls>150)
C=fill_masked(C,M2,valid,sig=2.5,feather=0)
# 2. hem lower line
ctrl=[(662,1140.5),(668,1136),(674,1130.6),(680,1126),(688,1121),(696,1116.6),(704,1112.2),(712,1108.3),(720,1104.8),(727,1101.8),(731,1100.2)]
C2=RK.reink(C.astype(np.uint8),ctrl,R=4,thr=120,fixed_offset=None,csig=3.0,width=[2.2,2.3,2.3,2.2,2.2,2.2],out='shift',K=4,endfade=3)
C2=C2.astype(np.float32)
# keep the glove's own outline pixels as they were
g=np.zeros(L.shape,bool); g[1090:1115,727:740]=True
keep=g&(L<90)
C2[keep]=C[keep]
# greyish AA under the new line (709-719, 1110-1118): re-mix as ink over the skin just below
Lq=lum(C2.astype(np.uint8)); Sq=C2.max(2)-C2.min(2)
for x in range(706,720):
    yc=1108.3-(x-712)*0.44
    for y in range(int(np.ceil(yc+1.0)),1120):
        if Lq[y,x]>60 and Sq[y,x]<45 and Lq[y+1,x]>Lq[y,x]-200:
            yb=y
            while yb<y+8 and (Sq[yb,x]<45 or Lq[yb,x]<150): yb+=1
            sk=C2[yb,x].copy(); ls=float(lum(sk[None,None].astype(np.uint8))[0,0])
            a=np.clip((ls-Lq[y,x])/max(ls-20,1),0,1)
            C2[y,x]=a*INK+(1-a)*sk
save(np.clip(C2,0,255).astype(np.uint8),'w/s5c_C.png'); save(B.astype(np.uint8),'w/s5c_B.png')
