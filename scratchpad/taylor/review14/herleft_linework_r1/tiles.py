import sys, numpy as np
from PIL import Image, ImageDraw
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
R=S+'/review14/herleft_linework_r1'
pairs={'c':(S+'/fix14/herleft/w/pre_c.png',S+'/fix13/herleft/clothed_v13.png'),'b':(S+'/fix14/herleft/w/pre_b.png',S+'/fix13/herleft/bare_v13.png')}
TW,TH,SC=160,200,3
def tile(n,x0,y0,x1=None,y1=None,sc=SC,step=10,out=None):
    a,b=pairs[n]
    if x1 is None: x1=x0+TW
    if y1 is None: y1=y0+TH
    A=Image.open(a).convert('RGB').crop((x0,y0,x1,y1)).resize(((x1-x0)*sc,(y1-y0)*sc),Image.NEAREST)
    B=Image.open(b).convert('RGB').crop((x0,y0,x1,y1)).resize(((x1-x0)*sc,(y1-y0)*sc),Image.NEAREST)
    W=A.width; P=Image.new('RGB',(2*W+70,A.height+20),'white'); P.paste(A,(40,20)); P.paste(B,(W+70,20)); d=ImageDraw.Draw(P)
    for off in (40,W+70):
        for x in range((x0//step+1)*step,x1,step):
            X=off+(x-x0)*sc
            if x%50==0: d.line([(X,20),(X,P.height)],fill=(255,0,255),width=1); d.text((X+1,2),str(x),fill='black')
            else: d.line([(X,20),(X,24)],fill=(0,160,255))
    for y in range((y0//step+1)*step,y1,step):
        Y=20+(y-y0)*sc
        if y%50==0:
            d.line([(40,Y),(P.width,Y)],fill=(255,0,255),width=1); d.text((2,Y-5),str(y),fill='black')
        else: d.line([(36,Y),(40,Y)],fill=(0,160,255))
    d.text((W+42,4),'v13',fill='red'); d.text((4,4),'v14',fill='red')
    P.save(out or f'{R}/t/{n}_{x0}_{y0}.png')
if __name__=='__main__':
    n=sys.argv[1]; args=list(map(int,sys.argv[2:6])); sc=int(sys.argv[6]) if len(sys.argv)>6 else SC
    tile(n,*args,sc=sc,out=f'{R}/z_{n}_{args[0]}_{args[1]}.png')
