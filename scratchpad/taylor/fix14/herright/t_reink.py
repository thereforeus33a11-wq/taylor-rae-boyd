import sys; sys.path.insert(0,'tools')
from reink import *
B=load('w/s2a_B.png'); L=lum(B)
pts=[]
for y in range(1002,1306,12):
    xs=np.nonzero(L[y,600:760]<100)[0]; pts.append((600+xs[0]+2.0,float(y)))
o=reink(B,pts,R=7,verbose=True)
save(o,'w/t_reink.png')
