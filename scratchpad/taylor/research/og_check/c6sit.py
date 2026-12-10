import numpy as np
from PIL import Image
from scipy import ndimage as ndi
D='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
im=np.asarray(Image.open(D+'f0e82b9e-image.png').convert('RGB')).astype(np.float32)
x0,y0,x1,y1=400,3700,1300,4200
c=im[y0:y1,x0:x1]; R,G,B=c[...,0],c[...,1],c[...,2]
grm=ndi.median_filter(G/np.maximum(R,1),size=9)
den=ndi.binary_opening((B>R+5)&(B>80),structure=np.ones((3,3)))|((R+G+B)<150)
skin=(R>140)&(R>G)&(G>B)
dt=ndi.distance_transform_edt(~den)
def run(y,xstart,direction):
    x=xstart-x0; yy=y-y0
    # move from inside denim outward until first skin pixel
    while 0<=x<c.shape[1] and den[yy,x]: x+=direction
    if not(0<=x<c.shape[1]): return None
    st=x; seenp=False
    while 0<=x<c.shape[1]:
        if grm[yy,x]>0.765: seenp=True
        if seenp and grm[yy,x]<0.745 and skin[yy,x]: return st+x0, x+x0, abs(x-st), dt[yy,x]
        x+=direction
    return None
print('RIGHT thigh (scan rightwards from denim)')
for y in range(3880,4140,20): print(y, run(y,850,+1))
print('LEFT thigh (scan leftwards from denim)')
for y in range(3880,4120,20): print(y, run(y,780,-1))
