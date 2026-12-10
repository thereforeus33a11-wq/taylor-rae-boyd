import numpy as np, sys, json
from PIL import Image
U='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
def red_mask(a):
    r,g,b=[a[...,i].astype(int) for i in range(3)]
    return (r>150)&(g<90)&(b<90)&(r-g>90)
def scan(fn, xs, y0, y1):
    a=np.array(Image.open(U+fn).convert('RGB'))
    m=red_mask(a)
    out={}
    for x in xs:
        col=m[y0:y1,x]
        ys=np.where(col)[0]
        if len(ys)==0: out[x]=None; continue
        # longest run
        runs=[];s=ys[0];p=ys[0]
        for y in ys[1:]:
            if y!=p+1: runs.append((s,p)); s=y
            p=y
        runs.append((s,p))
        best=max(runs,key=lambda r:r[1]-r[0])
        out[x]=(int(best[0]+y0),int(best[1]+y0))
    return out
if __name__=='__main__':
    fn=sys.argv[1]; x0,x1,st=map(int,sys.argv[2].split(',')); y0,y1=map(int,sys.argv[3].split(','))
    r=scan(fn,range(x0,x1,st),y0,y1)
    for k,v in r.items(): print(k,v, (v[1]-v[0]+1) if v else '')
