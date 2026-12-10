import sys
from PIL import Image, ImageDraw
F='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix13/herright/'
x0,y0,x1,y1,S=map(int,sys.argv[1:6]); out=sys.argv[6]
srcs=sys.argv[7:] if len(sys.argv)>7 else [F+'clothed_v13.png',F+'bare_v13.png']
st=10 if S>=6 else 25
tiles=[]
for p in srcs:
    im=Image.open(p).convert('RGB').crop((x0,y0,x1,y1)).resize(((x1-x0)*S,(y1-y0)*S),Image.NEAREST)
    d=ImageDraw.Draw(im)
    for x in range((x0//st+1)*st,x1,st):
        X=(x-x0)*S; d.line([(X,0),(X,8 if x%50 else 16)],fill=(255,0,255)); 
        if x%50==0 or st==10: d.text((X+2,0),str(x),fill=(255,0,255))
    for y in range((y0//st+1)*st,y1,st):
        Y=(y-y0)*S; d.line([(0,Y),(8 if y%50 else 16,Y)],fill=(255,0,255)); d.text((0,Y+2),str(y),fill=(255,0,255))
    tiles.append(im)
W=sum(t.width for t in tiles)+10*(len(tiles)-1); H=max(t.height for t in tiles)
P=Image.new('RGB',(W,H),'white'); x=0
for t in tiles: P.paste(t,(x,0)); x+=t.width+10
P.save(out)
