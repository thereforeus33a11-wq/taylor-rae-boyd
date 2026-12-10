import sys
from PIL import Image, ImageDraw
ims=[Image.open(p).convert('RGB') for p in ['him/him_front_Apose.png','piercing_detail/paint/front_detailed.png','piercing_detail/model/front_detailed.png']]
labs=['canon','paint','model']
pieces={
 '1 septum':(812,410,866,456),
 '2 brow':(904,296,938,342),
 '3 vamp R(img-L)':(810,458,840,488),
 '4 vamp L(img-R)':(844,455,872,485),
 '5 helix ball':(984,344,1016,376),
 '6 mid helix':(974,366,1016,408),
 '7 lobe L':(942,402,980,452),
 '8 rim R':(674,394,710,430),
 '9 lobe R':(712,424,752,472),
 '10 navel':(790,952,888,1020),
}
sel=sys.argv[1].split(',')
S=int(sys.argv[2]); out=sys.argv[3]
rows=[]
for k in sel:
    b=pieces[k]; w=b[2]-b[0]; h=b[3]-b[1]
    tiles=[]
    for im in ims:
        c=im.crop(b)
        big=c.resize((w*S,h*S),Image.NEAREST)
        x2=c.resize((w*2,h*2),Image.LANCZOS)
        tiles.append((big,x2,c))
    rows.append((k,tiles,w,h))
W=max(3*(w*S+w*2+w+30) for k,t,w,h in rows)+10
H=sum(h*S+22 for k,t,w,h in rows)+10
sh=Image.new('RGB',(W,H),(30,30,34)); d=ImageDraw.Draw(sh)
y=5
for k,tiles,w,h in rows:
    x=5
    for (big,x2,c),lab in zip(tiles,labs):
        d.text((x,y),f'{k} {lab}',fill=(255,200,80))
        sh.paste(big,(x,y+14)); sh.paste(x2,(x+w*S+5,y+14)); sh.paste(c,(x+w*S+5,y+14+h*2+5))
        x+=w*S+w*2+30
    y+=h*S+22
sh.save(out)
