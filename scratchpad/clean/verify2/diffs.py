import numpy as np, cv2, itertools
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
V=['E1_MA','E1_MB','E2_MA','E2_MB']
F={v:cv2.imread(f'{S}/new_body/detail/mouth/final_{v}.png',cv2.IMREAD_UNCHANGED) for v in V}
M2={v:cv2.imread(f'{S}/clean/master_2x/final_{v}_2x.png',cv2.IMREAD_UNCHANGED) for v in V}
M1={v:cv2.imread(f'{S}/clean/master_1x/final_{v}_1x.png',cv2.IMREAD_UNCHANGED) for v in V}
for n,d in [('F',F),('M2',M2),('M1',M1)]:
    for v in V: print(n,v,d[v].shape,d[v].dtype)
def box(a,b):
    m=np.any(a!=b,axis=2) if a.ndim==3 else a!=b
    ys,xs=np.nonzero(m)
    if len(ys)==0: return None
    return (xs.min(),ys.min(),xs.max(),ys.max(),int(m.sum()))
for n,d in [('F',F),('M2',M2),('M1',M1)]:
    for a,b in itertools.combinations(V,2):
        print(n,a,b,box(d[a],d[b]))
