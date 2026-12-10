from PIL import Image
import numpy as np, glob, os, sys
d='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v2/'
out='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/judge3/right/'
regions={'head':(0.0,0.20,2.5),'torso':(0.18,0.42,1.8),'hips':(0.33,0.56,1.8),'knee':(0.52,0.75,1.8),'feet':(0.84,1.0,1.8)}
for f in sorted(glob.glob(d+'n21right__*.png')):
    name=os.path.basename(f).replace('n21right__','').replace('.png','')
    img=Image.open(f).convert('RGB')
    im=np.array(img).astype(int)
    bg=im[5,5]
    diff=np.abs(im-bg).sum(2)>40
    ys,xs=np.where(diff)
    x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max()
    h=y1-y0
    for r,(a,b,s) in regions.items():
        top=int(y0+a*h)-10; bot=int(y0+b*h)+10
        sub=diff[top:bot]
        xx=np.where(sub.any(0))[0]
        l=max(0,xx.min()-20); rr=min(img.width,xx.max()+20)
        c=img.crop((l,top,rr,bot))
        c=c.resize((int(c.width*s),int(c.height*s)),Image.LANCZOS)
        c.save(out+f'{name}_{r}.png')
        print(name,r,(l,top,rr,bot),c.size)
