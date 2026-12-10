import sys; sys.path.insert(0,'tools')
from lockdraw import *
from lib13 import _g1d
C=load('w/s3a_C.png'); B=load('w/s3a_B.png')
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
low1=[(940,310),(922,327),(899,343),(877,359),(861,377),(852,396),(849,418)]
low2=[(960,314),(944,331),(922,349),(900,365),(881,382),(866,400),(849,418)]
E1c=[(931,200),(933,240),(938,270),(944,293)]+low1
E2c=[(959,200),(961,240),(963,268),(965,292)]+low2
E1b=[(905,160),(913,185),(921,212),(929,242),(938,270),(944,293)]+low1
E2b=[(930,152),(944,185),(954,215),(961,244),(964,270),(965,292)]+low2
L=lum(C); bb={}
for x in range(915,975):
    col=L[195:226,x]; d=np.nonzero(col<90)[0]; bb[x]=195+d.max()+1.0 if len(d) else 210.0
xs=np.array(sorted(bb)); ys=_g1d(np.array([bb[x] for x in xs]),1.5)
brim=lambda X: np.interp(X,xs,ys)
Cn,Pc=draw_lock(C,E1c,E2c,'clothed',brim=brim)
# brim's cast shadow on the top of the lock: one cel band whose lower edge rises toward the brim tip
sb=(yy<(234-(xx-931)*0.26)).astype(np.float32)
sb=cv2.GaussianBlur(sb,(0,0),0.6)*Pc
dark=Cn*np.array([0.77,0.69,0.66],np.float32)
Ld=lum(Cn); notline=np.clip((Ld-70)/40,0,1)
a=(sb*notline)[...,None]
Cn=Cn*(1-a)+dark*a
Bn,Pb=draw_lock(B,E1b,E2b,'bare',topfade=(158,192))
save(Cn,'w/s3b_C.png'); save(Bn,'w/s3b_B.png')
np.save('w/lockP_c.npy',Pc.astype(np.float16)); np.save('w/lockP_b.npy',Pb.astype(np.float16))
