"""Bare head source: the chosen gen with only the visor area taken from the aligned visor-removal edit."""
from PIL import Image; import numpy as np, cv2
s=np.asarray(Image.open('in/s1_2048.png').convert('RGB')).astype(np.float32)
v=np.asarray(Image.open('genv/al_v1__seedream-v5-5-edit__0.png').convert('RGB')).astype(np.float32)
d=np.abs(cv2.GaussianBlur(v,(0,0),3)-cv2.GaussianBlur(s,(0,0),3)).max(2)
m=(d>12).astype(np.uint8)
n,lab,st,_=cv2.connectedComponentsWithStats(m,8)
keep=np.zeros_like(m)
for i in range(1,n):
    if st[i,4]>400: keep[lab==i]=1
keep=cv2.dilate(keep,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(61,61)))
M=np.clip(cv2.GaussianBlur(keep.astype(np.float32),(0,0),10)*1.3,0,1)
M[M<0.02]=0
G=np.asarray(Image.open('gen/b2__seedream-v5-5-edit__1.png').convert('RGB')).astype(np.float32)
Mb=cv2.resize(M,(G.shape[1],G.shape[0]),interpolation=cv2.INTER_LINEAR)[...,None]
vb=cv2.resize(v,(G.shape[1],G.shape[0]),interpolation=cv2.INTER_CUBIC)
B=np.where(Mb>0, G*(1-Mb)+vb*Mb, G)
Image.fromarray(np.clip(np.round(B),0,255).astype(np.uint8)).save('work/s1_bare_gen.png')
