from PIL import Image
import numpy as np, glob, os
d='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v2/'
out='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/judge3/right/'
for f in sorted(glob.glob(d+'n21right__*.png')):
    name=os.path.basename(f).replace('n21right__','').replace('.png','')
    img=Image.open(f).convert('RGB'); im=np.array(img).astype(int)
    R,G,B=im[...,0],im[...,1],im[...,2]
    m=(G>170)&(B>160)&(R<130)&(np.arange(im.shape[0])[:,None]<im.shape[0]*0.3)
    ys,xs=np.where(m)
    cy,cx=int(np.median(ys)),int(np.median(xs))
    print(name,'eye',cx,cy,len(xs))
    s=1.0 if 'wan' not in name else 0.6
    e=img.crop((cx-int(70*s),cy-int(45*s),cx+int(40*s),cy+int(30*s))); e=e.resize((e.width*int(6/s),e.height*int(6/s)),Image.LANCZOS); e.save(out+name+'_eye.png')
    fc=img.crop((cx-int(160*s),cy-int(110*s),cx+int(150*s),cy+int(260*s))); fc=fc.resize((int(fc.width*3/s),int(fc.height*3/s)),Image.LANCZOS); fc.save(out+name+'_face.png')
