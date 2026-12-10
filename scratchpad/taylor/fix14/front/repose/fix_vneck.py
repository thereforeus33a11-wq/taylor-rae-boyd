import numpy as np, sys, cv2
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/tools')
from lib import nc_fill
def vneck_edge(B, box=(735,455,995,545), seed=(830,505)):
    """bare only: the V-neck tan patch's outer edge carried a bright salmon fringe (R up to 255, from an earlier
    re-step). Rebuild the edge as one crisp anti-aliased step from the patch's own tan to the surrounding pale skin;
    the patch shape is kept (only its edge is smoothed with a 1.2 px blur before re-thresholding)."""
    x0,y0,x1,y1=box
    H,W=B.shape[:2]
    sub=B[y0:y1,x0:x1].astype(np.float32)
    g=sub[...,1]; mx=sub.max(-1)
    ink=mx<120
    inkd=cv2.dilate(ink.astype(np.uint8),np.ones((5,5),np.uint8))>0
    T=(g<0xb4)&~ink
    n,lab=cv2.connectedComponents(T.astype(np.uint8),connectivity=4)
    T=lab==lab[seed[1]-y0,seed[0]-x0]
    T=cv2.morphologyEx(T.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))>0
    tb=cv2.GaussianBlur(T.astype(np.float32),(0,0),2.2)
    ss=4
    up=cv2.resize(tb,(tb.shape[1]*ss,tb.shape[0]*ss),interpolation=cv2.INTER_LINEAR)
    cov=(up>0.5).astype(np.float32).reshape(tb.shape[0],ss,tb.shape[1],ss).mean((1,3))
    Ti=cv2.erode(T.astype(np.uint8),np.ones((7,7),np.uint8))>0
    Po=~(cv2.dilate(T.astype(np.uint8),np.ones((7,7),np.uint8))>0)&~ink&(g>0xb4)
    band=(cv2.dilate(T.astype(np.uint8),np.ones((7,7),np.uint8))>0)&~Ti
    tan=nc_fill(sub,band|~Ti,valid=Ti,scales=(2,3.5,5,8))
    pale=nc_fill(sub,band|~Po,valid=Po,scales=(2,3.5,5,8))
    new=tan*cov[...,None]+pale*(1-cov[...,None])
    Y=np.arange(y0,y1)[:,None]+np.zeros((1,x1-x0))
    zone=band&~inkd&(Y>=468)
    out=B.copy(); s=out[y0:y1,x0:x1]; s[zone]=new[zone]; out[y0:y1,x0:x1]=s
    return out
