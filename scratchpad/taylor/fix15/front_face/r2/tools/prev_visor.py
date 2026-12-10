import numpy as np, sys
from PIL import Image
c=np.asarray(Image.open('clothed_v15face.png').convert('RGB')).astype(np.float32)
L=np.load('r2/work/v2_layer.npy'); a=L[...,3:4]
bg=np.zeros_like(c); bg[:]=(0,200,0)
o=L[...,:3]*a+bg*(1-a)
Image.fromarray(np.clip(o,0,255).astype(np.uint8)).crop((640,90,960,250)).resize((960,480),Image.NEAREST).save('r2/z/v2_layer_on_green.png')
o=c*(1-a)+L[...,:3]*a
v1=np.asarray(Image.open('r2/work/v1_mask.png'))>0
o[v1&(a[...,0]<0.5)]=o[v1&(a[...,0]<0.5)]*0.4+np.array([255,0,255])*0.6
Image.fromarray(np.clip(o,0,255).astype(np.uint8)).crop((640,90,960,250)).resize((960,480),Image.NEAREST).save('r2/z/v2_over_r1.png')
