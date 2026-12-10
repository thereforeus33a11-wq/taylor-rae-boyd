import numpy as np, sys, cv2
from PIL import Image
# local-contrast enhance: subtract heavy blur, amplify
src,out=sys.argv[1],sys.argv[2]; x0,y0,x1,y1,sc=map(int,sys.argv[3:8])
a=np.array(Image.open(src).convert('RGB')).astype(np.float32)[y0:y1,x0:x1]
bl=cv2.GaussianBlur(a,(0,0),6)
hp=(a-bl)*6+128
hp=np.clip(hp,0,255).astype(np.uint8)
im=Image.fromarray(hp).resize(((x1-x0)*sc,(y1-y0)*sc),Image.NEAREST)
im.save(out)
