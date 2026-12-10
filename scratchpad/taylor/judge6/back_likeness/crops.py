import numpy as np, sys
from PIL import Image, ImageDraw
P = {'front':'/home/user/kyoko-agent/taylor/front_v6.png',
 's0':'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v6gen/back__seedream-v5-5-edit__0.png',
 's1':'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v6gen/back__seedream-v5-5-edit__1.png',
 's10':'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v6gen/back__seedream-v5-5-edit__10.png',
 'q0':'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v6gen/back__qwen-image-3-edit__0.png'}
def crop(k, box, scale, name, grid=True):
    im = Image.open(P[k]).convert('RGB').crop(box)
    im = im.resize((int(im.width*scale), int(im.height*scale)), Image.LANCZOS)
    if grid:
        d = ImageDraw.Draw(im)
        x0,y0 = box[0],box[1]
        step=50
        for gx in range((x0//step+1)*step, box[2], step):
            X=(gx-x0)*scale; d.line([(X,0),(X,8)],fill=(0,0,0)); d.text((X+2,0),str(gx),fill=(0,0,0))
        for gy in range((y0//step+1)*step, box[3], step):
            Y=(gy-y0)*scale; d.line([(0,Y),(8,Y)],fill=(0,0,0)); d.text((0,Y+2),str(gy),fill=(0,0,0))
    im.save(name); print(name, im.size)
args = sys.argv[1:]
k=args[0]; box=tuple(map(int,args[1:5])); sc=float(args[5]); name=args[6]
crop(k,box,sc,name)
