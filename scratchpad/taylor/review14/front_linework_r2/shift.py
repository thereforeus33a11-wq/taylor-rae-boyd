import sys
from PIL import Image, ImageDraw
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/'
# shift.py out name x0 y0 x1 y1 scale step dx  -> v14 crop | v14a crop at x+dx
out,name=sys.argv[1],sys.argv[2]; x0,y0,x1,y1,sc,st,dx=map(int,sys.argv[3:10])
tiles=[]
for f,o in [(name+'_v14',0),(name+'_v14a',dx)]:
    im=Image.open(S+f+'.png').convert('RGB').crop((x0+o,y0,x1+o,y1)).resize(((x1-x0)*sc,(y1-y0)*sc),Image.NEAREST)
    P=Image.new('RGB',(im.width+36,im.height+16),'white'); P.paste(im,(36,16)); d=ImageDraw.Draw(P)
    for x in range((x0//st+1)*st,x1,st):
        X=36+(x-x0)*sc; d.line([(X,16),(X,22)],fill=(255,0,255)); d.text((X+1,2),str(x+o),fill='black')
    for y in range((y0//st+1)*st,y1,st):
        Y=16+(y-y0)*sc; d.line([(36,Y),(42,Y)],fill=(255,0,255)); d.text((1,Y-5),str(y),fill='black')
    d.text((40,2),f,fill='red'); tiles.append(P)
C=Image.new('RGB',(tiles[0].width*2+10,tiles[0].height),'white'); C.paste(tiles[0],(0,0)); C.paste(tiles[1],(tiles[0].width+10,0)); C.save(out)
