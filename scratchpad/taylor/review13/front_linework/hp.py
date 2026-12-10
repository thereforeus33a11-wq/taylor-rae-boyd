import sys, numpy as np, cv2
from PIL import Image
src,out=sys.argv[1],sys.argv[2]; x0,y0,x1,y1=map(int,sys.argv[3:7]); sc=int(sys.argv[7]); g=float(sys.argv[8]) if len(sys.argv)>8 else 8
a=np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
L=a.mean(2)
bl=cv2.GaussianBlur(L,(0,0),3)
hp=np.clip((L-bl)*g+128,0,255).astype(np.uint8)[y0:y1,x0:x1]
im=Image.fromarray(hp).resize(((x1-x0)*sc,(y1-y0)*sc),Image.NEAREST)
im.save(out)
