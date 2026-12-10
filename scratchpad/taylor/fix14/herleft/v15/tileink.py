"""per-tile ink check: dark mass (L<110) new/old per tile; flags tiles where ink got lighter"""
from common import *
import sys
def tiles(old,new,t=48,thr=0.9,minmass=300):
    Lo=lum(old); Ln=lum(new)
    do=np.clip(110-Lo,0,None); dn=np.clip(110-Ln,0,None)
    out=[]
    for y in range(0,old.shape[0],t):
        for x in range(0,old.shape[1],t):
            a=do[y:y+t,x:x+t].sum(); b=dn[y:y+t,x:x+t].sum()
            if a>minmass and b<thr*a: out.append((x,y,int(a),int(b),round(b/a,2)))
    return out
if __name__=='__main__':
    r=tiles(load(sys.argv[1]),load(sys.argv[2]))
    print(len(r),'tiles lighter'); [print(q) for q in r]
