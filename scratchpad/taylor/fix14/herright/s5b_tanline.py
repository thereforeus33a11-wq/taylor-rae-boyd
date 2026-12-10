# s5b: leg-opening tan line as ONE smooth curve (DECISIONS C / spec 7-USER): no S-bump under the rear hem,
# no vertical jog ("boy-short tab") at the cuff flap's back edge; the line runs smoothly under the flap and
# meets the thigh front contour. Skin keeps its shading: pixels that change class are converted through the
# tan<->pale map (lib13 PA/PB), done on a tan-equivalent image so form shading is continuous.
import sys; sys.path.insert(0,'tools')
from lib14 import *
B0=load('w/s5a_B.png').astype(np.float32); C0=load('w/s5a_C.png').astype(np.float32)
X0,Y0,X1,Y1=636,1086,984,1270
Bs=B0[Y0:Y1,X0:X1]; Cs=C0[Y0:Y1,X0:X1]
L=lum(Bs); S=Bs.max(2)-Bs.min(2)
ink=(L<115).astype(np.uint8)
inkd=cv2.dilate(ink,np.ones((3,3),np.uint8))
notink=(inkd==0)
n,lab=cv2.connectedComponents(notink.astype(np.uint8),connectivity=4)
seeds=[(690,1170),(700,1140),(850,1125),(850,1160),(930,1220),(660,1180),(940,1160)]
comp=np.zeros_like(notink)
for (x,y) in seeds:
    k=lab[y-Y0,x-X0]
    if k>0: comp|=(lab==k)
rim=(S<45)&(L>140)
skin=comp&~rim
print('skin px',skin.sum())
save(np.dstack([skin*255]*3).astype(np.uint8),'v/s5b_skinmask.png')
# old pale map
r=Bs[...,1]/np.maximum(Bs[...,0],1)
rm=cv2.medianBlur((np.clip(r,0,1)*255).astype(np.uint8),5)/255.0
pale_old=(rm>0.775)&skin
# unknown band around the old boundary
edge=cv2.morphologyEx(pale_old.astype(np.uint8),cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8))>0
unk=cv2.dilate(edge.astype(np.uint8),np.ones((3,3),np.uint8))>0
PAv=np.array(PA,np.float32); PBv=np.array(PB,np.float32)
T=np.where(pale_old[...,None],(Bs-PBv)/PAv,Bs)
valid=skin&~unk
Tf=fill_masked(T,(unk&skin).astype(np.float32),valid,sig=2.0,feather=0)
# new tan line
ctrl=[(640,1214),(648,1207),(655,1200),(663,1189),(670,1180),(680,1170),(690,1162),(700,1155),(710,1150),(720,1145),(735,1139),(760,1128),(785,1119),
      (810,1113),(830,1112),(850,1114),(870,1118),(890,1126),(905,1137),(920,1150),(935,1166),(950,1186),(960,1201),(968,1214),(976,1228)]
cur=np.asarray(catmull(ctrl,n=40),np.float32)
xs=np.arange(X0,X1); Tx=np.interp(xs,cur[:,0],cur[:,1])
yy=np.arange(Y0,Y1)[:,None].astype(np.float32)
f_new=np.clip((Tx[None,:]-yy)/1.5+0.5,0,1)          # 1 = pale (above the line)
newv=(1-f_new[...,None])*Tf+f_new[...,None]*(Tf*PAv+PBv)
# where to write: pixels whose class changes, plus 2 px around both lines
f_old=pale_old.astype(np.float32)
chg=(np.abs(f_new-f_old)>0.01)|unk|((f_new>0.01)&(f_new<0.99))
W=(chg&skin).astype(np.float32)
Bn=Bs*(1-W[...,None])+newv*W[...,None]
# clothed: same where the clothed shows the same skin; ink/skin AA pixels are unmixed against ink
same=(np.abs(Cs-Bs).max(2)<=3)
Cn=Cs.copy()
m=same&(W>0); Cn[m]=Bn[m]
# AA pixels against garment/ink edges in the clothed that are mixes of ink and the bare's skin
Lc=lum(Cs); Lb=lum(Bs); Lk=float(lum(INK[None,None,:].astype(np.float32))[0,0])
a=np.clip((Lb-Lc)/np.maximum(Lb-Lk,1),0,1)
pred=a[...,None]*INK+(1-a[...,None])*Bs
# other visible skin-ish pixels that differ from the bare (garment-edge AA, edge highlights): carry the
# bare's tone change over multiplicatively
warm=(Cs[...,0]-Cs[...,2]>20)&(Lc>60)
mix=(~same)&(W>0)&warm
ratio=Bn/np.maximum(Bs,1)
Cn[mix]=np.clip(Cs*ratio,0,255)[mix]
print('changed bare',int((W>0).sum()),'clothed same',int(m.sum()),'clothed mix',int(mix.sum()))
B=B0.copy(); C=C0.copy(); B[Y0:Y1,X0:X1]=Bn; C[Y0:Y1,X0:X1]=Cn
save(np.clip(B,0,255).astype(np.uint8),'w/s5b_B.png'); save(np.clip(C,0,255).astype(np.uint8),'w/s5b_C.png')
Tv=np.clip(Tf,0,255).astype(np.uint8); save(Tv,'v/s5b_Teq.png')
