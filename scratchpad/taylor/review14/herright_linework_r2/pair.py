import sys
from PIL import Image, ImageDraw
S=__import__('os').environ.get('PS','/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/herright/')
def tile(src,x0,y0,x1,y1,sc,st):
    im=Image.open(src).convert("RGB").crop((x0,y0,x1,y1)).resize(((x1-x0)*sc,(y1-y0)*sc),Image.NEAREST)
    P=Image.new("RGB",(im.width+40,im.height+20),"white"); P.paste(im,(40,20)); d=ImageDraw.Draw(P)
    for x in range((x0//st+1)*st,x1,st):
        X=40+(x-x0)*sc; d.line([(X,20),(X,24)],fill=(255,0,255)); d.line([(X,P.height-4),(X,P.height)],fill=(255,0,255)); d.text((X+1,2),str(x),fill="black")
    for y in range((y0//st+1)*st,y1,st):
        Y=20+(y-y0)*sc; d.line([(36,Y),(44,Y)],fill=(255,0,255)); d.line([(P.width-4,Y),(P.width,Y)],fill=(255,0,255)); d.text((2,Y-5),str(y),fill="black")
    return P
# usage: pair.py out x0 y0 x1 y1 sc st files...
out=sys.argv[1]; x0,y0,x1,y1,sc,st=map(int,sys.argv[2:8]); files=sys.argv[8:] or ['clothed_v14','bare_v14']
ts=[tile(S+f+'.png',x0,y0,x1,y1,sc,st) for f in files]
W=sum(t.width for t in ts)+10*(len(ts)-1); H=max(t.height for t in ts)
P=Image.new("RGB",(W,H),(255,255,255)); x=0
for t in ts: P.paste(t,(x,0)); x+=t.width+10
P.save(out)
