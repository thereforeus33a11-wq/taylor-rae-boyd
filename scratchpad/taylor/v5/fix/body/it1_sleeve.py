import sys
from lib import *
src,dst=sys.argv[1],sys.argv[2]
a=load(src).astype(float); o=a.copy()
L=lum(a)
X0,Y0,X1,Y1=646,576,682,630
INK=np.array([18,4,4.])
def isred(p): return p[0]>90 and p[0]>2*p[1]
top={}
for x in range(652,677):
    ys=[y for y in range(572,615) if isred(a[y,x])]
    if not ys: continue
    lr=max(ys)
    for y in range(lr+1,620):
        if L[y,x]>70 and not isred(a[y,x]): top[x]=y;break
xs=np.array([x for x in top if 658<=x<=675]); ys=np.array([top[x] for x in xs])
k,b=np.polyfit(xs,ys,1); print('top',top,'slope',k,b)
H=13.0
def yl(x): return k*x+b
def bandcol(x):
    c1=h2r('#DDB08E'); c2=h2r('#EAC2A2')
    f=np.clip((x-658)/5.0,0,1)
    return c1*(1-f)+c2*f
poly=[(640,yl(640)-6),(682,yl(682)-6),(682,yl(682)+H),(640,yl(640)+H)]
al=poly_alpha([poly],(X0,Y0,X1,Y1))
Lstrip=175.0
for x in range(652,677):
    bc=bandcol(x)
    ystart=top.get(x, int(yl(x)))
    for y in range(int(yl(x))-6, int(yl(x)+H)+2):
        p=a[y,x]; ai=al[y-Y0,x-X0]
        if ai<=0.002 or isred(p): continue
        bl=p[2]-p[0]
        if bl>-15: continue                 # blue-grey rim: keep
        if y<ystart: continue               # trim ink above
        if L[y,x]<165 and y<=ystart+1 and x>=658 and x<676:
            # AA pixel of the trim's bottom ink: recompose ink + band
            t=np.clip((Lstrip-L[y,x])/(Lstrip-15),0,1)
            o[y,x]=t*INK+(1-t)*(ai*bc+(1-ai)*p)
            continue
        if x==676:
            # contour AA column: recompose with band as skin component
            t=np.clip((172-L[y,x])/(172-15),0,1)
            o[y,x]=t*INK+(1-t)*(ai*bc+(1-ai)*a[y,x-4])
            continue
        if L[y,x]<60: continue
        o[y,x]=ai*bc+(1-ai)*p
# pale sliver along inner contour below the band -> arm tone sampled 4 px in
for y in range(int(yl(676)+H)-1,629):
    for x in range(675,680):
        if y<=yl(x)+H-0.5 and x<=676: continue   # already band
        p=a[y,x]; Lp=L[y,x]
        arm=a[y,x-4] if x-4<=672 else a[y,672]
        if Lp<35: continue
        sat=p[0]-p[2]
        if sat<75 or Lp>lum(arm)+8:
            t=np.clip((174-Lp)/(174-15),0,1)
            o[y,x]=t*INK+(1-t)*arm
save(o,dst)
