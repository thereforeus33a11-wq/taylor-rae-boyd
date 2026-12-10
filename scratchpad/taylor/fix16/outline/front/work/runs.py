import sys, numpy as np
from PIL import Image
SCR="/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor"
k=sys.argv[1]; x0,x1=int(sys.argv[2]),int(sys.argv[3]); ys=[int(v) for v in sys.argv[4].split(',')]
src=sys.argv[5] if len(sys.argv)>5 else SCR+f"/fix14/front/{k}_v14.png"
im=np.asarray(Image.open(src).convert('RGB')).astype(float)
L=im@[0.2126,0.7152,0.0722]
for y in ys:
    r=L[y,x0:x1]<100
    idx=np.nonzero(r)[0]
    runs=np.split(idx,np.nonzero(np.diff(idx)>1)[0]+1) if len(idx) else []
    print(y, [(int(a[0]+x0),int(a[-1]+x0)) for a in runs])
