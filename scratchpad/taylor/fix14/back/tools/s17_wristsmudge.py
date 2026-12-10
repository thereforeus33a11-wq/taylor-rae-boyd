# s17 (bare): smudge between the rim band and the skin on her right wrist where the tan line meets the band.
# Skin pixels in the zone are refilled from clean skin around it: tan above the tan line, pale below, with the
# tan line kept as one anti-aliased step. Band and ink pixels are kept.
import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/back/tools')
from common14 import *
C,B=stage_load('s16')
B2=B.copy()
yy,xx=np.mgrid[0:H,0:W]
def gr(p): return p[...,1]/np.maximum(p[...,0],1)
# cuff line of the clothed image (same fit as s14)
T=C.transpose(1,0,2).copy(); xs=[]; ys=[]
for x in range(1166,1207):
    g=1084+(1061-1084)*(x-1158)/48; a=ink_centre(T,x,g,5,thr=90)
    if a and a[1]<=7: xs.append(x); ys.append(a[0])
cf=np.polyfit(xs,ys,2)
yc=np.polyval(cf,xx)            # tan line row per column (valid near the wrist)
l=lum(B)
band=(B[...,2]>B[...,0]-5)&(l>140)
ink=l<120
zone=poly([(1193,1057),(1203,1056),(1212,1072),(1214,1084),(1206,1088),(1195,1082),(1190,1068)])&~dil(ink,1)&~band
tan_ok=dil(zone,8)&~zone&~band&~ink&(gr(B)<0.745)&(yy<yc-1.5)&(l>110)
pale_ok=dil(zone,8)&~zone&~band&~ink&(gr(B)>0.765)&(yy>yc+1.5)&(l>150)
ft,wt=smooth_field(B,tan_ok,3.0); fp,wp=smooth_field(B,pale_ok,3.0)
ft2,_=smooth_field(B,tan_ok,8.0); fp2,_=smooth_field(B,pale_ok,8.0)
ft=np.where((wt>0.03)[...,None],ft,ft2); fp=np.where((wp>0.03)[...,None],fp,fp2)
f=np.clip(yc-yy,0,1)[...,None]          # share of the pixel above the tan line
fill=ft*f+fp*(1-f)
B2[zone]=fill[zone]
# the band pixels next to the zone: one band colour per side of the tan line (no grey/white flecks inside the band)
bz=dil(zone,2)&band
bt=np.array([188,197,209.]); bp=np.array([203,213,221.])
bcol=bt[None,None]*f+bp[None,None]*(1-f)
dev=np.abs(B-bcol).max(2)>14
B2[bz&dev]=bcol[bz&dev]
print('zone px',int(zone.sum()),'band px',int((bz&dev).sum()))
stage_save('s17',C,B2)
