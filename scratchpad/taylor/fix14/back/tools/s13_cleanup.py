# s13: global cleanup
#  (a) skin pixels that differ between clothed and bare in small specks (inherited from v13) -> one version (clothed)
#  (b) clothed left sleeve corner: blocky pink patch -> v12's smooth band highlight
#  (c) outside-the-line fringe: pixels on the background side of an ink outline that are lighter than the background
#      (halo) become background; warm/cool tinted AA pixels there become neutral grey of the same luminance.
#      Ink pixels are never changed.
import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/back/tools')
from common14 import *
C,B=stage_load('s12')
C2=C.copy(); B2=B.copy()
yy,xx=np.mgrid[0:H,0:W]
# (a)
d=(np.abs(C-B).max(2)>6).astype(np.uint8)
n,lab,st,_=cv2.connectedComponentsWithStats(d,8)
EXCL=[(330,1030,520,1315),(1140,1030,1315,1315),(0,2270,W,H),(585,395,725,672),(955,395,1090,672),(780,1185,875,1275),(580,940,1075,1260)]
fixed=0
for i in range(1,n):
    x,y,w,h,a=st[i]
    if a>=60: continue
    cx,cy=x+w/2,y+h/2
    if any(x0<=cx<=x1 and y0<=cy<=y1 for (x0,y0,x1,y1) in EXCL): continue
    m=dil(lab==i,1)
    B2[m]=C[m]; fixed+=a
print('a) specks unified',fixed)
# (b)
c12=load('c12')
m=box(599,565,610,590)&((C[...,0]-C[...,1])>40)&((c12[...,0]-c12[...,1])>40)
C2[m]=c12[m]
print('b) sleeve corner px',int(m.sum()))
# (c)
def fringe(img):
    bgm=(np.abs(img-BG).max(2)<6).astype(np.uint8)
    n,lab,st,_=cv2.connectedComponentsWithStats(bgm,4)
    outer=np.zeros((H,W),bool)
    for i in range(1,n):
        if st[i][4]>5000: outer|=(lab==i)
    ink=lum(img)<80
    ring=dil(outer,1)&~outer&dil(ink,2)&~ink
    l=lum(img); s=sat(img)
    halo=ring&(l>BG.mean()+4)
    tint=ring&~halo&(s>16)&(l>90)
    out=img.copy()
    out[halo]=BG
    g=(l[...,None]/BG.mean())*BG[None,None,:]
    out[tint]=g[tint]
    return out,int(halo.sum()),int(tint.sum())
for it in range(3):
    C2,h1,t1=fringe(C2); B2,h2,t2=fringe(B2)
    print('c) pass',it,'halo/tint C',h1,t1,'B',h2,t2)
stage_save('s13',C2,B2)
