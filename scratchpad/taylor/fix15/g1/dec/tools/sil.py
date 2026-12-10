# Lateral silhouette of the bare front and back, crown-aligned (read-only)
import numpy as np, json, sys
from PIL import Image
from scipy import ndimage
B='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/inputs/'
CROWN={'front':78,'back':77}
AX={'front':800,'back':830}
def mask(v):
    a=np.array(Image.open(B+v+'/bare_v14clean.png').convert('RGB')).astype(int)
    bgc=a[5:10,5:10].reshape(-1,3).mean(0)
    m=np.abs(a-bgc).max(2)>14
    m=ndimage.binary_closing(m,iterations=1)
    m=ndimage.binary_fill_holes(m)
    return m
def runs(row):
    d=np.diff(np.concatenate([[0],row.astype(int),[0]]))
    s=np.where(d==1)[0]; e=np.where(d==-1)[0]-1
    return list(zip(s,e))
out={}
for v in ['front','back']:
    m=mask(v); c=CROWN[v]; ax=AX[v]
    res={}
    for r in range(600,2330,2):
        y=c+r
        if y>=m.shape[0]: break
        rs=runs(m[y])
        # body run(s): the run containing ax, else the two runs nearest ax on each side
        cont=[(s,e) for s,e in rs if s<=ax<=e]
        if cont:
            s,e=cont[0]; L=ax-s; R=e-ax; gap=None
        else:
            left=[(s,e) for s,e in rs if e<ax]; right=[(s,e) for s,e in rs if s>ax]
            if not left or not right: continue
            l=left[-1]; rr=right[0]
            L=ax-l[0]; R=rr[1]-ax; gap=(int(l[1]),int(rr[0]))
        res[r]=(int(L),int(R),gap)
    out[v]=res
json.dump({v:{str(k):val for k,val in d.items()} for v,d in out.items()},open(sys.argv[1],'w'))
