import sys, os, numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import geom
S=sys.argv[1]; M=sys.argv[2]; s=8
X0,Y0,X1,Y1=898,408,1004,470
im=Image.open(S+'/new_body/detail/v4/T8_E2.png').convert('RGB').crop((X0,Y0,X1,Y1)).resize(((X1-X0)*s,(Y1-Y0)*s),Image.NEAREST)
box=np.array(Image.open(M+'/measure/box.png'))>0
fang=np.array(Image.open(M+'/measure/fangs_T5.png'))>0
ov=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(ov)
P=lambda x,y:((x-X0+0.5)*s,(y-Y0+0.5)*s)
for y in range(Y0,Y1):
    for x in range(X0,X1):
        if not box[y,x]: d.rectangle([P(x,y)[0]-s/2,P(x,y)[1]-s/2,P(x,y)[0]+s/2-1,P(x,y)[1]+s/2-1],fill=(0,0,0,90))
        elif fang[y,x]: d.rectangle([P(x,y)[0]-s/2,P(x,y)[1]-s/2,P(x,y)[0]+s/2-1,P(x,y)[1]+s/2-1],fill=(0,160,255,70))
xs=np.arange(geom.XL,geom.XR+0.01,0.25)
d.line([P(x,geom.yA(x)) for x in xs],fill=(255,255,0,255),width=2)
d.line([P(x,geom.yA(x)-geom.hu(x)) for x in xs],fill=(255,60,160,255),width=2)
d.line([P(x,geom.yA(x)+geom.hd(x)) for x in xs],fill=(255,140,0,255),width=2)
xb=np.arange(geom.XT,geom.XE+0.01,0.25)
d.line([P(x,geom.yB(x)) for x in xb],fill=(0,255,120,255),width=2)
d.line([P(x,geom.ylev(x)) for x in np.arange(905,999,0.5)],fill=(255,255,255,160),width=1)
for x in range(900,1004,10):
    d.text((P(x,Y0)[0],2),str(x),fill=(0,200,255,255))
for y in range(410,470,5):
    d.text((2,P(X0,y)[1]-5),str(y),fill=(0,200,255,255))
d.text((10,(Y1-Y0)*s-60),'yellow: T5 line (MA keeps)  pink: MA upper-lip top  orange: MA lower-lip bottom',fill=(255,255,255,255))
d.text((10,(Y1-Y0)*s-45),'green: MB line  white: level (eye axis)  blue: fang lock  dark: outside mouth box',fill=(255,255,255,255))
Image.alpha_composite(im.convert('RGBA'),ov).convert('RGB').save(M+'/study/geometry_overlay_8x.png')
