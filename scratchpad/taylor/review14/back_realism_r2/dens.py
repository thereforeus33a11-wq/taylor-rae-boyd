import numpy as np, cv2, sys
from PIL import Image
O='review14/back_realism_r2'
L=lambda p: np.asarray(Image.open(p).convert('RGB')).astype(np.float32)
B6=L('fix14/back/stages2/B_t06g.png'); C6=L('fix14/back/stages2/C_t06g.png')
B=L('fix14/back/bare_v14.png'); C=L('fix14/back/clothed_v14.png')
fB=np.load(O+'/frkB.npy'); fC=np.load(O+'/frkC.npy')
gr=B6[...,1]/np.maximum(B6[...,0],1)
pale=(gr>0.74)&(B6[...,0]>180)
# clothed skin visible mask: skin = R>G>B and not denim
sk=(C6[...,0]>150)&(C6[...,0]>C6[...,2]+30)
def comps(f,thr):
    m=(f>thr).astype(np.uint8)
    n,lab,st,cen=cv2.connectedComponentsWithStats(m,8)
    return cen[1:],st[1:]
for nm,f in [('B',fB),('C',fC)]:
    for thr in (20,45,80):
        cen,st=comps(f,thr)
        print(nm,thr,len(cen),'median area',np.median(st[:,4]) if len(st) else 0)
cen,st=comps(fB,20)
x0,y0,x1,y1=560,900,1100,1300
cs=25
H=(y1-y0)//cs; W=(x1-x0)//cs
D=np.zeros((H,W))
for (x,y) in cen:
    if x0<=x<x1 and y0<=y<y1: D[int((y-y0)//cs),int((x-x0)//cs)]+=1
D50=D*4  # per 50x50
np.set_printoptions(linewidth=250)
print('per 50x50 (25px cells x4), rows from y',y0)
for i in range(H):
    print(y0+i*cs, ' '.join('%3d'%v for v in D50[i]))
# image overlay
img=B.copy().astype(np.uint8)[y0:y1,x0:x1].copy()
big=cv2.resize(img,None,fx=2,fy=2,interpolation=cv2.INTER_NEAREST)
Dm=cv2.resize(D50.astype(np.float32),((x1-x0)*2,(y1-y0)*2),interpolation=cv2.INTER_NEAREST)
heat=cv2.applyColorMap(np.clip(Dm*6,0,255).astype(np.uint8),cv2.COLORMAP_JET)[...,::-1]
mix=(big*0.5+heat*0.5).astype(np.uint8)
# pale edge
pe=cv2.Canny((pale[y0:y1,x0:x1]*255).astype(np.uint8),50,150)
pe=cv2.resize(pe,None,fx=2,fy=2,interpolation=cv2.INTER_NEAREST)
mix[pe>0]=(255,255,255)
Image.fromarray(mix).save(O+'/dens_bare.png')
