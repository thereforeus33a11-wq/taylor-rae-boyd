import sys, numpy as np; from PIL import Image
def scan(path, ys, gap=lambda y: 798+52*(min(max(y,1210),2240)-1210)/1030):
    a=np.asarray(Image.open(path).convert('RGB')).astype(int)
    nb=np.abs(a-202).max(-1)>10
    res={}
    for y in ys:
        g=int(gap(y))
        l=np.where(nb[y,450:g])[0]; r=np.where(nb[y,g:1160])[0]
        # contiguous run nearest the gap for each side
        L=None;R=None
        if len(l):
            xs=l+450; e=xs.max(); s=e
            while s-1 in set(xs): s-=1
            # extend left through tiny gaps (rim near-bg) up to 4px
            st=set(xs); 
            while any((s-k) in st for k in range(1,5)): s=max(k for k in [s-k for k in range(1,5)] if k in st) if False else min([s-k for k in range(1,5) if (s-k) in st])
            L=(s,e)
        if len(r):
            xs=r+g; s=xs.min(); e=s; st=set(xs)
            while any((e+k) in st for k in range(1,5)): e=max([e+k for k in range(1,5) if (e+k) in st])
            R=(s,e)
        res[y]=(L,R)
    return res
if __name__=='__main__':
    r=scan(sys.argv[1], range(1210,2520,30))
    for y,(L,R) in r.items():
        lc=(L[0]+L[1])/2 if L else None; rc=(R[0]+R[1])/2 if R else None
        print(y,L,R,'cL',lc,'cR',rc, 'mirrorL->R', 2*803-lc if lc else None, 'need dx', (2*803-lc-rc) if (lc and rc) else None)
