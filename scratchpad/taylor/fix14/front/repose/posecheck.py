import numpy as np, sys
from PIL import Image, ImageDraw
RP='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/repose/'
# all inputs are canvas-aligned to the front: crown 10, sole 2415
CROWN,SOLE=10,2415
def panel(path, scale):
    im=Image.open(path).convert('RGB')
    im=im.crop((150,0,1546,2528))
    return im.resize((int(im.width*scale),int(im.height*scale)),Image.LANCZOS)
def make(paths, labels, out, lines):
    sc=0.4
    ps=[panel(p,sc) for p in paths]
    W=sum(p.width for p in ps)+10*(len(ps)-1); H=ps[0].height+40
    o=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(o)
    x=0
    for p,l in zip(ps,labels):
        o.paste(p,(x,40)); d.text((x+10,10),l,fill=(0,0,0)); x+=p.width+10
    for y,c,n in lines:
        yy=40+int(y*sc); d.line([(0,yy),(W,yy)],fill=c,width=1); d.text((2,yy-11),n,fill=c)
    o.save(out)
if __name__=='__main__':
    front=sys.argv[1]; out=sys.argv[2]; kind=sys.argv[3]
    back=RP+'in/back_mirror_%s.png'%('clothed' if kind=='c' else 'bare')
    side=RP+'in/herleft_%s_aligned.png'%kind
    lines=[(CROWN,(200,0,0),'crown'),(SOLE,(200,0,0),'sole'),(int(sys.argv[4]) if len(sys.argv)>4 else 1062,(0,0,220),'cuff top'),
           (1180,(0,150,0),'crotch'),(840,(150,0,150),'elbow'),(600,(150,100,0),'sleeve hem')]
    make([front,back,side],['front '+kind,'back mirrored','herleft'],out,lines)
