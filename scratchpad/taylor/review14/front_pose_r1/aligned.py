from PIL import Image, ImageOps, ImageDraw
import numpy as np, sys
O=sys.argv[1]; kind=sys.argv[2]; X0,Y0,X1,Y1=map(int,sys.argv[3:7]); sc=float(sys.argv[8]) if len(sys.argv)>8 else 1
def load(p,mir,c0,c1,cx):
    im=Image.open(p).convert('RGB')
    if mir: im=ImageOps.mirror(im)
    s=2405/(c1-c0)
    im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
    C=Image.new('RGB',(1800,2500),(202,202,202))
    C.paste(im,(900-int(cx*s),10-int(c0*s)))
    return C
F=load('fix14/front/%s_v14a.png'%kind,False,10,2415,799)
B=load('fix14/back/%s_v14a.png'%kind,True,26,2436,1664-1-834.5)
tiles=[F.crop((X0,Y0,X1,Y1)),B.crop((X0,Y0,X1,Y1))]
W=X1-X0;H=Y1-Y0
sh=Image.new('RGB',(2*W+10,H),'white')
for i,t in enumerate(tiles):
    d=ImageDraw.Draw(t)
    for x in range((X0//50+1)*50,X1,50):
        d.line([(x-X0,0),(x-X0,H)],fill=(255,0,255) if x==900 else (0,140,255),width=1); d.text((x-X0+2,2),str(x),fill=(0,0,0))
    for y in range((Y0//50+1)*50,Y1,50):
        d.line([(0,y-Y0),(W,y-Y0)],fill=(0,140,255),width=1); d.text((2,y-Y0+2),str(y),fill=(0,0,0))
    sh.paste(t,(i*(W+10),0))
if sc!=1: sh=sh.resize((int(sh.width*sc),int(sh.height*sc)),Image.LANCZOS)
sh.save(sys.argv[7])
