import sys, numpy as np
from PIL import Image, ImageFilter
import cv2
def run(path, box, thr=28):
    im=Image.open(path).convert('RGB')
    c=im.crop(box)
    a=np.asarray(c).astype(float)
    L=a.mean(2)
    bg=np.asarray(c.convert('L').filter(ImageFilter.MedianFilter(9))).astype(float)
    r,g,b=a[...,0],a[...,1],a[...,2]
    dark=(bg-L>thr)&(r>g+8)&(L>40)  # reddish dark spots, not black ink
    n,lab,st,cen=cv2.connectedComponentsWithStats(dark.astype(np.uint8),connectivity=8)
    res=[]
    for i in range(1,n):
        x,y,w,h,s=st[i]
        if s<2 or s>80 or max(h,w)>12: continue
        sl=(slice(y,y+h),slice(x,x+w))
        m=lab[sl]==i
        col=a[sl][m]
        k=col.mean(1).argmin()
        res.append((sl[1].start+box[0]+w/2, sl[0].start+box[1]+h/2, s, col[k]))
    return res
if __name__=='__main__':
    path=sys.argv[1]; box=tuple(map(int,sys.argv[2].split(',')))
    res=run(path,box)
    print('count',len(res))
    xs=np.array([r[0] for r in res]); ys=np.array([r[1] for r in res]); ss=np.array([r[2] for r in res])
    print('x range',xs.min(),xs.max(),'y range',ys.min(),ys.max())
    print('size median',np.median(ss),'max',ss.max(), 'eqdiam med', 2*np.sqrt(np.median(ss)/np.pi), 'max', 2*np.sqrt(ss.max()/np.pi))
    cores=np.array([r[3] for r in res])
    print('core median', ['%02x'%int(v) for v in np.median(cores,0)], 'darkest', ['%02x'%int(v) for v in cores[cores.mean(1).argmin()]])
    # histogram by x bins
    bins=list(range(box[0],box[2]+1,15))
    h,_=np.histogram(xs,bins); print('x hist',list(zip(bins,h)))
    bins=list(range(box[1],box[3]+1,8))
    h,_=np.histogram(ys,bins); print('y hist',list(zip(bins,h)))
