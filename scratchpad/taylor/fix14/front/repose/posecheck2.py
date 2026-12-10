import numpy as np, sys
from PIL import Image, ImageDraw, ImageFont
RP='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/repose/'
CROWN,SOLE=10,2415
def panel(path, sc):
    im=Image.open(path).convert('RGB').crop((150,0,1546,2440))
    return im.resize((int(im.width*sc),int(im.height*sc)),Image.LANCZOS)
def row(paths, labels, lines, sc):
    ps=[panel(p,sc) for p in paths]
    W=sum(p.width for p in ps)+10*(len(ps)-1)+90; H=ps[0].height+30
    o=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(o)
    x=90
    for p,l in zip(ps,labels):
        o.paste(p,(x,30)); d.text((x+8,8),l,fill=(0,0,0)); x+=p.width+10
    for y,c,n in lines:
        yy=30+int(round(y*sc)); d.line([(80,yy),(W,yy)],fill=c,width=1); d.text((2,yy-6),n,fill=c)
    return o
def make(front_c, front_b, out, lines, sc=0.36):
    r1=row([front_c,RP+'in/back_mirror_clothed.png',RP+'in/herleft_c_aligned.png'],['FRONT clothed (v14a)','BACK clothed, mirrored','HERLEFT clothed'],lines,sc)
    r2=row([front_b,RP+'in/back_mirror_bare.png',RP+'in/herleft_b_aligned.png'],['FRONT bare (v14a)','BACK bare, mirrored','HERLEFT bare'],lines,sc)
    o=Image.new('RGB',(max(r1.width,r2.width),r1.height+r2.height+12),'white'); o.paste(r1,(0,0)); o.paste(r2,(0,r1.height+12))
    o.save(out)
if __name__=='__main__':
    lines=[(CROWN,(200,0,0),'crown'),(600,(150,100,0),'sleeve hem'),(840,(150,0,150),'elbow'),(1062,(0,0,220),'cuff top'),
           (1180,(0,140,0),'crotch'),(1315,(0,120,160),'fingertips'),(SOLE,(200,0,0),'sole')]
    make(sys.argv[1],sys.argv[2],sys.argv[3],lines)
