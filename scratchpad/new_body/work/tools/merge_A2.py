import sys, numpy as np, cv2
sys.path.insert(0,'tools')
from fig import *
a=load('m_A_nobelt.png'); b=load('e_mA_belt.png')
d=ndi.gaussian_filter(np.abs(a-b).mean(2),2)
yy,xx=np.mgrid[0:H,0:W]
zone=(yy>=1020)&(yy<=1140)&(xx>=600)&(xx<=1070)
take=zone&(d>10)&(b.mean(2)<75)
take=ndi.binary_closing(take,iterations=3); take=ndi.binary_dilation(take,iterations=2)&zone
m=cv2.GaussianBlur(take.astype(np.float32),(0,0),1.5)
out=a*(1-m[...,None])+b*m[...,None]
Image.fromarray(np.clip(out,0,255).round().astype(np.uint8)).save('m_A.png')
