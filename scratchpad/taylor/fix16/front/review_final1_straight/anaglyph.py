import numpy as np, sys
from PIL import Image, ImageDraw
src,out,ax=sys.argv[1],sys.argv[2],float(sys.argv[3])
x0,y0,x1,y1=map(int,sys.argv[4:8]); sc=int(sys.argv[9]) if len(sys.argv)>9 else 3
im=np.asarray(Image.open(src).convert('RGB')).astype(float)
L=im@[0.299,0.587,0.114]
# mirrored image about ax: x' = 2*ax - x  (use subpixel via interpolation)
H,W=L.shape
xs=np.arange(W); xm=2*ax-xs
xi=np.floor(xm).astype(int); f=xm-xi
xi=np.clip(xi,0,W-2)
M=L[:,xi]*(1-f)+L[:,xi+1]*f
c=np.stack([L,M,M],-1)[y0:y1,x0:x1]
img=Image.fromarray(np.clip(c,0,255).astype(np.uint8)).resize(((x1-x0)*sc,(y1-y0)*sc),Image.NEAREST)
d=ImageDraw.Draw(img)
X=(ax-x0)*sc; d.line([(X,0),(X,img.height)],fill=(255,255,0))
for y in range((y0//20+1)*20,y1,20):
    Y=(y-y0)*sc; d.line([(0,Y),(8,Y)],fill=(0,0,255)); d.text((10,Y-5),str(y),fill=(0,0,255))
for x in range((x0//20+1)*20,x1,20):
    X=(x-x0)*sc; d.line([(X,0),(X,8)],fill=(0,0,255)); d.text((X+2,10),str(x),fill=(0,0,255))
img.save(out)
