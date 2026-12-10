import sys
from PIL import Image, ImageDraw
# pair.py out x0 y0 x1 y1 scale step [which]  which: cb (clothed|bare) c b ca (clothed v14|v14a) ba
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/'
out=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2:6]); sc=int(sys.argv[6]); st=int(sys.argv[7]); which=sys.argv[8] if len(sys.argv)>8 else 'cb'
files={'cb':['clothed_v14','bare_v14'],'c':['clothed_v14'],'b':['bare_v14'],'ca':['clothed_v14','clothed_v14a'],'ba':['bare_v14','bare_v14a']}[which]
tiles=[]
for f in files:
    im=Image.open(S+f+'.png').convert('RGB').crop((x0,y0,x1,y1)).resize(((x1-x0)*sc,(y1-y0)*sc),Image.NEAREST)
    P=Image.new('RGB',(im.width+36,im.height+16),'white'); P.paste(im,(36,16)); d=ImageDraw.Draw(P)
    for x in range((x0//st+1)*st,x1,st):
        X=36+(x-x0)*sc; d.line([(X,16),(X,22)],fill=(255,0,255),width=1); d.line([(X,P.height-4),(X,P.height)],fill=(255,0,255)); d.text((X+1,2),str(x),fill='black')
    for y in range((y0//st+1)*st,y1,st):
        Y=16+(y-y0)*sc; d.line([(36,Y),(42,Y)],fill=(255,0,255),width=1); d.line([(P.width-5,Y),(P.width,Y)],fill=(255,0,255)); d.text((1,Y-5),str(y),fill='black')
    d.text((40,2),f,fill='red')
    tiles.append(P)
W=sum(t.width for t in tiles)+10*(len(tiles)-1); H=tiles[0].height
C=Image.new('RGB',(W,H),'white'); x=0
for t in tiles: C.paste(t,(x,0)); x+=t.width+10
C.save(out)
