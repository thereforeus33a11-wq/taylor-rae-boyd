import sys, glob, json, numpy as np, cv2
from PIL import Image
U='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
src=sys.argv[1]; box=tuple(map(int,sys.argv[2:6])); jf=sys.argv[6]; thr=0.235
bins=[(-400,-60),(-60,-20),(-20,0),(0,20),(20,40),(40,60),(60,80),(80,120),(120,400)]
x0,y0,x1,y1=box
pil=Image.open(glob.glob(U+src+'*')[0]).convert('RGB').crop(box)
bg=cv2.medianBlur(np.asarray(pil),25).astype(np.float32)
r,g,b=bg[...,0],bg[...,1],bg[...,2]; L=0.2126*r+0.7152*g+0.0722*b
skin=(r>g+15)&(g>b+10)&(L>110)&(r>160)
red=(r-g)/np.maximum(r,1)
pale=cv2.morphologyEx((skin&(red<thr)).astype(np.uint8),cv2.MORPH_OPEN,np.ones((15,15),np.uint8))
tan=cv2.morphologyEx((skin&(red>=thr)).astype(np.uint8),cv2.MORPH_OPEN,np.ones((15,15),np.uint8))
dp=cv2.distanceTransform(1-pale,cv2.DIST_L2,5); dt=cv2.distanceTransform(1-tan,cv2.DIST_L2,5)
sdmap=np.where(pale>0,-dt,dp); valid=((pale>0)|(tan>0))&cv2.erode(skin.astype(np.uint8),np.ones((7,7),np.uint8)).astype(bool)
D=json.load(open(jf)); sd=np.array([d['sd'] for d in D]); ar=np.array([d['area'] for d in D])
print(src,box)
for a,bb in bins:
    m=(sdmap>=a)&(sdmap<bb)&valid; area=m.sum(); sel=(sd>=a)&(sd<bb)
    if area<800: continue
    print(f"  [{a},{bb}) area {area:7d}  dots {sel.sum():4d}  per50x50 {sel.sum()/area*2500:5.2f}  coverage {ar[sel].sum()/area*100:5.2f}%  mean dot area {ar[sel].mean() if sel.sum() else 0:5.1f}")
