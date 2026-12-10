# t06: thumbs mostly hidden (H2): each thumb's visible length is shortened by compressing its body and lifting the tip 22 px;
# a soft lighter/pinker palm-edge strip along the inner edge of each hand.
import sys; sys.path.insert(0,sys.path[0])
from geo import *
D=sys.path[0]+'/..'
B=L(D+'/stages2/B_t05.png'); C=L(D+'/stages2/C_t05.png')
BGc=np.array([203,202,202.])
def ymap(y):
    if y<1202: return 1190+(y-1190)*34/12
    return y+22
def thumb(img,x0,x1,ystart,out):
    for y in range(ystart,1246):
        if y>=1216:
            seg=out[y,x0:x1]; isbg=False
            out[y,x0:x1]=BGc; continue
        yo=ymap(y); a=int(np.floor(yo)); f=yo-a
        out[y,x0:x1]=img[a,x0:x1]*(1-f)+img[a+1,x0:x1]*f
    return out
oB=B.copy(); oC=C.copy()
for (x0,x1) in ((462,496),(1168,1197)):
    oB=thumb(B,x0,x1,1190,oB)
    oC=thumb(C,x0,x1,1198,oC)
S(oB,D+'/stages2/B_t06.png'); S(oC,D+'/stages2/C_t06.png')
# ---- palm edge: soft lighter/pinker strip inside the thumb-side edge of each hand ----
PALM=np.array([214,150,128.])
prof=[0.55,0.5,0.4,0.28,0.15,0.05]
B6=L(D+'/stages2/B_t06.png'); C6=L(D+'/stages2/C_t06.png'); o=B6.copy(); l=lum(B6)
def strip(y0,y1,xlo,xhi,skin_left):
    for y in range(y0,y1):
        t=min((y-y0)/8,(y1-1-y)/8,1.0)
        xs=[x for x in range(xlo,xhi) if l[y,x]<70]
        if not xs: continue
        if skin_left:
            x=min(xs)-1
            while l[y,x]<110: x-=1
            for d,a in enumerate(prof): o[y,x-d]=o[y,x-d]+a*t*(PALM-o[y,x-d])
        else:
            x=max(xs)+1
            while l[y,x]<110: x+=1
            for d,a in enumerate(prof): o[y,x+d]=o[y,x+d]+a*t*(PALM-o[y,x+d])
strip(1202,1250,448,460,True)
strip(1211,1246,1204,1214,False)
dB=o-B6; same=(np.abs(C6-B6).max(2)<3)[...,None]
C7=C6+same*dB
S(o,D+'/stages2/B_t06.png'); S(C7,D+'/stages2/C_t06.png')
