from PIL import Image
import numpy as np, sys
def segs(f, rows):
    a=np.asarray(Image.open(f).convert('RGB')).astype(int)
    bg=a[5,5]; d=np.abs(a-bg).sum(2); m=d>30
    out={}
    for r in rows:
        row=m[r]; s=[];inrun=False
        for x in range(len(row)):
            if row[x] and not inrun: st=x; inrun=True
            if not row[x] and inrun:
                if x-st>2: s.append((st,x-1))
                inrun=False
        out[r]=s
    return out
f=sys.argv[1]; rows=[int(v) for v in sys.argv[2:]]
for r,s in segs(f,rows).items(): print(r,s)
