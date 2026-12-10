import sys
from PIL import Image, ImageDraw
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
R=S+'/review14/herleft_linework_r1'
P={'c':[S+'/fix14/herleft/w/pre_c.png',S+'/fix13/herleft/clothed_v13.png','/home/user/kyoko-agent/taylor/herleft_v12.png'],
   'b':[S+'/fix14/herleft/w/pre_b.png',S+'/fix13/herleft/bare_v13.png','/home/user/kyoko-agent/taylor/bare_v12/herleft_bare.png']}
n=sys.argv[1]; x0,y0,x1,y1,sc=map(int,sys.argv[2:7]); which=sys.argv[7] if len(sys.argv)>7 else '012'
labs=['v14','v13','v12']
ims=[]
for i in which:
    im=Image.open(P[n][int(i)]).convert('RGB')
    ims.append((labs[int(i)],im.crop((x0,y0,x1,y1)).resize(((x1-x0)*sc,(y1-y0)*sc),Image.NEAREST)))
W=ims[0][1].width; H=ims[0][1].height; g=30
O=Image.new('RGB',(40+len(ims)*(W+g),H+20),'white'); d=ImageDraw.Draw(O)
for k,(lab,im) in enumerate(ims):
    off=40+k*(W+g); O.paste(im,(off,20)); d.text((off,4),lab,fill='red')
    step=10
    for x in range((x0//step+1)*step,x1,step):
        X=off+(x-x0)*sc; d.line([(X,20),(X,26)],fill=(0,120,255)); d.text((X+1,8),str(x%100),fill='black')
for y in range((y0//10+1)*10,y1,10):
    Y=20+(y-y0)*sc; d.line([(30,Y),(40,Y)],fill=(0,120,255)); d.text((0,Y-5),str(y),fill='black')
O.save(f'{R}/q_{n}_{x0}_{y0}.png'); print(f'{R}/q_{n}_{x0}_{y0}.png', O.size)
