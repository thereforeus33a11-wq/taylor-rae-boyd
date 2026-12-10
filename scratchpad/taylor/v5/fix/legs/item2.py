import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v5/fix/legs')
from common import *
interp = cv2.INTER_CUBIC if (len(sys.argv)<2 or sys.argv[1]=='cubic') else cv2.INTER_LANCZOS4
outname = sys.argv[2] if len(sys.argv)>2 else 's2.png'
src=load(W+'s1.png'); out=src.copy()
H,Wd=src.shape[:2]
Y0,Y1=1210,H; X0,X1=780,1160
D=101.0; ya,yb=1210,1300; yc,yd=2190,2260
def ss(u): u=np.clip(u,0,1); return u*u*(3-2*u)
ys=np.arange(H,dtype=np.float64)
k=ss((ys-ya)/(yb-ya))*(1-ss((ys-yc)/(yd-yc)))
cum=np.concatenate([[0],np.cumsum((k[1:]+k[:-1])/2)])  # trapezoid integral from 0
cum-=cum[ya]; cum[:ya]=0
dx=-D*cum/cum[yd+5]
dx[yd+5:]=-D
dx[np.abs(dx)<1e-3]=0
for y in [1210,1240,1270,1300,1450,1600,1690,1800,1930,2100,2200,2240,2260,2300]: print(y, round(dx[y],2))
np.save(W+'dx.npy',dx)
def gap(y): return 798+52*(min(max(y,1210),2240)-1210)/1030
reg=src[Y0:Y1,X0:X1]
nonbg=(np.abs(reg-202).max(-1)>8)
sel=np.zeros_like(nonbg)
for yy in range(Y0,Y1):
    g=int(np.ceil(gap(yy)))-X0
    sel[yy-Y0,g:]=True
sel[:, 1145-X0:]=False
legm=(nonbg&sel).astype(np.uint8)
# keep the largest component (the leg)
n,lab,st,_=cv2.connectedComponentsWithStats(legm,8)
big=1+np.argmax(st[1:,cv2.CC_STAT_AREA]); print('components',n-1,'largest',st[big,cv2.CC_STAT_AREA],'others',sorted(st[1:,cv2.CC_STAT_AREA])[-5:])
legm=(lab==big).astype(np.uint8)
mold=cv2.dilate(legm,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))>0
mold&=sel
Hh,Ww=reg.shape[:2]
mx=(np.arange(Ww)[None,:]+X0 - dx[Y0:Y1][:,None]) - X0
my=np.repeat(np.arange(Hh)[:,None],Ww,1).astype(np.float32)
mx=mx.astype(np.float32)
# use a wider source so x+101 is available: remap over the full-width rows
full=src[Y0:Y1].astype(np.float32)
mxf=(mx+X0).astype(np.float32)
warped=cv2.remap(full,mxf,my,interp,borderMode=cv2.BORDER_REPLICATE)
mfull=np.zeros((Hh,Wd),np.float32); mfull[:,X0:X1]=mold
mnew=cv2.remap(mfull,mxf,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0)>0.5
bg=src[Y0:Y1, X0+450:X1+450]
res=np.where(mnew[...,None],warped,np.where(mold[...,None],bg,reg))
# rows with zero displacement stay bit-identical
zero=(dx[Y0:Y1]==0)
res[zero]=reg[zero]
out[Y0:Y1,X0:X1]=np.clip(res,0,255)
save(out,W+outname)
np.save(W+'legmask_old.npy',mold); np.save(W+'legmask_new.npy',mnew)
d=(np.round(out)!=src).any(-1); yy,xx=np.where(d); print('changed',d.sum(),'bbox',xx.min(),xx.max(),yy.min(),yy.max())
