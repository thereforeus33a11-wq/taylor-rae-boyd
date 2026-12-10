import sys
from PIL import Image
V2='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v2/'
OUT='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/judge3/right_likeness/'
files={'f0':'n21right__flux-3-image-edit__0.png','f1':'n21right__flux-3-image-edit__1.png','k0':'n21right__krea-3-edit__0.png','nb1':'n21right__nano-banana-2-1-edit__1.png','nb2':'n21right__nano-banana-2-1-edit__2.png','np0':'n21right__nano-banana-pro-edit__0.png','np1':'n21right__nano-banana-pro-edit__1.png','np2':'n21right__nano-banana-pro-edit__2.png','q0':'n21right__qwen-image-2-1-pro-edit__0.png','q1':'n21right__qwen-image-2-1-pro-edit__1.png','w0':'n21right__wan-2-7-pro-edit__0.png'}
# region fractions
key=sys.argv[1]; name=sys.argv[2]; x0,y0,x1,y1=map(float,sys.argv[3:7]); sc=float(sys.argv[7]) if len(sys.argv)>7 else 2
im=Image.open(V2+files[key]).convert('RGB'); W,H=im.size
c=im.crop((int(x0*W),int(y0*H),int(x1*W),int(y1*H)))
c=c.resize((int(c.width*sc),int(c.height*sc)),Image.LANCZOS)
c.save(OUT+f'{key}_{name}.png'); print(key,W,H,c.size)
