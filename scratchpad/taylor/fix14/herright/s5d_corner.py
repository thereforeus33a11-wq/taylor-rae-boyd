# s5d: clothed forearm = bare forearm (it is skin in both; the clothed copy had thin grey doubled lines inside
# both outlines), and the shorts' top-back outline (680-728, 992-1043) redrawn as one smooth stroke (no notch)
import sys; sys.path.insert(0,'tools')
from lib14 import *
import reink as RK
C=load('w/s5c_C.png'); B=load('w/s5c_B.png'); Lb=lum(B)
def runs(L,y,x0):
    x=x0
    while L[y,x]>=90: x-=1
    while L[y,x]<90: x-=1
    xl0=x+1; x=x0
    while L[y,x]>=90: x+=1
    while L[y,x]<90: x+=1
    return xl0,x-1
n=0
for y in range(935,1062):
    r,g,b_=C[y,762].astype(int)
    if r-g>90: break          # glove cuff
    rb,gb,bb=B[y,762].astype(float)
    if gb/rb>0.76: break      # bare's pale glove-tan wrist starts: leave the clothed rows above the cuff as drawn
    xl,xr=runs(Lb,y,762)
    C[y,xl+1:xr]=B[y,xl+1:xr]; n+=1
print('forearm rows copied',n,'last',y)
ctrl=[(678,1044.4),(687,1036.4),(695.9,1028.5),(705,1020.7),(711,1014.6),(716,1008),(720,1002.3),(724,997.6),(727.5,993.5)]
C=RK.reink(C,ctrl,R=5,thr=110,fixed_offset=None,csig=4.0,width=[3.0,3.0,3.0,2.9,2.8],out='bg',K=4,endfade=5)
save(C,'w/s5d_C.png'); save(B,'w/s5d_B.png')
