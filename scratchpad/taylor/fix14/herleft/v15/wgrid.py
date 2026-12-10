"""outline width grid: ink coverage per unit centre-line length, per cell, old vs new"""
from common import *
import sys
from scipy.ndimage import maximum_filter
def ridge(m):
    dt=cv2.distanceTransform(m.astype(np.uint8),cv2.DIST_L2,5)
    mx=maximum_filter(dt,3)
    return m&(dt>=mx-0.01)&(dt>0)
def grid(o,n,bx,cell=20,thr=0.85):
    x0,y0,x1,y1=bx
    out=[]
    for img in (o,n):
        L=lum(img)[y0:y1,x0:x1]
        a=np.clip((150-L)/120,0,1)
        r=ridge(L<100)
        out.append((a,r))
    (ao,ro),(an,rn)=out
    rows=[];flags=[]
    for gy in range(0,y1-y0,cell):
        row=[]
        for gx in range(0,x1-x0,cell):
            s=np.s_[gy:gy+cell,gx:gx+cell]
            lo=ro[s].sum(); ln=rn[s].sum()
            if lo<5 and ln<5: row.append('    .    '); continue
            wo=ao[s].sum()/max(lo,1); wn=an[s].sum()/max(ln,1)
            f=wn<thr*wo and lo>=5
            if f: flags.append((x0+gx,y0+gy,round(wo,1),round(wn,1)))
            row.append(f'{wo:3.1f}/{wn:3.1f}{"*" if f else " "}')
        rows.append(f'{y0+gy:5d} '+' '.join(row))
    return rows,flags
if __name__=='__main__':
    o=load(sys.argv[1]); n=load(sys.argv[2]); bx=[int(v) for v in sys.argv[3].split(',')]
    rows,flags=grid(o,n,bx,int(sys.argv[4]) if len(sys.argv)>4 else 20)
    print('\n'.join(rows)); print('flags',flags)
