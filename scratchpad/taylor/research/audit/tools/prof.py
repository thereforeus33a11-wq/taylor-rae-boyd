import sys, numpy as np
from PIL import Image
def load(p): return np.asarray(Image.open(p).convert('RGB')).astype(int)
def cls(px):
    r,g,b=px
    if r<90 and g<90: return 'K'          # ink
    if abs(r-g)<12 and abs(g-b)<14: return 'B'  # grey bg / rim / white
    if b>r: return 'D'  # denim / rim blue
    gr=g/max(r,1)
    if r>200 and g>190 and gr>0.9: return 'H'  # hair/cream/white-ish
    if gr>=0.775: return 'P'
    if gr<0.775 and r>120: return 'T'
    return '?'
def runs(img,x0,y0,x1,y1):
    n=int(max(abs(x1-x0),abs(y1-y0)))+1
    xs=np.linspace(x0,x1,n).round().astype(int); ys=np.linspace(y0,y1,n).round().astype(int)
    out=[]; cur=None
    for x,y in zip(xs,ys):
        c=cls(img[y,x])
        if cur and cur[0]==c: cur[2]=(x,y); cur[3].append(img[y,x])
        else:
            if cur: out.append(cur)
            cur=[c,(x,y),(x,y),[img[y,x]]]
    out.append(cur)
    for c,a,b,pxs in out:
        m=np.median(np.array(pxs),axis=0).astype(int)
        L=max(abs(b[0]-a[0]),abs(b[1]-a[1]))+1
        print(f'  {c} {a}->{b} len {L} med #{m[0]:02X}{m[1]:02X}{m[2]:02X} {tuple(m)}')
if __name__=='__main__':
    img=load(sys.argv[1])
    for spec in sys.argv[2:]:
        x0,y0,x1,y1=map(int,spec.split(','))
        print(spec); runs(img,x0,y0,x1,y1)
