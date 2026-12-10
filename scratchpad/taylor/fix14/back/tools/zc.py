# zc.py out x0 y0 x1 y1 scale step img1 img2 ... : side-by-side zoom crops with grid labels
import sys
from PIL import Image, ImageDraw
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
AL={'c13':S+'/fix13/back/clothed_v13.png','b13':S+'/fix13/back/bare_v13.png',
    'c12':'/home/user/kyoko-agent/taylor/back_v12.png','b12':'/home/user/kyoko-agent/taylor/bare_v12/back_bare.png',
    'c14':S+'/fix14/back/clothed_v14a.png','b14':S+'/fix14/back/bare_v14a.png'}
out=sys.argv[1]; x0,y0,x1,y1,sc,st=map(int,sys.argv[2:8]); srcs=sys.argv[8:]
tiles=[]
for s in srcs:
    p=AL.get(s,s)
    im=Image.open(p).convert('RGB').crop((x0,y0,x1,y1)).resize(((x1-x0)*sc,(y1-y0)*sc),Image.NEAREST)
    P=Image.new('RGB',(im.width+34,im.height+30),'white'); P.paste(im,(34,30)); d=ImageDraw.Draw(P)
    d.text((40,2),s[-40:],fill='red')
    if st>0:
        for x in range((x0//st+1)*st,x1,st):
            X=34+(x-x0)*sc; d.line([(X,30),(X,40)],fill=(0,120,255),width=1); d.line([(X,P.height-6),(X,P.height)],fill=(0,120,255)); d.text((X+1,14),str(x),fill='black')
        for y in range((y0//st+1)*st,y1,st):
            Y=30+(y-y0)*sc; d.line([(26,Y),(40,Y)],fill=(0,120,255),width=1); d.text((0,Y-5),str(y),fill='black')
    tiles.append(P)
W=sum(t.width for t in tiles)+6*(len(tiles)-1); H=max(t.height for t in tiles)
C=Image.new('RGB',(W,H),(255,255,255)); x=0
for t in tiles: C.paste(t,(x,0)); x+=t.width+6
C.save(out)
