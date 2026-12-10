import numpy as np, sys
from PIL import Image
def L(p): a=np.array(Image.open(p).convert('RGB')).astype(np.float32); return a@np.array([.299,.587,.114],np.float32)
def width(im,x,y,axis,r=10):
    prof=im[y-r:y+r+1,x] if axis=='v' else im[y,x-r:x+r+1]
    i=int(np.argmin(prof)); lo=i; hi=i
    while lo>0 and prof[lo-1]<prof[lo]+40 and prof[lo-1]<165: lo-=1
    while hi<len(prof)-1 and prof[hi+1]<prof[hi]+40 and prof[hi+1]<165: hi+=1
    lref=prof[max(lo-2,0)]; rref=prof[min(hi+2,len(prof)-1)]
    cov=0
    for k in range(lo,hi+1):
        ref=lref if k<i else rref
        cov+=np.clip((ref-prof[k])/max(ref-14,1),0,1)
    return round(float(cov),2), int(prof[i])
if __name__=='__main__':
    ims=[L(p) for p in sys.argv[1:]]
    import json
    pts=json.loads(open('w/lw_pts.json').read())
    for name,x,y,ax in pts:
        print(name.ljust(22),x,y,ax,[width(im,x,y,ax) for im in ims])
