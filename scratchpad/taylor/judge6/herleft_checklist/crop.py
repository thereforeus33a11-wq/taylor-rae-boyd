import sys
from PIL import Image, ImageDraw
D='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v6gen/'
files={'s0':D+'herleft__seedream-v5-5-edit__0.png','s1':D+'herleft__seedream-v5-5-edit__1.png','s10':D+'herleft__seedream-v5-5-edit__10.png','q0':D+'herleft__qwen-image-3-edit__0.png','front':'/home/user/kyoko-agent/taylor/front_v6.png'}
k=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2:6]); sc=float(sys.argv[6]); out=sys.argv[7]
step=int(sys.argv[8]) if len(sys.argv)>8 else 50
im=Image.open(files[k]).convert('RGB').crop((x0,y0,x1,y1))
im=im.resize((int((x1-x0)*sc),int((y1-y0)*sc)),Image.LANCZOS)
dr=ImageDraw.Draw(im)
for y in range((y0//step+1)*step,y1,step):
    yy=(y-y0)*sc; dr.line([(0,yy),(12,yy)],fill=(0,0,255),width=2); dr.text((14,yy-6),str(y),fill=(0,0,255))
for x in range((x0//step+1)*step,x1,step):
    xx=(x-x0)*sc; dr.line([(xx,0),(xx,12)],fill=(255,0,0),width=2); dr.text((xx-8,14),str(x),fill=(255,0,0))
im.save(out)
