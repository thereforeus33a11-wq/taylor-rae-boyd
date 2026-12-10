import sys, numpy as np
from PIL import Image, ImageFilter, ImageDraw
img=Image.open(sys.argv[1]).convert('RGB'); im=np.array(img).astype(float)
k=int(sys.argv[2]); thr=float(sys.argv[3]); face=float(sys.argv[4]); out=sys.argv[5]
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
vis=img.copy(); d=ImageDraw.Draw(vis)
for spec in sys.argv[6:]:
    name, box = spec.split('=')
    x0,y0,x1,y1 = map(int, box.split(','))
    crop=img.crop((x0-k,y0-k,x1+k,y1+k)).convert('L')
    bg=np.array(crop.filter(ImageFilter.MedianFilter(k|1))).astype(float)[k:-k,k:-k]
    L=np.array(crop).astype(float)[k:-k,k:-k]; C=im[y0:y1,x0:x1]
    mask=(bg-L)>thr
    lab,n=label(mask); cores=[]; ds=[]
    for i in range(1,n+1):
        ys,xs=np.where(lab==i)
        h=ys.max()-ys.min()+1; w=xs.max()-xs.min()+1
        if len(ys)>(face*0.02)**2*3 or max(h,w)/max(1,min(h,w))>2.2: continue
        j=np.argmin(L[ys,xs]); cores.append(C[ys[j],xs[j]]); ds.append(2*np.sqrt(len(ys)/np.pi))
        cx,cy=x0+xs.mean(),y0+ys.mean(); d.ellipse([cx-3,cy-3,cx+3,cy+3],outline=(0,255,0))
    cores=np.array(cores); A=(x1-x0)*(y1-y0)/face**2
    print(f"{name}: dots={len(cores)} per(face-width^2)={len(cores)/A:.0f}  diam median={np.median(ds):.1f}px = {100*np.median(ds)/face:.2f}pct face width, p90={100*np.percentile(ds,90)/face:.2f}pct  core " + "#%02X%02X%02X"%tuple(np.median(cores,0).astype(int)))
vis.save(out)
