import sys, numpy as np
from PIL import Image, ImageFilter, ImageDraw
from scipy.ndimage import gaussian_filter
# deblush.py in_full out_full strength
src, dst, k = sys.argv[1], sys.argv[2], float(sys.argv[3])
im=Image.open(src).convert('RGB'); X0,Y0,X1,Y1=680,330,1010,520
A=np.asarray(im.crop((X0,Y0,X1,Y1)),dtype=np.float32)
L=A.mean(2); R,G,B=A[...,0],A[...,1],A[...,2]
# skin weight: light, pinkish pixels (excludes lines, freckle cores, liner, hair-black, metal glints roughly)
w=((L>150)&(R>G+12)&(R<252)).astype(np.float32)
sig=7.0
num=np.stack([gaussian_filter(A[...,c]*w,sig) for c in range(3)],-1); den=gaussian_filter(w,sig)[...,None]+1e-3
low=num/den
base=np.array([228,191,184],np.float32)   # canon forehead/chest skin ~#E4BFB8
D=low-base  # blush = how far the smoothed skin is from base (mostly redder/darker)
# region mask: cheeks + nose bridge band, soft
m=Image.new('L',(X1-X0,Y1-Y0),0); d=ImageDraw.Draw(m)
d.ellipse((40,20,170,150),fill=255)   # his right cheek (image-left)
d.ellipse((160,20,300,150),fill=255)  # his left cheek
d.ellipse((120,10,200,90),fill=255)   # nose bridge
m=np.asarray(m.filter(ImageFilter.GaussianBlur(14)),dtype=np.float32)/255.0
dark=gaussian_filter((L<120).astype(np.float32),1.5)  # protect lines/freckle cores a bit less shift
M=(m*den[...,0].clip(0,1))[...,None]
out=A - k*D*M
outI=Image.fromarray(np.clip(out,0,255).astype(np.uint8))
full=im.copy(); full.paste(outI,(X0,Y0)); full.save(dst)
