# s9d: clothed only. The shorts' folded cuff ended in an open notch at the back contour (its bottom edge stopped
# at (656,1154), 6 px short of the contour, leaving a skin notch under the cuff's rear corner). The cuff's bottom
# edge is continued down to the back contour as in v12, and the small corner it closes is cuff fabric.
import sys; sys.path.insert(0,'tools')
from lib14 import *
C=load('w/s9c_C.png'); B=load('w/s9c_B.png')
CUFF=np.array([159,169,190],np.float32)
P=[(647.0,1150.6),(651,1150.6),(656.6,1151.6),(653.2,1156.3),(650.2,1160.0),(647.8,1163.2),(646.2,1165.6),(645.7,1162),(645.4,1158),(645.5,1154),(646.2,1151.5)]
m=poly(P)
C2=C*(1-m[...,None])+CUFF*m[...,None]
ext=[(668,1136.8),(664,1141.6),(660,1146.8),(656.3,1152.0),(653,1156.3),(650,1160.0),(647.6,1163.2),(645.6,1165.8)]
c=catmull(ext,n=16)
s=stroke(c,np.linspace(2.6,2.1,len(c)))
fade=np.ones_like(s); fade[:,:]=1
s[1130:1146,:]*=np.clip((np.arange(1130,1146)-1131)/12.0,0,1)[:,None]
C2=C2*(1-s[...,None])+INK*s[...,None]
for y in range(1147,1153):
    for x in range(649,658):
        p=C2[y,x]
        if p[0]-p[1]>25 and lum(p[None])[0]>110: C2[y,x]=CUFF   # skin specks left inside the cuff corner
save(C2,'w/s9d_C.png'); save(B,'w/s9d_B.png')
