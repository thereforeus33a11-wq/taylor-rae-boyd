from PIL import Image
import numpy as np, glob, os
d='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v2/'
names=['flux-3-image-edit__0','flux-3-image-edit__1','krea-3-edit__0','nano-banana-2-1-edit__1','nano-banana-2-1-edit__2','nano-banana-pro-edit__0','nano-banana-pro-edit__1','nano-banana-pro-edit__2','qwen-image-2-1-pro-edit__0','qwen-image-2-1-pro-edit__1','wan-2-7-pro-edit__0']
tiles=[]
for n in names:
    img=Image.open(d+'n21right__'+n+'.png').convert('RGB'); im=np.array(img).astype(int)
    bg=im[5,5]; diff=np.abs(im-bg).sum(2)>40
    ys,xs=np.where(diff); y0,y1=ys.min(),ys.max(); h=y1-y0
    top=int(y0+0.21*h); bot=int(y0+0.50*h)
    # x range: torso only, exclude hair at left: use center region
    xx=np.where(diff[top:bot].any(0))[0]
    l=xx.min()-10; r=xx.max()+10
    c=img.crop((l,top,r,bot))
    c=c.resize((int(c.width*900/c.height),900),Image.LANCZOS)
    c.save(n+'_mid.png'); tiles.append(c)
