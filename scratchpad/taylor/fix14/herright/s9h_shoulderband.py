# s9h: bare pale shoulder, back edge (x 703-735, y 476-586). After the v13 sleeve band was removed (s4/s9c) the pale
# skin there had no rim band and a 20 px wide flat darker block with a hard vertical edge at x~727 and a soft
# horizontal top at y~528 (reads as a patch). The tan upper arm right below has the art's structure measured from the
# outline's inner edge: rim band (t 2-5), core shadow band (t 6-11) with a soft ramp to the mid tone (t 12-17).
# Here that same profile is carried up the pale shoulder, following the contour (distance from the ink), mapped to the
# untanned tone (pale = tan*PA + PB, i.e. 75% of the tan differences), so rim and core shadow cross the tan line
# continuously and only the base tone steps. The core shadow fades out toward the lit shoulder top; the rim runs on.
import sys; sys.path.insert(0,'tools')
from lib14 import *
PA=np.array([0.725,0.761,0.79],np.float32)
B=load('w/s9g_B.png'); L=lum(B)
x0,x1,y0,y1=690,780,466,600
sub=B[y0:y1,x0:x1]; Ls=L[y0:y1,x0:x1]
ink=(Ls<100).astype(np.uint8)
d=cv2.distanceTransform(1-ink,cv2.DIST_L2,5)
# arm side: connected non-ink region containing a seed inside the shoulder
n,lab=cv2.connectedComponents((1-ink),connectivity=4)
arm=lab==lab[540-y0,740-x0]
GR=cv2.medianBlur(np.clip(sub[...,1]/np.maximum(sub[...,0],1)*200,0,255).astype(np.uint8),3)/200.0
pale=GR>0.775
# --- tan profile from the upper arm just below the tan line (rows 590-606), per t = x - e ---
prof=[]
for y in range(590,607):
    e=max(x for x in range(700,735) if L[y,x]<100)
    prof.append(B[y,e:e+34])
prof=np.median(np.array(prof),0)                     # index t = 0..33
Tmid=np.median(prof[20:32],0)
dT=prof-Tmid                                         # tan differences relative to the mid tone
print('tan profile L:',' '.join('%d'%v for v in lum(prof)))
def dTt(t):                                          # interpolated tan difference at distance t
    return np.stack([np.interp(t,np.arange(34),dT[:,c]) for c in range(3)],-1)
# --- per row mid tone of the pale shoulder (just beyond the block) ---
mid=np.zeros((y1-y0,3),np.float32)
for yy in range(y0,y1):
    e=max([x for x in range(696,736) if L[yy,x]<100] or [0])
    if yy<=576 and e: mid[yy-y0]=np.median(B[yy,e+28:e+34],0)
    else: mid[yy-y0]=mid[yy-y0-1]
gy,gx=np.mgrid[y0:y1,x0:x1].astype(np.float32)
t=d
amp_core=np.clip((gy-508)/30.0,0,1)                  # core shadow fades out toward the shoulder top
amp_rim=np.clip((gy-472)/8.0,0,1)
tshift=np.clip((gy-560)/25.0,0,1)*2.0                # the tan rim is ~2 px wider at the tan line: widen to meet it
teff=np.where(t<=4,t,np.maximum(4,t-tshift))
D=dTt(np.clip(teff,0,33))
isrim=(teff<5.5).astype(np.float32)[...,None]
amp=isrim*amp_rim[...,None]+(1-isrim)*amp_core[...,None]
target=mid[(gy-y0).astype(int)]+PA*D*amp
cool=np.clip((6.0-teff)/1.0,0,1)[...,None]*0.4         # rim: a little cooler, toward the pale rim of the hip
target=target*(1-cool)+np.array([215,218,222],np.float32)*cool
# tan line: fitted on the columns right of the band (sub-pixel GR crossing), extrapolated to the outline
GRr=B[...,1]/np.maximum(B[...,0],1)
xs=np.arange(726,772); yc=[]
for x in xs:
    col=GRr[570:600,x]; k=np.nonzero(col<0.765)[0][0]; g0,g1=col[k-1],col[k]
    yc.append(570+k-1+(g0-0.765)/(g0-g1)+0.5)        # boundary position (pixel-edge coordinates)
pc=np.polyfit(xs,yc,2); YT=np.polyval(pc,gx+0.5)
print('tan line fit',pc,'at x 712..726:',np.round(np.polyval(pc,np.arange(712,727,2)+0.5),2))
apale=np.clip(YT-gy,0,1)                             # fraction of the pixel above the tan line
w=arm&(t>=1.6)&(((gy<570)&pale)|((gy>=570)&(gy<=596)))
wr=np.clip((31-t)/5.0,0,1)                          # blend into the untouched skin past t 26-31
W=(w*wr).astype(np.float32)[...,None]
A=np.where(gy[...,None]>=570,apale[...,None],1.0)
out=sub*(1-W)+(target*A+sub*(1-A))*W
B2=B.copy(); B2[y0:y1,x0:x1]=out
save(B2,'w/s9h_B.png'); save(load('w/s9g_C.png'),'w/s9h_C.png')
L2=lum(B2)
for y in [480,500,520,540,560,576,582]:
    e=max(x for x in range(696,736) if L2[y,x]<100); print(y,e,' '.join('%3d'%v for v in L2[y,e+1:e+33]))
