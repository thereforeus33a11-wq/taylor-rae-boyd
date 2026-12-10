import sys, glob, numpy as np
from PIL import Image, ImageFilter
U='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
src=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2:6]); med=int(sys.argv[6]); thr=float(sys.argv[7]); out=sys.argv[8]
im=Image.open(glob.glob(U+src+'*')[0]).convert('RGB').crop((x0,y0,x1,y1))
m=np.asarray(im.filter(ImageFilter.MedianFilter(med))).astype(float)
r,g,b=m[...,0],m[...,1],m[...,2]
L=0.2126*r+0.7152*g+0.0722*b
skin=(r>g+15)&(g>b+10)&(L>90)&(r>150)
# chroma ratio: (r-g)/r  -- pale has lower redness
red=(r-g)/np.maximum(r,1)
pale=skin&(red<thr)
vis=np.asarray(im).copy()
vis[pale]=(vis[pale]*0.4+np.array([0,255,0])*0.6).astype(np.uint8)
vis[skin&~pale]=(vis[skin&~pale]*0.6+np.array([255,0,0])*0.4).astype(np.uint8)
Image.fromarray(vis).save('crops/'+out)
np.save('crops/'+out.replace('.png','_red.npy'),red)
print('red stats pale-candidates', np.percentile(red[skin],[5,25,50,75,95]))
