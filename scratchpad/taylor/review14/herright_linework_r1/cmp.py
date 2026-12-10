import sys
from PIL import Image, ImageDraw
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
# cmp.py name x0 y0 x1 y1 sc [which: c,b,cb,c13,b13 list comma] 
name=sys.argv[1]; x0,y0,x1,y1,sc=map(int,sys.argv[2:7]); which=(sys.argv[7] if len(sys.argv)>7 else 'c13,c,b13,b').split(',')
P={'c':S+'/fix14/herright/clothed_v14a.png','b':S+'/fix14/herright/bare_v14a.png','c13':S+'/fix13/herright/clothed_v13.png','b13':S+'/fix13/herright/bare_v13.png'}
st=10 if (x1-x0)<=80 else 20
ims=[]
for w in which:
    im=Image.open(P[w]).convert('RGB').crop((x0,y0,x1,y1)).resize(((x1-x0)*sc,(y1-y0)*sc),Image.NEAREST)
    Q=Image.new('RGB',(im.width+30,im.height+26),'white'); Q.paste(im,(30,26)); d=ImageDraw.Draw(Q)
    d.text((32,0),w,fill='red')
    for x in range((x0//st+1)*st,x1,st):
        X=30+(x-x0)*sc; d.text((X+1,12),str(x),fill='black')
        for y in range(26,Q.height,4): d.point((X,y),fill=(0,170,255))
    for y in range((y0//st+1)*st,y1,st):
        Y=26+(y-y0)*sc; d.text((0,Y-5),str(y),fill='black')
        for x in range(30,Q.width,4): d.point((x,Y),fill=(0,170,255))
    ims.append(Q)
W=sum(i.width for i in ims)+8*(len(ims)-1); H=ims[0].height
C=Image.new('RGB',(W,H),(255,0,255)); x=0
for i in ims: C.paste(i,(x,0)); x+=i.width+8
C.save(S+'/review14/herright_linework_r1/z/'+name+'.png')
