import sys, numpy as np
from PIL import Image, ImageFilter
img=Image.open(sys.argv[1]).convert('RGB')
im=np.array(img).astype(float)
k=int(sys.argv[2]); thr=float(sys.argv[3])
def label(mask):
    H,W=mask.shape; lab=np.zeros((H,W),int); n=0
    for y in range(H):
        for x in range(W):
            if mask[y,x] and not lab[y,x]:
                n+=1; st=[(y,x)]; lab[y,x]=n
                while st:
                    cy,cx=st.pop()
                    for dy in (-1,0,1):
                        for dx in (-1,0,1):
                            ny,nx=cy+dy,cx+dx
                            if 0<=ny<H and 0<=nx<W and mask[ny,nx] and not lab[ny,nx]:
                                lab[ny,nx]=n; st.append((ny,nx))
    return lab,n
for spec in sys.argv[4:]:
    name, box = spec.split('=')
    x0,y0,x1,y1 = map(int, box.split(','))
    crop=img.crop((x0-k,y0-k,x1+k,y1+k)).convert('L')
    bg=np.array(crop.filter(ImageFilter.MedianFilter(k|1))).astype(float)[k:-k,k:-k]
    L=np.array(crop).astype(float)[k:-k,k:-k]; C=im[y0:y1,x0:x1]
    mask=(bg-L)>thr
    lab,n=label(mask)
    cores=[]; ds=[]
    for i in range(1,n+1):
        ys,xs=np.where(lab==i)
        if len(ys)>80: continue
        j=np.argmin(L[ys,xs]); cores.append(C[ys[j],xs[j]]); ds.append(2*np.sqrt(len(ys)/np.pi))
    cores=np.array(cores); A=(x1-x0)*(y1-y0)
    print(f"{name} box({x0},{y0},{x1},{y1}) blobs={len(cores)} per1000px2={1000*len(cores)/A:.2f} diam_px median={np.median(ds):.1f} p10-p90={np.percentile(ds,10):.1f}-{np.percentile(ds,90):.1f}")
    cl=cores@np.array([.299,.587,.114])
    print('   core median #%02X%02X%02X'%tuple(np.median(cores,0).astype(int)), ' darkest25pct #%02X%02X%02X'%tuple(np.median(cores[cl<=np.percentile(cl,25)],0).astype(int)), ' surround #%02X%02X%02X'%tuple(np.median(C[~mask],0).astype(int)))
