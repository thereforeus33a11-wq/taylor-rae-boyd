import sys, numpy as np, cv2
from PIL import Image
f=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2:6]); out=sys.argv[6]; sc=float(sys.argv[7]) if len(sys.argv)>7 else 1
a=np.asarray(Image.open(f).convert('RGB')).astype(int)[y0:y1,x0:x1]
r,g,b=a[...,0],a[...,1],a[...,2]
pale=(r-g<=52)&(r-g>=22)&(r>=185)&(g-b>=15)&(g-b<=48)&(b<r)
o=a.copy().astype(np.uint8)
o[pale]=(0.4*o[pale]+0.6*np.array([0,200,255])).astype(np.uint8)
im=Image.fromarray(o); im=im.resize((int(im.width*sc),int(im.height*sc)),Image.NEAREST); im.save(out)
# width via distance transform
m=pale.astype(np.uint8)
m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
d=cv2.distanceTransform(m,cv2.DIST_L2,3)
np.save(out+'.npy',d)
