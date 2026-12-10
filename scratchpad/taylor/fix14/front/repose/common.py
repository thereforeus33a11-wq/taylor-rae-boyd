import numpy as np, cv2, sys
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/repose')
from seg import ld
from sil import silhouette
from armwarp import line_side
def body_edges(img, y0=900, y1=1500):
    m=silhouette(img); H,W=m.shape
    L=np.zeros(H); Rr=np.zeros(H)
    for y in range(y0,y1):
        row=m[y]
        a=700
        while a>0 and row[a-1]: a-=1
        b=900
        while b<W-1 and row[b+1]: b+=1
        L[y]=a; Rr[y]=b
    return L,Rr
