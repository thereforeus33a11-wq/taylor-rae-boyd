from PIL import Image, ImageDraw
import sys
D='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v6gen/'
files={'front':'/home/user/kyoko-agent/taylor/front_v6.png','s0':D+'herleft__seedream-v5-5-edit__0.png','s1':D+'herleft__seedream-v5-5-edit__1.png','s10':D+'herleft__seedream-v5-5-edit__10.png','q0':D+'herleft__qwen-image-3-edit__0.png'}
ims=[]
for k,f in files.items():
    im=Image.open(f).convert('RGB')
    d=ImageDraw.Draw(im)
    W,H=im.size
    for y in range(0,H,50):
        c=(255,0,0) if y%250==0 else (0,0,255)
        d.line([(0,y),(W,y)],fill=c,width=2 if y%250==0 else 1)
        if y%100==0: d.text((5,y+2),str(y),fill=(0,0,0))
    im.save(k+'_grid.png')
