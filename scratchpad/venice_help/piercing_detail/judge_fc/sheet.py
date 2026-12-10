import numpy as np, sys
from PIL import Image, ImageDraw
C=Image.open('../him/him_front_Apose.png').convert('RGB')
P=Image.open('paint/front_detailed.png').convert('RGB')
M=Image.open('model/front_detailed.png').convert('RGB')
Ca=np.asarray(C).astype(int); Pa=np.asarray(P).astype(int); Ma=np.asarray(M).astype(int)
def crop(im,b,s,res=Image.NEAREST):
    return im.crop(b).resize(((b[2]-b[0])*s,(b[3]-b[1])*s),res)
def dm(X,b,s):
    d=np.abs(X-Ca).max(2)[b[1]:b[3],b[0]:b[2]]
    g=np.clip(d*3,0,255).astype(np.uint8)
    return Image.fromarray(g).convert('RGB').resize(((b[2]-b[0])*s,(b[3]-b[1])*s),Image.NEAREST)
boxes=eval(sys.argv[1]); s=int(sys.argv[2]); out=sys.argv[3]; res=Image.LANCZOS if len(sys.argv)>4 and sys.argv[4]=='l' else Image.NEAREST
rows=[]
for name,b in boxes:
    tiles=[crop(C,b,s,res),crop(P,b,s,res),crop(M,b,s,res),dm(Pa,b,s),dm(Ma,b,s)]
    w=sum(t.width for t in tiles)+6*4; h=tiles[0].height+18
    r=Image.new('RGB',(w,h),(30,30,34)); d=ImageDraw.Draw(r); x=0
    for t,l in zip(tiles,['canon','paint','model','diff paint','diff model']):
        r.paste(t,(x,18)); d.text((x+2,2),name+' '+l,fill=(255,220,120)); x+=t.width+6
    rows.append(r)
W=max(r.width for r in rows); H=sum(r.height+6 for r in rows)
S=Image.new('RGB',(W,H),(30,30,34)); y=0
for r in rows: S.paste(r,(0,y)); y+=r.height+6
S.save(out); print(S.size)
