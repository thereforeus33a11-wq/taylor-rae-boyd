import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean/fix2/code')
from common import *
f=cv2.imread(FIN.format('E2_MB')); m2=cv2.imread(M2.format('E2_MB'))
def pair(box,z,out,br=None):
    x0,y0,x1,y1=box
    a=cv2.resize(f[y0:y1,x0:x1],None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC); b=m2[2*y0:2*y1,2*x0:2*x1]
    a=cv2.resize(a,None,fx=z,fy=z,interpolation=cv2.INTER_NEAREST); b=cv2.resize(b,None,fx=z,fy=z,interpolation=cv2.INTER_NEAREST)
    im=np.hstack([a,np.full((a.shape[0],4,3),(255,0,255),np.uint8),b])
    if br: im=np.clip(im.astype(np.float32)*br,0,255).astype(np.uint8)
    cv2.imwrite(out,im)
pair((895,1168,1000,1265),3,'../look/cur_buckle.png',br=2.5)
