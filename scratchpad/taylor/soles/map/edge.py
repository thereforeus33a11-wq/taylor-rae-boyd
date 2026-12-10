import sys, numpy as np
from PIL import Image
src=sys.argv[1]; mode=sys.argv[2]
a=np.asarray(Image.open(src).convert('RGB')).astype(int)
def isskin(p):
    r,g,b=p
    return r>150 and r-b>45 and g>90 and r>g  # caramel/peach skin
if mode=='col':  # for each x, scan downward from y0 to y1, report last skin y before non-skin
    xs=list(map(int,sys.argv[3].split(','))); y0,y1=int(sys.argv[4]),int(sys.argv[5])
    for x in xs:
        runs=[];inrun=False
        for y in range(y0,y1):
            s=isskin(a[y,x])
            if s and not inrun: start=y;inrun=True
            if not s and inrun: runs.append((start,y-1));inrun=False
        if inrun: runs.append((start,y1-1))
        print(x, runs, 'bottom px', [tuple(a[r[1],x]) for r in runs][-1:] )
else:
    ys=list(map(int,sys.argv[3].split(','))); x0,x1=int(sys.argv[4]),int(sys.argv[5])
    for y in ys:
        runs=[];inrun=False
        for x in range(x0,x1):
            s=isskin(a[y,x])
            if s and not inrun: start=x;inrun=True
            if not s and inrun: runs.append((start,x-1));inrun=False
        if inrun: runs.append((start,x1-1))
        print(y, runs)
