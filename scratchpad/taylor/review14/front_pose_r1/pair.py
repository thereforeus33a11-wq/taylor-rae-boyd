from PIL import Image, ImageDraw, ImageOps
import numpy as np, sys
O=sys.argv[1]; kind=sys.argv[2]; Y0=int(sys.argv[3]); Y1=int(sys.argv[4]); sc=float(sys.argv[5]); out=sys.argv[6]
views=[('front','fix14/front/%s_v14a.png',False,(10,2415)),('back mirr','fix14/back/%s_v14a.png',True,(26,2436)),('herleft v13','fix13/herleft/%s_v13.png',False,(21,2402))]
T=2405
tiles=[]
for name,pat,mir,(c0,c1) in views:
    im=Image.open(pat%kind).convert('RGB')
    if mir: im=ImageOps.mirror(im)
    s=T/(c1-c0)
    im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
    off=int(c0*s)-10  # align crown to y=10
    a=np.asarray(im)
    bg=np.median(a[:20,:20].reshape(-1,3),0); m=np.abs(a.astype(int)-bg).max(2)>40
    cols=np.where(m[int(1000*1):int(1400)].sum(0)>0)[0]
    cx=int((cols.min()+cols.max())/2)
    cx=im.width//2 if name!='front' else 848
    crop=im.crop((cx-450,Y0+off,cx+450,Y1+off))
    tiles.append((name,crop))
W=900*3; Hh=Y1-Y0
sh=Image.new('RGB',(W,Hh+20),'white')
for i,(n,t) in enumerate(tiles): sh.paste(t,(i*900,20))
d=ImageDraw.Draw(sh)
for y in range((Y0//50+1)*50,Y1,50):
    yy=20+y-Y0
    d.line([(0,yy),(W,yy)],fill=(255,0,0) if y%250==0 else (0,110,255),width=1)
    d.text((2,yy-11),str(y),fill=(0,0,0))
for i,(n,t) in enumerate(tiles):
    d.text((i*900+40,4),n+' '+kind,fill=(0,0,0))
    for x in range(0,900,50): d.line([(i*900+x,20),(i*900+x,24)],fill=(0,0,0))
sh=sh.resize((int(W*sc),int((Hh+20)*sc)),Image.LANCZOS)
sh.save(out)
