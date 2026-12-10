"""master step 31: groin crease (bare) back to v14a weight below the tan band (the m8 continuous V-line left it ~0.6px thinner)"""
from common import *
from m29_handink import grow_ink
b=load('w/m30_b.png'); L=lum(b)
band=np.zeros(L.shape,bool)
for y in range(1084,1172):
    x=693+int(np.argmin(L[y,693:725]))
    band[y,max(x-4,0):x+5]=True
r1=band&box(0,1088,W,1100); r2=band&box(0,1100,W,1172)
b=grow_ink(b,r1,target_half=1.3,gmax=0.4,minarea=20)
b=grow_ink(b,r2,target_half=1.55,gmax=0.5,minarea=20)
save(b,'w/m31_b.png')
