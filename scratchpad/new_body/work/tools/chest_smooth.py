import sys, numpy as np, cv2
sys.path.insert(0,sys.argv[0].rsplit('/',1)[0])
from fig import *
a=np.asarray(Image.open(sys.argv[1]).convert('RGB'))
poly=np.array([(650,600),(1020,600),(1035,700),(1030,790),(995,830),(680,830),(640,790),(632,700)],np.int32)
R=np.zeros(a.shape[:2],np.uint8); cv2.fillPoly(R,[poly],1)
dark=(a.mean(2)<80)
m=cv2.GaussianBlur((R.astype(bool)&dark).astype(np.float32),(0,0),3)
sm=cv2.medianBlur(a,7)
out=a*(1-m[...,None])+sm*m[...,None]
Image.fromarray(np.clip(out,0,255).round().astype(np.uint8)).save(sys.argv[2])
