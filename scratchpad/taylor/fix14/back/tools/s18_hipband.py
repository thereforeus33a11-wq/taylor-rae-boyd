# s18 (bare): her right hip rim band. s12(e) spread the band ~4 px inward while removing cream flecks (it reused
# freshly painted band pixels as neighbours). Undo that, then remove the flecks only inside the band's own span.
import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/back/tools')
from common14 import *
C,B=stage_load('s17')
B11=load(f'{ST}/B_s11.png'); B12=load(f'{ST}/B_s12.png')
B5=load(f'{ST}/B_s5.png'); B6=load(f'{ST}/B_s6a.png')
yy,xx=np.mgrid[0:H,0:W]
bx=box(1012,1028,1068,1108)
# s11 + s12(c) for the box
ref=B11.copy()
d=np.abs(B6-B5).max(2)>3
prot=(lum(B5)<70)|isband(B5)|((sat(B5)<25)&(lum(B5)>60))|isbg(B5,8)
same=np.abs(B11-B6).max(2)<=1
mc=d&prot&same&bx
ref[mc]=B5[mc]
chg=bx&(np.abs(B12-B11).max(2)>0)&(np.abs(B-B12).max(2)<=1)
B2=B.copy(); B2[chg]=ref[chg]
print('undone px',int(chg.sum()))
# flecks inside the band span only
l=lum(B2); n=0; xr=1045.0
for y in range(1036,1104):
    a=ink_centre(B2,y,xr,6,thr=110)
    if a: xr=a[0]
    e=int(np.floor(xr-1.5))
    while e>0 and lum(B2[y:y+1,e:e+1])[0,0]<140: e-=1
    xs=[]; x=e; run=0; lastb=None
    while x>e-18:
        p=B2[y,x]; isb=p[2]>p[0]-8 and p.mean()>140
        if isb: lastb=x; run=0
        else:
            run+=1
            if run>=3: break
        x-=1
    if lastb is None: continue
    span=list(range(lastb,e+1))
    bl=[B2[y,x] for x in span if B2[y,x,2]>B2[y,x,0]-8]
    med=np.median(bl,0)
    for x in span:
        p=B2[y,x]
        if p[0]>222 and p[0]-p[2]>22: B2[y,x]=med; n+=1
print('flecks',n)
stage_save('s18',C,B2)
