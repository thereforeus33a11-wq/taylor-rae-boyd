import sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter
# blush_ratio.py heavy_ref light_ref target out : target *= G(light)/G(heavy) in cheek region (skin-weighted blur)
hv, lt, tg, dst = sys.argv[1:5]
X0,Y0,X1,Y1=680,330,1010,500
def arr(f): return np.asarray(Image.open(f).convert('RGB'),dtype=np.float32)[Y0:Y1,X0:X1]
H,Lt=arr(hv),arr(lt); full=np.asarray(Image.open(tg).convert('RGB'),dtype=np.float32).copy(); T=full[Y0:Y1,X0:X1]
w=((H.mean(2)>140)&(Lt.mean(2)>140)).astype(np.float32); s=6.0
def G(z): return np.stack([gaussian_filter(z[...,c]*w,s) for c in range(3)],-1)/(gaussian_filter(w,s)[...,None]+1e-3)
R=np.clip(G(Lt)/np.maximum(G(H),1),0.9,1.35)
m=Image.new('L',(X1-X0,Y1-Y0),0); dr=ImageDraw.Draw(m)
dr.ellipse((45,35,175,140),fill=255); dr.ellipse((175,30,310,135),fill=255); dr.ellipse((125,25,205,105),fill=255)
m=np.asarray(m.filter(ImageFilter.GaussianBlur(10)),dtype=np.float32)[...,None]/255.0
full[Y0:Y1,X0:X1]=T*(1-m)+np.clip(T*R,0,255)*m
Image.fromarray(np.clip(full,0,255).astype(np.uint8)).save(dst)
print('R mean in mask', [round(float((R[...,c]*m[...,0]).sum()/m.sum()),3) for c in range(3)])
