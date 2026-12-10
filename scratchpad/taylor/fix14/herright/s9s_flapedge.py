# s9s: clothed only. Where the shorts' rear hem meets the red flap (x 725-732, y 1108-1138), the flap's left
# outline was ragged: a stray dark pixel poking into the skin, a light gap inside the line and a grey smear on the
# skin side (rows 1114-1124). Redrawn as one stroke through the line's measured centres, both sides keep their
# content (skin / red), with remnants cleaned below the hem line only (the hem line's junction is kept).
import sys; sys.path.insert(0,'tools')
from lib14 import *
from segdraw import segdraw
C=load('w/s9r_C.png'); B=load('w/s9r_B.png')
# skin-side remnants below the cuff corner (grey smear, stray dark pixel) -> the row's skin
Lc0=lum(C)
cen=lambda y: np.interp(y,[1114,1118,1122,1126],[730.5,730.1,729.8,729.4])
for y in range(1115,1125):
    sk=np.median(C[y,719:723],axis=0); skL=lum(sk[None])[0]
    for x in range(722,int(np.floor(cen(y)-1.6))):
        if Lc0[y,x]<skL-15: C[y,x]=sk
pts=[(733.4,1104.5),(732.7,1108),(731.4,1111),(730.5,1114),(730.1,1118),(729.8,1122),(729.4,1126),(728.4,1130),(727.3,1134),(726.2,1137.5)]
C2=segdraw(C,pts,[2.6,2.9,3.1,3.2,3.2,3.3,3.3],outside_pt=(740,1122),clean={'f':[0,0.3,0.36,1],'v':[0,0,1.8,1.8]},
           inner_off=1.6,fade=3.0,both_sides=True,verbose=True)
save(C2,'w/s9s_C.png'); save(B,'w/s9s_B.png')
Lc=lum(C2)
for y in range(1106,1138,2): print(y,' '.join('%3d'%Lc[y,x] for x in range(718,738)))
up=lambda I:cv2.resize(I[1095:1145,705:750],None,fx=7,fy=7,interpolation=cv2.INTER_NEAREST)
save(np.concatenate([up(C),np.full((350,6,3),(255,0,255),np.float32),up(C2)],1),'v/items/z56b.png')
