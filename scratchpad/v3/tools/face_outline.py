# Face skin component and per-row jaw edges on the front view.
import sys, json, numpy as np
from PIL import Image
from scipy import ndimage as ndi
src=sys.argv[1]; out=sys.argv[2]
a=np.array(Image.open(src).convert('RGB')).astype(int)
R,G,B=a[...,0],a[...,1],a[...,2]
skin=(R>150)&(R-G>12)&(R-B>10)&(R-G<95)&(R-B<110)
box=np.zeros_like(skin); box[300:506,700:975]=True
m=skin&box
m=ndi.binary_closing(m,iterations=2)
lab,n=ndi.label(m)
k=np.bincount(lab[400:480,780:880].ravel()[lab[400:480,780:880].ravel()>0]).argmax(); face=lab==k
face=ndi.binary_fill_holes(face)
rows={}
for y in range(330,506):
    xs=np.nonzero(face[y])[0]
    if len(xs): rows[y]=(int(xs.min()),int(xs.max()))
ys=np.nonzero(face.any(1))[0]
Image.fromarray((face*255).astype(np.uint8)).crop((640,280,1040,560)).save(out+'_face.png')
json.dump({'rows':rows,'ymin':int(ys.min()),'ymax':int(ys.max())},open(out+'_face.json','w'))
print('ymin',ys.min(),'ymax',ys.max())
for y in range(380,506,8):
    if y in rows: l,r=rows[y]; print(y,l,r,'w',r-l,'mid',(l+r)/2)
