import sys
from PIL import Image
import numpy as np
f=sys.argv[1]; x0,x1,y0,y1=map(int,sys.argv[2:6]); step=int(sys.argv[6]) if len(sys.argv)>6 else 2
a=np.asarray(Image.open(f).convert('RGB')).astype(int)
def cls(p):
    r,g,b=p; lum=0.3*r+0.59*g+0.11*b
    if not (r>b+25 and lum>70): return 'x'
    gr=g/max(r,1)
    if gr>=0.88: return 'h'
    if gr>=0.78: return 'P'
    if gr>0.72: return 'm'
    return 't'
for x in range(x0,x1,step):
    s=''.join(cls(a[y,x]) for y in range(y0,y1))
    # find first P run of >=4 below a t
    import re
    m=re.search(r't([^tP]*)P{4,}',s)
    if m:
        top=y0+m.start(1); w=len(m.group(1))
        # band extent
        pm=re.match(r'P+',s[m.end(1):]); bh=pm.end() if pm else 0
        ps=a[top+w:top+w+bh,x]; pal=np.median(ps,0).astype(int); sd=ps.std(0).mean()
        tn=np.median(a[max(top-8,0):top-2,x],0).astype(int)
        print(x,'top',top+w,'trans',w,'bandh',bh,'pale',tuple(int(v) for v in pal),'sd%.1f'%sd,'tan',tuple(int(v) for v in tn),'|',s)
    else:
        print(x,'NOEDGE','|',s)
