import numpy as np, scipy.ndimage as nd
P='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/him/detail_work/global/'
m=np.load(P+'mask.npy')
lab,n=nd.label(m)
sizes=nd.sum(m,lab,range(1,n+1))
k=np.argmax(sizes)+1
fig=lab==k
fig=nd.binary_fill_holes(fig)
np.save(P+'fig.npy',fig)
rows=np.where(fig.any(1))[0]; cols=np.where(fig.any(0))[0]
print('figure bbox y',rows.min(),rows.max(),'x',cols.min(),cols.max())
H,W=fig.shape
# per-row: leftmost, rightmost, and runs
def runs(r):
    x=np.where(fig[r])[0]
    if len(x)==0: return []
    br=np.where(np.diff(x)>1)[0]
    starts=np.r_[x[0],x[br+1]]; ends=np.r_[x[br],x[-1]]
    return list(zip(starts,ends))
for y in range(0,H,20):
    r=runs(y)
    print(y, [(int(s),int(e),int(e-s+1)) for s,e in r])
