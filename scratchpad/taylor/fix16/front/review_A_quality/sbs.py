import sys
from PIL import Image, ImageDraw
# python sbs.py out x0 y0 x1 y1 scale step img1 img2 ...
out=sys.argv[1]; x0,y0,x1,y1=map(int,sys.argv[2:6]); sc=int(sys.argv[6]); st=int(sys.argv[7]); srcs=sys.argv[8:]
W=(x1-x0)*sc; H=(y1-y0)*sc; M=30
P=Image.new("RGB",(M+len(srcs)*(W+M),H+2*M),"white"); d=ImageDraw.Draw(P)
for k,s in enumerate(srcs):
    im=Image.open(s).convert("RGB").crop((x0,y0,x1,y1)).resize((W,H),Image.NEAREST)
    ox=M+k*(W+M); P.paste(im,(ox,M))
    d.text((ox,2),s.split('/')[-1][:40],fill="red")
    for x in range((x0//st+1)*st,x1,st):
        X=ox+(x-x0)*sc; d.line([(X,M-6),(X,M)],fill=(255,0,255)); d.line([(X,M+H),(X,M+H+6)],fill=(255,0,255)); d.text((X+1,M-16),str(x),fill="black")
    for y in range((y0//st+1)*st,y1,st):
        Y=M+(y-y0)*sc; d.line([(ox-6,Y),(ox,Y)],fill=(255,0,255)); d.line([(ox+W,Y),(ox+W+6,Y)],fill=(255,0,255))
        if k==0: d.text((0,Y-5),str(y),fill="black")
P.save(out)
