import numpy as np
from PIL import Image, ImageDraw
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
H=T+'/fix16/defs/herleft'; R=H+'/review_r1_quality'
ims=[]
for k in ['bare','clothed']:
    b=Image.open(f'{T}/fix14/herleft/{k}_v14.png').convert('RGB'); c=Image.open(f'{H}/{k}_v16defs.png').convert('RGB')
    box=(640,460,1060,2300)
    bb=b.crop(box); cc=c.crop(box)
    d=np.abs(np.asarray(bb).astype(int)-np.asarray(cc).astype(int)).max(-1)
    dv=np.clip(d*6,0,255).astype(np.uint8)
    dimg=Image.fromarray(np.stack([dv,dv*0,dv*0],-1).astype(np.uint8))
    ov=Image.blend(cc,dimg,0.0)
    a=np.asarray(cc).copy(); a[d>0]=(0.5*a[d>0]+0.5*np.array([0,255,255])).astype(np.uint8)
    for im in [bb,cc,Image.fromarray(a)]:
        ims.append(im)
w,h=ims[0].size
sc=0.5
out=Image.new('RGB',(int(w*sc)*6+50,int(h*sc)+20),'white')
for i,im in enumerate(ims):
    out.paste(im.resize((int(w*sc),int(h*sc)),Image.LANCZOS),(i*(int(w*sc)+10),20))
d=ImageDraw.Draw(out)
for i,t in enumerate(['bare v14','bare v16defs','bare changed(cyan)','clothed v14','clothed v16defs','clothed changed']):
    d.text((i*(int(w*sc)+10)+4,4),t,fill='black')
out.save(R+'/q00_overview.png')
print(out.size)
