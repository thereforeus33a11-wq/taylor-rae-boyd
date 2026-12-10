import sys, math
from lib import *
src,dst=sys.argv[1],sys.argv[2]
a=load(src).astype(float); o=a.copy(); L=lum(a)
INK=np.array([16,4,3.])
# ---------- navel cavity ----------
CX,CY=780.5,856.0
def cav(y):
    c1=h2r('#9C5A48'); c2=h2r('#B36F59')
    f=np.clip((y-842)/8.0,0,1); return c1*(1-f)+c2*f
inter=np.zeros(a.shape[:2],bool)
for y in range(836,867):
    lft=[x for x in range(770,782) if L[y,x]<40]; rgt=[x for x in range(779,792) if L[y,x]<40]
    if not lft or not rgt: continue
    xl=max(lft); xr=min([x for x in rgt if x>xl] or [xl+1])
    if y<=839: xl,xr=779,782
    for x in range(xl+1 if y>839 else 779, xr if y>839 else 783):
        inter[y,x]=True
for y,x in zip(*np.nonzero(inter)):
    p=a[y,x]; Lp=L[y,x]
    grey=abs(p[0]-p[1])<25 and abs(p[1]-p[2])<30
    if grey: c=np.clip((235-Lp)/(235-15),0,1)
    elif p[0]>1.5*p[1] and p[0]>120: c=0.0          # red gem / pink AA -> interior
    else:  # brownish mixes of ink and red/skin
        c=np.clip((110-Lp)/(110-15),0,1)
    o[y,x]=c*INK+(1-c)*cav(y)
# ---------- bezel ring + gem (4x supersampled RGBA) ----------
S=4; bx0,by0,bx1,by1=770,842,792,870
W,H=(bx1-bx0)*S,(by1-by0)*S
yy,xx=np.mgrid[0:H,0:W]
px=(xx+0.5)/S+bx0; py=(yy+0.5)/S+by0
dx=px-CX; dy=py-CY
def inell(ax,by): return (dx/ax)**2+(dy/by)**2<=1
col=np.zeros((H,W,3)); alp=np.zeros((H,W))
edge=h2r('#2A1A18')
m=inell(6.8,9.3); col[m]=edge; alp[m]=1
m=inell(6.0,8.5)
ang=np.degrees(np.arctan2(dy,dx))  # 0=right, 90=down
light=h2r('#DCDDE3'); mid=h2r('#A3A1A8'); dark=h2r('#6E6C74')
# light weight peaks at 180 (left), dark peaks at 45 (lower right)
def wpeak(center,width):
    d=np.abs((ang-center+180)%360-180); return np.clip(1-d/width,0,1)
wl=wpeak(195,80); wd=wpeak(40,65)
ring=mid[None,None,:]*(1-wl-wd)[...,None]+light*wl[...,None]+dark*wd[...,None]
col[m]=ring[m]
m=inell(4.0,6.5); col[m]=h2r('#2A1414')
gm=inell(3.5,5.5)
g1=h2r('#C4201D'); g2=h2r('#8C1313')
fy=np.clip((dy-(5.5/3))/1.5,0,1)[...,None]   # lower third darker
gc=g1*(1-fy)+g2*fy
col[gm]=gc[gm]
hl=(px>=779)&(px<781)&(py>=852)&(py<854)&gm
col[hl]=h2r('#F3A0A0')
# ring top: hide the part of the outer dark edge that is above the navel's interior? keep: bezel top edge
img=Image.fromarray(np.clip(col,0,255).astype(np.uint8)).resize((bx1-bx0,by1-by0),Image.LANCZOS)
am=Image.fromarray((alp*255).astype(np.uint8)).resize((bx1-bx0,by1-by0),Image.LANCZOS)
# premultiply-correct: render premultiplied colour
pm=Image.fromarray(np.clip(col*alp[...,None],0,255).astype(np.uint8)).resize((bx1-bx0,by1-by0),Image.LANCZOS)
A=np.clip(np.array(am,float)/255,0,1)[...,None]
C=np.array(pm,float)
reg=o[by0:by1,bx0:bx1]
out=np.where(A>1e-3, C + reg*(1-A), reg)
# only inside navel outline area (do not paint outside the outer ink)
o[by0:by1,bx0:bx1]=out
# ---------- ball ----------
BX,BY=779.0,822.3
ballc=h2r('#AAA8AF'); balld=h2r('#8F8D96')
for y in range(817,829):
    for x in range(773,786):
        p=a[y,x]; Lp=L[y,x]
        grey=abs(p[0]-p[1])<25 and abs(p[1]-p[2])<30
        if not grey or Lp<20: continue
        d=math.hypot(x-BX,y-BY)
        if d>5.5: continue
        c=np.clip((238-Lp)/(238-15),0,1)
        # slight shading: darker toward lower right
        t=np.clip(((x-BX)+(y-BY))/7.0,0,1)
        bc=ballc*(1-t)+balld*t
        o[y,x]=c*INK+(1-c)*bc
for (x,y) in [(777,819),(778,819),(777,820),(778,820)]:
    o[y,x]=h2r('#F2F4F8')
save(o,dst)
