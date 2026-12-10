import numpy as np
from PIL import Image, ImageDraw
D='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v6gen/'
files=['/home/user/kyoko-agent/taylor/front_v6.png']+[D+f for f in ['herright__seedream-v5-5-edit__1.png','herright__seedream-v5-5-edit__10.png','herright__seedream-v5-pro-edit__0.png','herright__seedream-v5-5-edit__0.png']]
ims=[]
for f in files:
    im=Image.open(f).convert('RGB')
    if im.size!=(1664,2496): im=im.resize((1664,2496),Image.LANCZOS)
    ims.append(im.crop((300,0,1364,2496)))
W=sum(i.width for i in ims)
out=Image.new('RGB',(W,2496),'white')
x=0
for i in ims:
    out.paste(i,(x,0)); x+=i.width
dr=ImageDraw.Draw(out)
for y in range(0,2496,100):
    dr.line([(0,y),(W,y)],fill=(255,0,0) if y%500==0 else (0,120,255),width=2)
    dr.text((5,y+2),str(y),fill=(0,0,0))
out.resize((W//3,2496//3)).save('comp_lines.png')
