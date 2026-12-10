import sys, numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as nd
src='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/mouth/options/M1/front.png'
im=Image.open(src).convert('RGB'); A=np.array(im).astype(float)
k=float(sys.argv[1]) if len(sys.argv)>1 else 0.65
S=np.array(im.filter(ImageFilter.MedianFilter(9))).astype(float)
S=nd.gaussian_filter(S,(3,3,0))
T=np.array([0xE3,0xBA,0xB4],float)
H,W=A.shape[:2]; yy,xx=np.mgrid[0:H,0:W]
# bridge zone: soft ellipse
cx,cy,rx,ry=838,402,30,17
d=np.sqrt(((xx-cx)/rx)**2+((yy-cy)/ry)**2)
zone=np.clip((1.7-d)/0.8,0,1); zone=zone*zone*(3-2*zone)
# protect dark lines/hair/metal: pixel luminance low, dilated & feathered
L=A.mean(2)
sat=A.max(2)-A.min(2)
dark=(L<85)|((sat<25)&(L<200))
prot=nd.binary_dilation(dark,iterations=3).astype(float)
prot=nd.gaussian_filter(prot,1.2)
yf=np.clip((432-yy)/20,0,1); yf=yf*yf*(3-2*yf)
w=k*zone*yf*(1-np.clip(prot*1.5,0,1))
# skin-only: S must be skin-like
skin=(S[...,0]>185)&(S[...,0]-S[...,2]>10)
w=w*nd.gaussian_filter(skin.astype(float),1.0)
Sn=S+w[...,None]*np.clip(T-S,0,None)
R=np.clip(Sn/np.maximum(S,1),1,1.3)
out=np.clip(A*R,0,255)
out=np.where(w[...,None]>0, out, A)
o=Image.fromarray(np.round(out).astype(np.uint8))
o.save(sys.argv[2])
ch=np.abs(np.round(out)-A).max(2)>0
ys,xs=np.nonzero(ch); print('changed',ch.sum(),'bbox',xs.min(),xs.max(),ys.min(),ys.max())
def crop(img): return img.crop((700,300,1000,500)).resize((900,600),Image.LANCZOS)
c=Image.new('RGB',(1800,600)); c.paste(crop(im),(0,0)); c.paste(crop(o),(900,0)); pass
