import numpy as np
from PIL import Image, ImageDraw
P = {'front':'/home/user/kyoko-agent/taylor/front_v6.png',
 's0':'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v6gen/back__seedream-v5-5-edit__0.png',
 's1':'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v6gen/back__seedream-v5-5-edit__1.png',
 's10':'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v6gen/back__seedream-v5-5-edit__10.png',
 'q0':'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v6gen/back__qwen-image-3-edit__0.png'}
TOP={'front':79,'s0':77,'s1':94,'s10':72,'q0':74}
SOLE={'front':2415,'s0':2437,'s1':2407,'s10':2428,'q0':1963}
TH=1000  # target crown-to-sole height in px
tiles=[]
for k in ['front','s0','s1','s10','q0']:
    im=Image.open(P[k]).convert('RGB'); H=SOLE[k]-TOP[k]; sc=TH/H
    im=im.resize((int(im.width*sc),int(im.height*sc)),Image.LANCZOS)
    t=int(TOP[k]*sc)
    im=im.crop((int(im.width*0.18),t-40,int(im.width*0.82),t+TH+20))
    tiles.append(im)
W=sum(t.width for t in tiles)+50; Hh=max(t.height for t in tiles)
s=Image.new('RGB',(W,Hh),'white'); x=0
for t in tiles: s.paste(t,(x,0)); x+=t.width+10
d=ImageDraw.Draw(s)
# guides at front landmarks as fractions of H: hem 0.262, navel 0.342, crotch 0.47, knee 0.70, ankle 0.89
for fr,c in [(0.0,(0,0,0)),(0.262,(255,0,0)),(0.342,(0,150,0)),(0.47,(0,0,255)),(0.70,(200,0,200)),(1.0,(0,0,0))]:
    y=40+int(fr*TH); d.line([(0,y),(W,y)],fill=c,width=1)
s.save('lineup.png'); print(s.size)
