# s9x: clothed only. Under the back sleeve's red hem (x 721-736, y 567-578) the hem's lower ink line had a 1 px
# light halo on the skin side (L 209-227 against the pale skin's ~193-207) plus three greyish pixels (saturation
# 27-40) - the "cream specks under the sleeve hem". Within 3 px below the line: halo pixels become the column's
# skin colour (median 4-7 px below the line); greyish pixels keep their ink coverage, re-blended on that skin.
# The line itself is not touched. The bare has no sleeve here (its shoulder skin is unchanged).
import sys; sys.path.insert(0,'tools')
from lib14 import *
C=load('w/s9w_C.png'); B=load('w/s9w_B.png'); L=lum(C); S=sat(C); O=C.copy(); n=0
for x in range(721,737):
    dk=np.where(L[560:590,x]<120)[0]; e=560+dk.max()
    T=np.median(C[e+4:e+8,x],0); TL=lum(T[None])[0]
    for y in range(e+1,e+4):
        if L[y,x]>TL+6: O[y,x]=T; n+=1
        elif S[y,x]<55:
            c=np.clip((TL-L[y,x])/(TL-14),0,1); O[y,x]=c*np.array(INK,np.float32)+(1-c)*T; n+=1
print('pixels',n)
save(O,'w/s9x_C.png'); save(B,'w/s9x_B.png')
# Below the hem, where it meets the arm's back contour (x 713-738, y 572-588), the skin and rim are visible in both
# images but the clothed copy was a mottled mix of lavender and cream pixels while the bare has the clean rim band
# (s9h, which rebuilt the bare's pale shoulder edge down to y 586, the tan-line step included). Shared skin must be identical: those clothed pixels (non-ink, not next to the clothed-only hem line) take
# the bare's pixels.
L=lum(O); LB=lum(B)
hem=(L<100)&(LB>=100)
near=cv2.dilate(hem.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)
m=np.zeros_like(hem); m[572:589,713:739]=True
m&=(L>150)&~near
print('shared-skin pixels copied from bare',int(m.sum()), 'max diff before', float(np.abs(O-B).max(-1)[m].max()))
O[m]=B[m]
save(O,'w/s9x_C.png')
# Same rule along the rest of the sleeve tan line on the upper arm (shared skin below the sleeve hem):
#  - x 739-746: the bare's tan step (s9h) continues into the clothed, so there is no seam at x 738/739;
#  - x 753-759: the bare had a light 3x3 block on the tan step (inherited from v13); it takes the clothed's smooth step;
#  - x 785-835: removing the sleeve-hem ghost line from the bare (s4, L67) moved its tan step 1-2 px; the bare takes
#    the clothed's tan step back (the clothed was never changed here and still matches v13's hem offset).
L=lum(O); LB=lum(B); S=sat(O)
cink=(L<120)&(LB>=120)
nearc=cv2.dilate(cink.astype(np.uint8),np.ones((5,5),np.uint8)).astype(bool)
skinC=(S>40)&(L>140)&(O[...,0]>O[...,1])&~nearc&(np.abs(O-B).max(-1)>1)
red=(O[...,1]<0.5*O[...,0])                         # sleeve red (excluded)
skinC&=~cv2.dilate(red.astype(np.uint8),np.ones((5,5),np.uint8)).astype(bool)
a=np.zeros_like(skinC); a[570:600,739:747]=True; a&=skinC; O[a]=B[a]
b=np.zeros_like(skinC); b[572:582,753:760]=True; b&=skinC; B[b]=O[b]
c=np.zeros_like(skinC); c[566:600,785:836]=True; c&=skinC; B[c]=O[c]
print('to clothed',int(a.sum()),' to bare',int(b.sum()),int(c.sum()))
save(O,'w/s9x_C.png'); save(B,'w/s9x_B.png')
# Thigh front below the shorts' front flap corner (x 955-985, y 1196-1262, review13 L98). (1) The bare's leg-opening
# tan line (s5b) ran 1-9 px BELOW the clothed flap's bottom edge for x 956-968, so pale skin would show under the
# flap tip: there the bare's pale skin below the flap edge (per column, from the clothed flap's last ink row) becomes
# tan through the pale/tan map, so the tan line meets the front contour at the flap tip with a crisp step.
# (2) The clothed rim band began at full width (7-9 px) right under the flap corner, a squared block, while the
# bare's rim (s7b/s9l) tapers in. The thigh there is visible in both images, so the clothed takes the bare's pixels
# (non-ink, away from the clothed-only flap outline): its rim emerges from under the flap already tapering.
L=lum(O); LB=lum(B); SB=sat(B)
GRB=B[...,1]/np.maximum(B[...,0],1)
PA_=np.array(PA,np.float32); PB_=np.array(PB,np.float32)
fx=np.arange(950,973); fy=[]
for x in fx:   # the flap's bottom: last row that is flap fabric (bluish) or clothed-only ink
    flap=((O[1150:1215,x,2]>O[1150:1215,x,0]+8)|(L[1150:1215,x]<90))&(LB[1150:1215,x]>=120)
    ck=np.where(flap)[0]; fy.append(1150+ck.max() if len(ck) else np.nan)
print('flap bottom rows',dict(zip(fx.tolist(),fy)))
fy=np.array(fy,float); fy[fx>964]=np.nan        # the flap ends at its tip (x 964); right of it is the bluish old rim
ok=np.isfinite(fy)
F=lambda x: np.interp(x,fx[ok],fy[ok])
# old tan boundary (continuous): last pale row + 0.5, per column
def T0(x):
    col=GRB[1120:1240,x]; sk=SB[1120:1240,x]>60; p=np.where((col>0.72)&sk)[0]; return 1120+p.max()+0.5
xa,xb=944,967.5; ya=T0(xa); sa=(T0(xa)-T0(xa-6))/6.0; yb=1199.0; sb=0.6
def Tn(x):                                    # cubic Hermite from the old line at x 944 to just under the flap tip
    t=(x-xa)/(xb-xa); h=xb-xa
    return (2*t**3-3*t**2+1)*ya+(t**3-2*t**2+t)*h*sa+(-2*t**3+3*t**2)*yb+(t**3-t**2)*h*sb
R0=np.array([187,187,190],np.float32)
nt=0
for x in range(945,968):
    tn=Tn(x); to=T0(x)
    if tn>to-0.25: continue
    pale_col=None
    # the tan right below the old line in this column (or the nearest column left of it that is not rim)
    xx=x
    while SB[int(to)+3,xx]<60: xx-=1
    tanc=np.median(B[int(to)+2:int(to)+6,xx],0)
    for y in range(int(tn)-3,int(to)+3):
        pix=B[y,x].copy(); s_=SB[y,x]
        if s_<20: continue                                   # rim band
        a_=np.clip(1-(s_-6)/(68-6),0,1) if s_<62 else 0.0   # rim share of a rim-edge pixel
        skin=(pix-a_*R0)/max(1-a_,1e-3)
        if GRB[y,x]>0.72 and a_==0: pale_col=skin
        pc=pale_col if pale_col is not None else skin
        f=np.clip(tn-(y-0.5),0,1)
        if y-0.5<=to:                                        # was pale (or the old step pixel)
            newskin=f*pc+(1-f)*tanc
            B[y,x]=a_*R0+(1-a_)*newskin; nt+=1
print('bare tan line pulled up to the flap edge: pixels',nt)
L=lum(O); LB=lum(B)
cink=(L<120)&(LB>=120)
nearc=cv2.dilate(cink.astype(np.uint8),np.ones((5,5),np.uint8)).astype(bool)
t=np.zeros_like(cink); t[1190:1263,955:986]=True
t&=(L>=120)&(LB>=120)&~nearc&(np.abs(O-B).max(-1)>1)
# only below the clothed flap's bottom edge
for x in range(955,986):
    yf=F(x)
    t[:int(np.floor(yf))+2,x]=False
print('thigh-front pixels to clothed',int(t.sum()))
O[t]=B[t]
save(O,'w/s9x_C.png'); save(B,'w/s9x_B.png')
