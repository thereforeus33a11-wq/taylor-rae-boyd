from PIL import Image, ImageOps, ImageDraw
import sys
O=sys.argv[1]; kind=sys.argv[2]
def load(p,mir,c0,c1):
    im=Image.open(p).convert('RGB')
    if mir: im=ImageOps.mirror(im)
    s=2405/(c1-c0)
    im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
    return im,s,int(c0*s)-10
Y0,Y1=980,1360
items=[('front her R','fix14/front/%s_v14a.png',0,10,2415,440,620),
('front her L','fix14/front/%s_v14a.png',0,10,2415,1050,1230),
('back her R (mirr)','fix14/back/%s_v14a.png',1,26,2436,380,560),
('back her L (mirr)','fix14/back/%s_v14a.png',1,26,2436,1140,1320),
('herleft near(L)','fix13/herleft/%s_v13.png',0,21,2402,800,1000),
('herright near(R)','fix14/herright/%s_v14a.png',0,21,2402,670,870)]
tiles=[]
for n,p,mir,c0,c1,x0,x1 in items:
    im,s,off=load(p%kind,mir,c0,c1)
    t=im.crop((int(x0*s),Y0+off,int(x1*s),Y1+off))
    d=ImageDraw.Draw(t)
    for y in range(1000,Y1,50): d.line([(0,y-Y0),(t.width,y-Y0)],fill=(0,140,255)); d.text((1,y-Y0+1),str(y),fill=(0,0,0))
    tiles.append((n,t))
W=sum(t.width for n,t in tiles)+10*len(tiles); H=Y1-Y0+16
sh=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(sh); x=0
for n,t in tiles: sh.paste(t,(x,16)); d.text((x+2,2),n,fill=(0,0,0)); x+=t.width+10
sh=sh.resize((sh.width*2,sh.height*2),Image.LANCZOS)
sh.save(O+'/hands_all_%s.png'%kind)
