import numpy as np, cv2, sys
from PIL import Image
def lum(a): return 0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2]
def detect(rgb, mask=None, minc=8):
    L=lum(rgb.astype(float))
    bg=cv2.medianBlur(L.astype(np.uint8),9).astype(float)
    d=bg-L
    loc=(d==cv2.dilate(d,np.ones((3,3))))&(d>minc)
    if mask is not None: loc&=mask
    ys,xs=np.nonzero(loc)
    return ys,xs,d[ys,xs]
if __name__=='__main__':
    f=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2:6]); s=float(sys.argv[6]) if len(sys.argv)>6 else 1
    im=Image.open(f).convert('RGB')
    if s!=1: im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
    a=np.array(im)[y0:y1,x0:x1]
    ys,xs,c=detect(a)
    area=(x1-x0)*(y1-y0)/2500
    print(f.split('/')[-1],'n',len(c),'per50x50 %.1f'%(len(c)/area),'contrast med %.1f p90 %.1f'%(np.median(c),np.percentile(c,90)) if len(c) else '')
    # color of darkest dots
    if len(c):
        idx=np.argsort(-c)[:max(1,len(c)//5)]
        print(' darkest20%% rgb', a[ys[idx],xs[idx]].mean(0).round())
