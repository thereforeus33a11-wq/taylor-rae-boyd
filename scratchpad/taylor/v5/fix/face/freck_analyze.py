from PIL import Image; import numpy as np, cv2, sys
a=np.array(Image.open('../Q13.png').convert('RGB')).astype(np.float32)
x0,y0,x1,y1=725,265,915,340
sub=a[y0:y1,x0:x1].copy()
L=sub.mean(2)
R,G,B=sub[...,0],sub[...,1],sub[...,2]
# skin mask: reddish, not hair cream, not ink, not eye
skin=(G/np.maximum(R,1)<0.80)&(R>150)&(B<R-40)
# median of skin pixels in 9x9 window
def nanmed(img,mask,k=9):
    h,w=mask.shape; out=np.zeros_like(img); r=k//2
    for y in range(h):
        for x in range(w):
            ys=slice(max(0,y-r),y+r+1); xs=slice(max(0,x-r),x+r+1)
            mm=mask[ys,xs]
            if mm.sum()>=5: out[y,x]=np.median(img[ys,xs][mm],axis=0)
            else: out[y,x]=img[y,x]
    return out
med=nanmed(sub,skin&(L>150))
d=med.mean(2)-L
np.save('freck_sub.npy',sub); np.save('freck_med.npy',med); np.save('freck_skin.npy',skin)
core=(d>18)&skin
halo=(d>6)&(skin|(L>60))
print('core px',core.sum())
# print colours of strongest cores
idx=np.argwhere(core)
vals=sorted([(d[y,x],x+x0,y+y0,tuple(sub[y,x].astype(int))) for y,x in idx],reverse=True)
for v in vals[:15]: print('%.0f (%d,%d) #%02x%02x%02x'%(v[0],v[1],v[2],*v[3]))
print('median skin near bridge', med[300-y0,815-x0].astype(int), med[290-y0,820-x0].astype(int))
