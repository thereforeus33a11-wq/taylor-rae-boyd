import numpy as np, sys
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/repose')
from sil import silhouette, ld
def runs(row):
    r=[];x=0;W=len(row)
    d=np.diff(np.concatenate([[0],row.astype(int),[0]]))
    s=np.nonzero(d==1)[0]; e=np.nonzero(d==-1)[0]
    return list(zip(s,e-1))
if __name__=='__main__':
    p=sys.argv[1]; ys=[int(v) for v in sys.argv[2:]]
    a=ld(p); m=silhouette(a)
    for y in ys:
        print(y, [(int(s),int(e),int(e-s+1)) for s,e in runs(m[y]) if e-s>3])
