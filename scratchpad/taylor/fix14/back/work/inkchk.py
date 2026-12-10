import sys; sys.path.insert(0,'tools')
from common14 import *
from PIL import Image, ImageDraw
c13,b13=load(P['c13']),load(P['b13']); C,B=stage_load('s22b')
items=[('C',(590,555,620,585)),('C',(625,745,645,770)),('C',(780,1215,880,1250)),('C',(835,1262,860,1295)),('C',(995,2300,1020,2330)),
       ('B',(660,430,720,450)),('B',(680,460,720,570)),('B',(1005,560,1030,620)),('B',(780,1185,880,1240)),('B',(1150,1070,1170,1130))]
rows=[]
for t,(x0,y0,x1,y1) in items:
    a,b=(c13,C) if t=='C' else (b13,B)
    sc=max(2,min(6,int(300/max(x1-x0,y1-y0))))
    ims=[]
    for im in (a,b):
        c=Image.fromarray(np.clip(im[y0:y1,x0:x1],0,255).astype(np.uint8)).resize(((x1-x0)*sc,(y1-y0)*sc),Image.NEAREST); ims.append(c)
    W=ims[0].width*2+10; H=ims[0].height+16
    R=Image.new('RGB',(W,H),'white'); R.paste(ims[0],(0,16)); R.paste(ims[1],(ims[0].width+10,16))
    ImageDraw.Draw(R).text((2,2),f'{t} {x0},{y0}-{x1},{y1} v13 | s22b',fill=(200,0,0)); rows.append(R)
W=max(r.width for r in rows); 
# two columns
col=[[],[]]
for i,r in enumerate(rows): col[i%2].append(r)
cw=[max(r.width for r in c) for c in col]; ch=[sum(r.height+6 for r in c) for c in col]
S=Image.new('RGB',(cw[0]+cw[1]+20,max(ch)),'white')
for j,c in enumerate(col):
    y=0
    for r in c: S.paste(r,(0 if j==0 else cw[0]+20,y)); y+=r.height+6
S.save('work/inkchk.png'); print(S.size)
