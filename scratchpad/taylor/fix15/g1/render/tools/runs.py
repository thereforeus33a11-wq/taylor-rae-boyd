import numpy as np, sys
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix15/g1/render/tools')
from figmask import figmask
def runs(row):
    d=np.diff(np.concatenate([[0],row.astype(int),[0]]))
    s=np.nonzero(d==1)[0]; e=np.nonzero(d==-1)[0]-1
    return list(zip(s,e))
if __name__=='__main__':
    k=sys.argv[1]; y0,y1,st=map(int,sys.argv[2:5]); minw=int(sys.argv[5]) if len(sys.argv)>5 else 8
    m=figmask(k)
    for y in range(y0,y1,st):
        r=[(int(a),int(b),int(b-a+1)) for a,b in runs(m[y]) if b-a+1>=minw]
        print(y,r)
