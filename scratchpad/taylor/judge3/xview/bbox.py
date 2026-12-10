from PIL import Image
import numpy as np, sys
fs=['v3/FRONT_N21.png','v2/n21left__krea-3-edit__0.png','v2/n21left__flux-3-image-edit__0.png','v2/n21left__nano-banana-2-1-edit__0.png','v2/n21right__nano-banana-2-1-edit__1.png','v2/n21right__flux-3-image-edit__0.png','v2/n21right__nano-banana-2-1-edit__2.png','v2/n21back__flux-3-image-edit__0.png','v2/n21back__nano-banana-pro-edit__0.png','v2/n21back__nano-banana-2-1-edit__1.png']
for f in fs:
  a=np.asarray(Image.open(f).convert('RGB')).astype(int)
  bg=np.median(np.concatenate([a[:20].reshape(-1,3),a[-20:].reshape(-1,3)]),axis=0)
  d=np.abs(a-bg).sum(2)>40
  ys=np.where(d.sum(1)>3)[0]; xs=np.where(d.sum(0)>3)[0]
  # find visor rows: red pixels
  r=(a[:,:,0]>150)&(a[:,:,1]<80)&(a[:,:,2]<80)
  ry=np.where(r[:600].sum(1)>5)[0]
  # shorts: blue denim pixels
  b=(a[:,:,2]>a[:,:,0]+25)&(a[:,:,2]>120)&(a[:,:,0]<140)
  by=np.where(b.sum(1)>20)[0]
  print(f.split('/')[-1], 'bg',bg, 'fig y',ys.min(),ys.max(),'x',xs.min(),xs.max(), 'visor y',(ry.min(),ry.max()) if len(ry) else None, 'denim y',(by.min(),by.max()) if len(by) else None)
