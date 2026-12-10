from PIL import Image, ImageDraw, ImageFont
import numpy as np
U='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
FD='/usr/share/fonts/truetype/dejavu/'
def F(s=18,bold=False): return ImageFont.truetype(FD+('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf'),s)
def txt(d,xy,s,size=18,fill=(255,255,255),bold=False,stroke=3,sf=(0,0,0),anchor='la'):
    d.text(xy,s,font=F(size,bold),fill=fill,stroke_width=stroke,stroke_fill=sf,anchor=anchor)
class Crop:
    def __init__(self,src,box,scale,resample=Image.LANCZOS,rotate=None):
        im=Image.open(U+src).convert('RGB') if not src.startswith('/') else Image.open(src).convert('RGB')
        self.box=box; self.s=scale
        x0,y0,x1,y1=box
        self.im=im.crop(box).resize(((x1-x0)*scale,(y1-y0)*scale),resample)
        self.d=ImageDraw.Draw(self.im,'RGBA')
    def P(self,p): return ((p[0]-self.box[0])*self.s,(p[1]-self.box[1])*self.s)
    def line(self,pts,fill,width=3,dash=None):
        Q=[self.P(p) for p in pts]
        if dash:
            for a,b in zip(Q[:-1],Q[1:]):
                L=np.hypot(b[0]-a[0],b[1]-a[1]); n=max(1,int(L/dash))
                for i in range(0,n,2):
                    t0=i/n; t1=min(1,(i+1)/n)
                    self.d.line([(a[0]+(b[0]-a[0])*t0,a[1]+(b[1]-a[1])*t0),(a[0]+(b[0]-a[0])*t1,a[1]+(b[1]-a[1])*t1)],fill=fill,width=width)
        else:
            self.d.line(Q,fill=fill,width=width,joint='curve')
    def dot(self,p,r=6,fill=(255,0,0),outline=(0,0,0)):
        x,y=self.P(p); self.d.ellipse([x-r,y-r,x+r,y+r],fill=fill,outline=outline,width=2)
    def box_(self,c,w,h,fill=None,outline=(0,255,0),width=3):
        x,y=self.P((c[0]-w/2,c[1]-h/2)); X,Y=self.P((c[0]+w/2,c[1]+h/2))
        self.d.rectangle([x,y,X,Y],outline=outline,width=width,fill=fill)
    def text(self,p,s,size=18,fill=(255,255,255),bold=False,anchor='la',off=(0,0)):
        x,y=self.P(p); txt(self.d,(x+off[0],y+off[1]),s,size,fill,bold,anchor=anchor)
def header(w,lines,size=22,bg=(20,20,20),pad=10):
    h=pad*2+int(size*1.35)*len(lines)
    im=Image.new('RGB',(w,h),bg); d=ImageDraw.Draw(im)
    for i,l in enumerate(lines):
        d.text((pad,pad+i*int(size*1.35)),l,font=F(size if i==0 else size-4,i==0),fill=(255,255,255))
    return im
def stack(ims,bg=(20,20,20),gap=8):
    w=max(i.width for i in ims); h=sum(i.height for i in ims)+gap*(len(ims)-1)
    out=Image.new('RGB',(w,h),bg); y=0
    for i in ims: out.paste(i,(0,y)); y+=i.height+gap
    return out
def hstack(ims,bg=(20,20,20),gap=8):
    h=max(i.height for i in ims); w=sum(i.width for i in ims)+gap*(len(ims)-1)
    out=Image.new('RGB',(w,h),bg); x=0
    for i in ims: out.paste(i,(x,0)); x+=i.width+gap
    return out
def swatches(items,w=1440,cols=4,size=18,bg=(20,20,20)):
    rows=(len(items)+cols-1)//cols; cw=w//cols; rh=56
    im=Image.new('RGB',(w,rows*rh+10),bg); d=ImageDraw.Draw(im)
    for i,(name,rgb,box) in enumerate(items):
        r,c=divmod(i,cols); x=c*cw+10; y=r*rh+8
        d.rectangle([x,y,x+44,y+44],fill=tuple(rgb),outline=(255,255,255))
        d.text((x+52,y+2),name,font=F(size-3,True),fill=(255,255,255))
        d.text((x+52,y+24),'%s #%02X%02X%02X  box %s'%(tuple(rgb),*rgb,box),font=F(size-6),fill=(210,210,210))
    return im
