import sys, numpy as np, cv2, json
from PIL import Image
def load(p): return np.asarray(Image.open(p).convert('RGB')).astype(np.float32)
def classes(img):
    r,g,b=img[...,0],img[...,1],img[...,2]
    gr=g/np.maximum(r,1); br=b/np.maximum(r,1)
    skin=(r>110)&(r>b+25)&(r>=g)&~((r>200)&(g>185)&(gr>0.89))
    pale=skin&(gr>=0.775)
    tan=skin&(gr<0.775)
    return skin,pale,tan
def thickness(mask):
    n,lab,st,_=cv2.connectedComponentsWithStats(mask.astype(np.uint8),8)
    out=[]
    for i in range(1,n):
        a=st[i,cv2.CC_STAT_AREA]
        if a<300: continue
        m=(lab==i).astype(np.uint8)
        dt=cv2.distanceTransform(m,cv2.DIST_L2,3)
        sk=cv2.ximgproc.thinning(m*255) if hasattr(cv2,'ximgproc') else None
        if sk is not None:
            vals=2*dt[sk>0]
        else:
            # local maxima of dt as ridge
            dil=cv2.dilate(dt,np.ones((3,3)))
            vals=2*dt[(dt>=dil-1e-3)&(dt>1)]
        x,y,w,h=st[i,:4]
        out.append(dict(bbox=[int(x),int(y),int(w),int(h)],area=int(a),thick_med=float(np.median(vals)),thick_p10=float(np.percentile(vals,10)),thick_p90=float(np.percentile(vals,90))))
    return out
if __name__=='__main__':
    c=load(sys.argv[1]); b=load(sys.argv[2])
    sc,pc,tc=classes(c); sb,pb,tb=classes(b)
    # visible pale band in clothed image
    band=pc.copy()
    band=cv2.morphologyEx(band.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    res=thickness(band)
    for r in sorted(res,key=lambda d:d['bbox'][1]): print(r)
    out=np.zeros(c.shape,np.uint8)+40
    out[tb]=(200,120,90); out[pb]=(250,220,190); out[band>0]=(60,200,255)
    Image.fromarray(out).resize((c.shape[1]//2,c.shape[0]//2)).save(sys.argv[3])
