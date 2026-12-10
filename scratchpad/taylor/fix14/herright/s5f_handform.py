# s5f: bare hand form shading (DECISIONS C, spec 8b): the untanned back of the hand and wrist get the same
# form as the covered/tan surroundings: the wrist takes the tan forearm's cross-profile (shadow side on the
# back edge), the back of the hand takes the low-frequency shading of the clothed glove that covers the same
# hand (shadow side, metacarpal planes, knuckle bumps), at reduced amplitude, warmer in the shadows.
import sys; sys.path.insert(0,'tools')
from lib14 import *
B=load('w/s5e_B.png').astype(np.float32); C=load('w/s5e_C.png').astype(np.float32)
X0,Y0,X1,Y1=712,1040,860,1250
Bs=B[Y0:Y1,X0:X1]; Cs=C[Y0:Y1,X0:X1]
Lb=lum(Bs); Lc=lum(Cs)
notink=(Lb>=110).astype(np.uint8)
notink=cv2.erode(notink,np.ones((3,3),np.uint8))
n,lab=cv2.connectedComponents(notink,connectivity=4)
hand=lab==lab[1160-Y0,775-X0]
gr=Bs[...,1]/np.maximum(Bs[...,0],1)
pale=hand&(gr>0.765)
pale=cv2.morphologyEx(pale.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8))>0
print('pale hand px',pale.sum())
yy=np.arange(Y0,Y1)[:,None]*np.ones((1,X1-X0))
# glove shading (below the cuff)
red=(Cs[...,0]-Cs[...,1]>70)&(Lc>25)
gm=pale&red&(yy>=1114)
Lg=np.where(gm,Lc,0); Wg=gm.astype(np.float32)
num=cv2.GaussianBlur(Lg,(0,0),2.5); den=cv2.GaussianBlur(Wg,(0,0),2.5)
Lgs=num/np.maximum(den,1e-3)
# fill gaps (glove-free px inside the pale hand) with a wider normalised blur
num2=cv2.GaussianBlur(Lg,(0,0),8); den2=cv2.GaussianBlur(Wg,(0,0),8)
Lgs=np.where(den>0.3,Lgs,num2/np.maximum(den2,1e-3))
med=np.median(Lc[gm])
rg=Lgs/med
fg=np.clip(1+0.42*(rg-1),0.83,1.05)
# extensor tendons: four faint light ridges fanning from the wrist to the knuckles, soft grooves between
tend=np.zeros_like(fg)
wr=[(760,1112),(770,1112),(780,1112),(790,1114)]; kn=[(748,1203),(768,1208),(788,1207),(806,1198)]
yyf=np.arange(Y0,Y1)[:,None].astype(np.float32); xxf=np.arange(X0,X1)[None,:].astype(np.float32)
for (xa,ya),(xb,yb) in zip(wr,kn):
    tt=np.clip((yyf-ya)/(yb-ya),0,1); xc=xa+(xb-xa)*tt
    d=np.abs(xxf-xc)
    prof_=np.exp(-0.5*(d/1.6)**2)-0.45*np.exp(-0.5*((d-4.0)/1.8)**2)
    env=np.clip((yyf-ya)/25,0,1)*np.clip((yb-yyf)/10,0,1)
    tend+=prof_*env
fg=fg*(1+0.035*tend)
# forearm cross-profile for the wrist
fr=[]
Lfull=lum(B)
prof=np.median(Lfull[1040:1056,X0:X1],axis=0)
fmask=np.zeros(X1-X0,bool)
row=Lfull[1048]; x=766
while row[x]>=90: x-=1
xl=x
x=766
while row[x]>=90: x+=1
xr=x
fmask[xl+2-X0:xr-1-X0]=True
print('forearm cols',xl,xr)
pm=np.median(prof[fmask])
pf=np.where(fmask,prof/pm,1.0)
pf=cv2.GaussianBlur(pf[None,:].astype(np.float32),(0,0),1.5)[0]
ff=np.clip(np.ones_like(fg)*pf[None,:],0.80,1.05)
t=np.clip((yy-1104)/20.0,0,1)
F=(1-t)*ff+t*fg
F=np.where(pale,F,1.0)
F=cv2.GaussianBlur(F.astype(np.float32),(0,0),0.8)
F=np.where(pale,F,1.0)
e=np.array([0.8,1.0,1.2],np.float32)
out=Bs*np.power(F[...,None],e)
B[Y0:Y1,X0:X1]=np.where(pale[...,None],out,Bs)
save(np.clip(B,0,255).astype(np.uint8),'w/s5f_B.png'); save(np.clip(C,0,255).astype(np.uint8),'w/s5f_C.png')
v=np.clip((F-0.8)/0.3*255,0,255).astype(np.uint8); save(np.dstack([v]*3),'v/s5f_F.png')
print('F range',F[pale].min(),F[pale].max(),'mean',F[pale].mean())
