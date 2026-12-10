import sys
from PIL import Image, ImageDraw
D='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v6gen/'
names={'c1':'herright__seedream-v5-5-edit__1.png','c10':'herright__seedream-v5-5-edit__10.png','pro0':'herright__seedream-v5-pro-edit__0.png','c0':'herright__seedream-v5-5-edit__0.png','front':'/home/user/kyoko-agent/taylor/front_v6.png'}
key,x0,y0,x1,y1,sc=sys.argv[1],*map(int,sys.argv[2:7])
out=sys.argv[7]
grid=int(sys.argv[8]) if len(sys.argv)>8 else 50
p=names[key]; p=p if p.startswith('/') else D+p
im=Image.open(p).convert('RGB').crop((x0,y0,x1,y1))
im=im.resize((im.width*sc,im.height*sc),Image.LANCZOS)
dr=ImageDraw.Draw(im)
if grid:
    for gx in range((x0//grid+1)*grid,x1,grid):
        X=(gx-x0)*sc; dr.line([(X,0),(X,8)],fill=(255,0,0),width=2); dr.text((X+2,10),str(gx),fill=(255,0,0))
    for gy in range((y0//grid+1)*grid,y1,grid):
        Y=(gy-y0)*sc; dr.line([(0,Y),(8,Y)],fill=(255,0,0),width=2); dr.text((10,Y+2),str(gy),fill=(255,0,0))
im.save(out)
