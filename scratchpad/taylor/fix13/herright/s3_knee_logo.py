import sys; sys.path.insert(0,'tools')
from lib import *
from reg import ecc
C=load('w/C0b.png')
def regcrop(genf, box, scale_in=(1080,1440), excl=None):
    x0,y0,x1,y1=box; ref=C[y0:y1,x0:x1]; w,h=x1-x0,y1-y0
    g=np.array(Image.open(genf).convert('RGB').resize(scale_in,Image.LANCZOS)).astype(np.float32)
    ref_up=cv2.resize(ref,scale_in,interpolation=cv2.INTER_CUBIC)
    m=np.ones(ref_up.shape[:2],np.uint8)
    if excl is not None:
        ex=cv2.resize(excl.astype(np.uint8),scale_in,interpolation=cv2.INTER_NEAREST); m[ex>0]=0
    out,M,cc=ecc(ref_up,g,'affine',mask=m)
    return cv2.resize(out,(w,h),interpolation=cv2.INTER_AREA),cc
# ---- knee: band-aid mask ----
kb=(755,1520,980,1820); x0,y0,x1,y1=kb
sub=C[y0:y1,x0:x1]; R,G,B=sub[...,0],sub[...,1],sub[...,2]
# band-aid colours: beige low saturation (R-B small) + its brown outline; select by region polygon
P=poly([(812,1640),(842,1618),(866,1622),(912,1680),(912,1715),(888,1722),(840,1690),(812,1662)])[y0:y1,x0:x1]>0.5
sk=skinness(sub)
ba=P&(((R-B)<70)|(lum(sub)<120))
ba=cv2.morphologyEx(ba.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
ff=ba.copy(); mm=np.zeros((ba.shape[0]+2,ba.shape[1]+2),np.uint8); cv2.floodFill(ff,mm,(0,0),1); ba=(ba>0)|(ff==0)
ba=cv2.dilate(ba.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9))).astype(bool)
best=None
for f in ['gen/knee/knee__nano-banana-pro-edit__1.png','gen/knee/knee__seedream-v5-5-edit__0.png','gen/knee/knee__nano-banana-pro-edit__0.png','gen/knee/knee__seedream-v5-5-edit__1.png']:
    o,cc=regcrop(f,kb,excl=ba)
    print(f,'cc',round(cc,4))
    nm=f.split('__')[1]+f[-5]
    a=cv2.GaussianBlur(ba.astype(np.float32),(0,0),2.0); a=np.maximum(a,cv2.erode(ba.astype(np.uint8),np.ones((5,5),np.uint8)).astype(np.float32))
    comp=sub*(1-a[...,None])+o*a[...,None]
    save(comp,'w/knee_%s.png'%nm)
np.save('w/knee_mask.npy',ba)
# ---- logo ----
lb=(780,470,1020,790); x0,y0,x1,y1=lb
sub=C[y0:y1,x0:x1]; R,G,B=sub[...,0],sub[...,1],sub[...,2]
P=poly([(900,538),(984,538),(988,596),(900,596)])[y0:y1,x0:x1]>0.5
red=P&((R-G)>45)&((R-B)>45)
red=cv2.dilate(red.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7))).astype(bool)&P
for f in ['gen/logo/logo__seedream-v5-5-edit__0.png','gen/logo/logo__seedream-v5-5-edit__1.png']:
    o,cc=regcrop(f,lb,excl=red); print(f,'cc',round(cc,4))
    a=cv2.GaussianBlur(red.astype(np.float32),(0,0),1.5); a=np.maximum(a,red.astype(np.float32)*0.0+cv2.erode(red.astype(np.uint8),np.ones((3,3),np.uint8)))
    comp=sub*(1-a[...,None])+o*a[...,None]
    save(comp,'w/logo_%s.png'%f[-5])
np.save('w/logo_mask.npy',red)
