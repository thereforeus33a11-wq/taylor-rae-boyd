from PIL import Image, ImageOps, ImageDraw
import numpy as np, sys
O=sys.argv[1]; kind=sys.argv[2]
def load(p,mir,c0,c1,cx):
    im=Image.open(p).convert('L')
    if mir: im=ImageOps.mirror(im)
    s=2405/(c1-c0)
    im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
    a=np.asarray(im).astype(float)
    # place into canvas 1800x2500 with crown at y=10 and cx at 900
    C=np.full((2500,1800),202.0)
    oy=10-int(c0*s); ox=900-int(cx*s)
    h,w=a.shape
    ys=max(0,oy); ye=min(2500,oy+h); xs=max(0,ox); xe=min(1800,ox+w)
    C[ys:ye,xs:xe]=a[ys-oy:ye-oy,xs-ox:xe-ox]
    return C
F=load('fix14/front/%s_v14a.png'%kind,False,10,2415,799)
B=load('fix14/back/%s_v14a.png'%kind,True,26,2436,1664-1-834.5)
# ink lines dark
fi=np.clip((120-F)/80,0,1); bi=np.clip((120-B)/80,0,1)
rgb=np.ones((2500,1800,3))*255
rgb[...,0]-=bi*255   # back ink -> cyan
rgb[...,1]-=fi*255; rgb[...,2]-=fi*255  # front ink red
rgb[...,0]=np.where((fi>0)&(bi>0),255-np.maximum(fi,bi)*255,rgb[...,0])
im=Image.fromarray(np.clip(rgb,0,255).astype('uint8'))
d=ImageDraw.Draw(im)
for y in range(0,2500,100): d.line([(0,y),(1800,y)],fill=(200,200,200)); d.text((2,y),str(y),fill=(0,0,0))
d.line([(900,0),(900,2500)],fill=(180,180,180))
im.save(O+'/overlay_front_back_%s.png'%kind)
im.crop((300,300,1500,1500)).save(O+'/overlay_fb_upper_%s.png'%kind)
