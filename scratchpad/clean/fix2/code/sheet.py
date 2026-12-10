import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean/fix2/code')
from common import *
def sheet(paths, box, z, out, scales=None, stretch=None):
    x0,y0,x1,y1=box; parts=[]
    for i,p in enumerate(paths):
        im=cv2.imread(p) if isinstance(p,str) else p
        s=(scales[i] if scales else 1)
        c=im[y0*s:y1*s,x0*s:x1*s]
        c=cv2.resize(c,((x1-x0)*z,(y1-y0)*z),interpolation=cv2.INTER_NEAREST if z>=s else cv2.INTER_AREA)
        if stretch: c=np.clip((c.astype(np.float32)-stretch[0])*stretch[1],0,255).astype(np.uint8)
        parts.append(c); parts.append(np.full((c.shape[0],4,3),(255,0,255),np.uint8))
    cv2.imwrite(out,np.hstack(parts[:-1]))
if __name__=='__main__':
    a=sys.argv; n=int(a[1]); paths=a[2:2+n]; box=list(map(int,a[2+n:6+n])); z=int(a[6+n]); out=a[7+n]
    sc=list(map(int,a[8+n].split(','))) if len(a)>8+n else None
    sheet(paths,box,z,out,sc)
