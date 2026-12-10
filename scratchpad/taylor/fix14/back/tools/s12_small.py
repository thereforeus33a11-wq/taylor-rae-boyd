# s12: small local fixes.
#  (a) bare right armpit crease: one tapered stroke (mirror of the left one), no fork
#  (b) bare right hair edge at the sleeve-line height: remove the bump on the skin side
import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/back/tools')
from common14 import *
C,B=stage_load('s11')
C2=C.copy(); B2=B.copy()
yy,xx=np.mgrid[0:H,0:W]
def refill(img,m,ring=6,sigma=4.0,excl_dark=150):
    l=lum(img)
    src=dil(m,ring)&~m&(l>excl_dark)
    f,w=smooth_field(img,src,sigma)
    out=img.copy(); ok=m&(w>1e-3); out[ok]=f[ok]; return out
# (a)
er=poly([(1011.5,599),(1012.5,588),(1018,570),(1027,560),(1036,554),(1043,556),(1041,563),(1031,575),(1025,590),(1019,601)])
er&=lum(B2)<196
B2=refill(B2,dil(er,1)&poly([(1011.5,599),(1012.5,588),(1018,570),(1027,560),(1036,554),(1043,556),(1041,563),(1031,575),(1025,590),(1019,601)]))
cr=[(1038,559),(1034,564),(1030.2,570),(1027,576),(1024,583),(1021.2,591),(1019,598),(1017.2,604.5),(1016.4,608)]
cw=[0.6,1.2,1.8,2.3,2.5,2.4,2.1,1.5,0.7]
paint(B2,stroke_cov(cr,cw,n=10),np.array([56,24,10.]))
# (b)
for y in range(596,624):
    a=ink_centre(B,y,1009+(y-596)*0.25,4,thr=120)
    cx=a[0] if a else 1009+(y-596)*0.25
    for x in range(int(cx+2.0),int(cx+8)):
        if lum(B2[y:y+1,x:x+1])[0,0]<170: B2[y,x]=np.nan
bad=np.isnan(B2).any(2)
B2[bad]=0
B2=refill(B2,bad,ring=4,sigma=2.5)
# (c) the s6a buttock repaint had recoloured the anti-aliased outline/rim pixels along both outer hips
#     (salmon fringe outside the line). Put the s5 pixels back there wherever no later stage touched them.
for t in ('B','C'):
    a=load(ST+f'/{t}_s5.png'); b=load(ST+f'/{t}_s6a.png')
    cur=B2 if t=='B' else C2
    d=np.abs(b-a).max(2)>3
    prot=(lum(a)<70)|isband(a)|((sat(a)<25)&(lum(a)>60))|isbg(a,8)
    same=np.abs(cur-b).max(2)<=1
    m=d&prot&same&((xx<660)|(xx>1010))
    cur[m]=a[m]
    print(t,'restored',int(m.sum()))
# (d) bare left outer hip: the outline pauses (vertical for ~12 rows) at y 1072-1086 then flares again -> one smooth curve
xl=606.0; tr={}
for y in range(1036,1130):
    a=ink_centre(B2,y,xl,5,thr=110)
    if a: xl=a[0]
    tr[y]=xl
fy=[y for y in tr if (1040<=y<=1066) or (1092<=y<=1126)]
cf=np.polyfit(fy,[tr[y] for y in fy],3)
ys=list(range(1060,1100))
pts=[(float(np.polyval(cf,y)),y) for y in range(1058,1102,4)]
prof=[]
for d in range(0,11):
    prof.append(np.mean([B2[y,int(round(tr[y]+1.5+d))] for y in range(1084,1098)],0))
prof=np.array(prof)
wfn=lambda y: float(np.interp(y,[1060,1076,1092,1100],[13.5,12,10.5,10]))
out,xp=bridge_outline(B2,pts,ys,'left',width=2.6,band=(prof,wfn),clear_out=8,clear_in=16)
B2=out
print('hip fit at 1080: old %.1f new %.1f'%(tr[1080],np.polyval(cf,1080)))
# (e) bare right hip: cream flecks inside the rim band where the cuff corner was
xr=1045.0
for y in range(1036,1100):
    a=ink_centre(B2,y,xr,5,thr=110)
    if a: xr=a[0]
    for x in range(int(xr-17),int(xr-1)):
        p=B2[y,x]
        if p[0]>222 and p[0]-p[2]>22 and x>xr-15:
            nb=B2[y-2:y+3,x-2:x+3].reshape(-1,3); bl=nb[(nb[:,2]>nb[:,0]-8)]
            if len(bl): B2[y,x]=np.median(bl,0)
stage_save('s12',C2,B2)
print('ok',int(bad.sum()))
