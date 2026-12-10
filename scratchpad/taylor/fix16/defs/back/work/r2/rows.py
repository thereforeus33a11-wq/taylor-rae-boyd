import sys, numpy as np
from scipy import ndimage as ndi
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
sys.path.insert(0,T+'/fix16/defs/tools')
import deflib as dl
p=sys.argv[1]; x0,x1,st=int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); ys=range(int(sys.argv[5]),int(sys.argv[6]),int(sys.argv[7]))
a=dl.luma(dl.load_rgb(p).astype(float)); med=ndi.median_filter(a,int(sys.argv[8]) if len(sys.argv)>8 else 5)
for y in ys: print(y, ' '.join(f'{int(v):3d}' for v in med[y, x0:x1:st]))
print('x:  ', ' '.join(f'{x:3d}' for x in range(x0,x1,st)))
