import numpy as np, sys
from PIL import Image
def load(p): return np.asarray(Image.open(p).convert('RGB')).astype(float)
def classify(a):
    r,g,b=a[...,0],a[...,1],a[...,2]
    gr=g/np.maximum(r,1)
    skin=(r>150)&(r>g)&(g>b)&(r-b>40)
    pale=skin&(gr>0.775)
    tan=skin&(gr<0.745)
    return pale,tan
def sole(a):
    # background ~ grey: r~g~b
    r,g,b=a[...,0],a[...,1],a[...,2]
    fg=(np.abs(r-g)>12)|(r<120)
    rows=np.where(fg[:, :].sum(1)>3)[0]
    return rows.max()
def col_trans(a,x,y0,y1):
    pale,tan=classify(a)
    out=[]
    prev=None
    for y in range(y0,y1):
        s='P' if pale[y,x] else ('T' if tan[y,x] else '.')
        if s!='.' and s!=prev:
            out.append((y,s)); prev=s
    return out
if __name__=='__main__':
    p=sys.argv[1]; a=load(p)
    print('sole',sole(a))
    for x in map(int,sys.argv[2].split(',')):
        print(x,col_trans(a,x,int(sys.argv[3]),int(sys.argv[4])))
