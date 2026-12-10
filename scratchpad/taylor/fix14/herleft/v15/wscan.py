"""sample outline points (ridge of L<60) in a box, compare perpendicular widths old vs new"""
from common import *
from pwidth import width_at
from wgrid import ridge
import sys
def scan(o,n,bx,step=5,ratio=0.82):
    x0,y0,x1,y1=bx
    Ln=lum(n)
    r=ridge(Ln<60); r[:y0]=0; r[y1:]=0; r[:,:x0]=0; r[:,x1:]=0
    ys,xs=np.nonzero(r)
    taken=[]; res=[]
    for x,y in zip(xs,ys):
        if any(abs(x-a)+abs(y-b)<step for a,b in taken): continue
        taken.append((x,y))
        try:
            wn=width_at(n,x,y); wo=width_at(o,x,y)
        except Exception: continue
        res.append((x,y,wo[0],wn[0]))
    return res
if __name__=='__main__':
    o=load(sys.argv[1]); n=load(sys.argv[2]); bx=[int(v) for v in sys.argv[3].split(',')]
    res=scan(o,n,bx)
    bad=[q for q in res if q[3]<0.82*q[2] and q[2]>1.2]
    print(len(res),'pts',len(bad),'thinner')
    for q in bad: print(q)
