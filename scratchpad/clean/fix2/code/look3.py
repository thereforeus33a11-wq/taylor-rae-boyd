import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean/fix2/code')
from common import *
# usage: look3.py new2x box(1x) z out [stretch]
p=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2:6]); z=int(sys.argv[6]); out=sys.argv[7]
st=float(sys.argv[8]) if len(sys.argv)>8 else None
f=cv2.imread(FIN.format('E2_MB')); m=cv2.imread(M2.format('E2_MB')); n=cv2.imread(p)
a=cv2.resize(f[y0:y1,x0:x1],None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC)
ims=[a,m[2*y0:2*y1,2*x0:2*x1],n[2*y0:2*y1,2*x0:2*x1]]
ims=[cv2.resize(i,None,fx=z/2,fy=z/2,interpolation=cv2.INTER_NEAREST) for i in ims]
if st:
    ims=[np.clip((i.astype(np.float32)-st)*(255/(255-st)) if st>0 else i.astype(np.float32)*(-st),0,255).astype(np.uint8) for i in ims]
sep=np.full((ims[0].shape[0],4,3),(255,0,255),np.uint8)
cv2.imwrite(out,np.hstack([ims[0],sep,ims[1],sep,ims[2]]))
