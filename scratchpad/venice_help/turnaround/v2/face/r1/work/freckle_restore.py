import sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter
# freckle_restore.py low_src(full) detail_src(full) out(full) : out = G(low) + (detail - G(detail)) in cheek/nose region
lo, de, dst = sys.argv[1:4]
X0,Y0,X1,Y1=690,360,1000,480
A=np.asarray(Image.open(lo).convert('RGB'),dtype=np.float32); D=np.asarray(Image.open(de).convert('RGB'),dtype=np.float32)
a=A[Y0:Y1,X0:X1]; d=D[Y0:Y1,X0:X1]; s=3.0
G=lambda z: np.stack([gaussian_filter(z[...,c],s) for c in range(3)],-1)
mix=G(a)+(d-G(d))
m=Image.new('L',(X1-X0,Y1-Y0),0); dr=ImageDraw.Draw(m)
dr.ellipse((35,15,165,110),fill=255); dr.ellipse((165,10,300,105),fill=255); dr.ellipse((115,5,195,75),fill=255)
m=np.asarray(m.filter(ImageFilter.GaussianBlur(10)),dtype=np.float32)[...,None]/255.0
A[Y0:Y1,X0:X1]=a*(1-m)+mix*m
Image.fromarray(np.clip(A,0,255).astype(np.uint8)).save(dst)
