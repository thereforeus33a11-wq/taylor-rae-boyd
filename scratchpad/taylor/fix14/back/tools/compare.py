# compare.py C14 B14 outdir : compare images v13 vs v14a (whole figure + detail crops)
import sys
from PIL import Image, ImageDraw
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
c13=Image.open(S+'/fix13/back/clothed_v13.png').convert('RGB'); b13=Image.open(S+'/fix13/back/bare_v13.png').convert('RGB')
c14=Image.open(sys.argv[1]).convert('RGB'); b14=Image.open(sys.argv[2]).convert('RGB'); out=sys.argv[3]
def label(im,t):
    P=Image.new('RGB',(im.width,im.height+22),'white'); P.paste(im,(0,22)); ImageDraw.Draw(P).text((4,4),t,fill=(200,0,0)); return P
def hcat(ims,gap=8):
    W=sum(i.width for i in ims)+gap*(len(ims)-1); H=max(i.height for i in ims)
    C=Image.new('RGB',(W,H),'white'); x=0
    for i in ims: C.paste(i,(x,0)); x+=i.width+gap
    return C
def vcat(ims,gap=8):
    W=max(i.width for i in ims); H=sum(i.height for i in ims)+gap*(len(ims)-1)
    C=Image.new('RGB',(W,H),'white'); y=0
    for i in ims: C.paste(i,(0,y)); y+=i.height+gap
    return C
FIG=(280,40,1390,2470)
def full(a,b,name,t):
    s=0.5
    A=a.crop(FIG); A=A.resize((int(A.width*s),int(A.height*s)),Image.LANCZOS)
    Bm=b.crop(FIG); Bm=Bm.resize((int(Bm.width*s),int(Bm.height*s)),Image.LANCZOS)
    hcat([label(A,t+' v13'),label(Bm,t+' v14a')]).save(f'{out}/{name}')
full(c13,c14,'compare_clothed_v13_v14a.png','clothed')
full(b13,b14,'compare_bare_v13_v14a.png','bare')
DET={
 'upper':[('napes + shoulder tops',(600,400,1090,500),2),('hair holes (centre)',(680,580,790,705),3),('hair holes (her right) + hair/arm edge',(930,580,1020,670),3),
          ('her right armpit crease',(995,540,1060,620),3),('shoulder freckles',(590,440,1100,700),1)],
 'middle':[('waist + lower back',(640,800,1020,980),2),('buttocks + freckle field',(580,960,1080,1260),1),('her right hip band',(1015,1030,1070,1120),4),
           ('crotch',(780,1180,880,1260),3)],
 'hands':[('her left hand',(320,1020,530,1320),2),('her right hand',(1130,1020,1330,1320),2)],
 'feet':[('her left foot',(580,2280,775,2445),2),('her right foot',(880,2280,1075,2445),2),('left knee',(615,1670,660,1730),4),('left calf edge',(712,1910,750,2060),2)],
}
for k,items in DET.items():
    rows=[]
    for (t,(x0,y0,x1,y1),sc) in items:
        tiles=[]
        for nm,im in (('clothed v13',c13),('clothed v14a',c14),('bare v13',b13),('bare v14a',b14)):
            c=im.crop((x0,y0,x1,y1)); c=c.resize((c.width*sc,c.height*sc),Image.NEAREST if sc>1 else Image.LANCZOS)
            tiles.append(label(c,f'{t}  [{x0},{y0}-{x1},{y1}] x{sc}  {nm}'))
        rows.append(hcat(tiles))
    vcat(rows,14).save(f'{out}/compare_details_{k}_v13_v14a.png')
print('ok')
