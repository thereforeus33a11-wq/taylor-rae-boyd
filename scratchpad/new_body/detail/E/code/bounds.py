import numpy as np, json
from PIL import Image
a=np.asarray(Image.open('../../tall5/T5.png').convert('RGB')).astype(float)
R,G,B=a[...,0],a[...,1],a[...,2]; L=.3*R+.59*G+.11*B; r=R-np.maximum(G,B); sat=a.max(2)-a.min(2)
line=(L<110)&(r<28)
scl=(sat<22)&(L>=95)
iris=(r>=28)&(L<100)
inter=(scl|iris)&~line
def hairR(x,y): return (x<889-0.225*(y-300)+0.5)
def col(x,yc,ylo,yhi,eye):
    ok=lambda y: inter[y,x] and not (eye=='R' and hairR(x,y))
    cand=[y for y in range(ylo,yhi) if ok(y)]
    if not cand: return None
    s=min(cand,key=lambda y:abs(y-yc))
    t=s
    while t-1>=ylo and ok(t-1): t-=1
    b=s
    while b+1<yhi and ok(b+1): b+=1
    return [t-0.5+ (0.0), b+0.5]
out={}
for eye,(x0,x1,yc,ylo,yhi) in {'L':(966,1040,344,328,356),'R':(874,926,350,336,366)}.items():
    d={}
    for x in range(x0,x1):
        v=col(x,yc,ylo,yhi,eye)
        if v: d[x]=v
    out[eye]=d
    print(eye); print(' '.join(f'{x}:{v[0]:.1f}-{v[1]:.1f}' for x,v in d.items()))
json.dump(out,open('bounds_raw.json','w'))
