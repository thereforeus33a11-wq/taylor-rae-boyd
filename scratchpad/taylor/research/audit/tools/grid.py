import sys, numpy as np, cv2
from PIL import Image, ImageDraw
sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/research/audit/tools')
from bands import classes, load
src,out,x0,y0,x1,y1,s=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:7]),float(sys.argv[7])
img=load(src); sk,p,t=classes(img)
# boundary between pale and tan
pb=cv2.dilate(p.astype(np.uint8),np.ones((3,3)))>0
tb=cv2.dilate(t.astype(np.uint8),np.ones((3,3)))>0
edge=pb&tb
vis=img.copy().astype(np.uint8)
vis[edge]=(0,200,255)
im=Image.fromarray(vis).crop((x0,y0,x1,y1))
im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
d=ImageDraw.Draw(im)
for gx in range((x0//50+1)*50,x1,50):
    X=(gx-x0)*s; d.line([(X,0),(X,im.height)],fill=(255,0,255) if gx%100==0 else (255,180,255),width=1)
    if gx%100==0: d.text((X+2,2),str(gx),fill=(255,0,255))
for gy in range((y0//50+1)*50,y1,50):
    Y=(gy-y0)*s; d.line([(0,Y),(im.width,Y)],fill=(255,0,255) if gy%100==0 else (255,180,255),width=1)
    if gy%100==0: d.text((2,Y+2),str(gy),fill=(255,0,255))
im.save(out)
