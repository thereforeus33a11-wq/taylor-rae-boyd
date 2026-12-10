import numpy as np, sys, cv2
from PIL import Image
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/repose')
from sil import silhouette, ld
from measure import runs
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/'
FC,FS=10,2415
def legcentre(m,ys):
    cs=[]
    for y in ys:
        r=[(s,e) for s,e in runs(m[y]) if e-s>40]
        if len(r)>=2:
            # two legs: take the two largest middle runs
            r=sorted(r,key=lambda t:-(t[1]-t[0]))[:2]; r=sorted(r)
            cs.append((r[0][0]+r[1][1])/2)
    return np.median(cs)
def align(src_c, src_b, mirror, out_c, out_b):
    a=ld(src_c); b=ld(src_b)
    if mirror: a=a[:,::-1].copy(); b=b[:,::-1].copy()
    m=silhouette(a); ys,xs=np.nonzero(m); crown,sole=ys.min(),ys.max()
    s=(FS-FC)/(sole-crown)
    # leg centre in src at heights matching front y 1500..2200
    fy=np.arange(1500,2200,50); sy=((fy-FC)/s+crown).astype(int)
    cx=legcentre(m,sy)
    if not np.isfinite(cx):
        cx=np.median([ (np.nonzero(m[y])[0].min()+np.nonzero(m[y])[0].max())/2 for y in sy])
    fm=silhouette(ld(T+'fix14/front/clothed_v14a.png')); fcx=legcentre(fm,fy)
    M=np.array([[s,0,fcx-s*cx],[0,s,FC-s*crown]],np.float32)
    for img,o in ((a,out_c),(b,out_b)):
        w=cv2.warpAffine(img,M,(1696,2528),flags=cv2.INTER_AREA if s<1 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        Image.fromarray(np.clip(w,0,255).astype(np.uint8)).save(o)
    print(src_c, 'scale',s,'legcentre',cx,'->',fcx)
align(T+'fix13/herleft/clothed_v13.png',T+'fix13/herleft/bare_v13.png',False,'in/herleft_c.png','in/herleft_b.png')
