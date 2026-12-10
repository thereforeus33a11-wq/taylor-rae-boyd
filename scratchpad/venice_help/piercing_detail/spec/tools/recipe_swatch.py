# Recipe swatch: a 7 px black-gloss ball and a 6 px dark-chrome tube on canon skin, painted at 8x, shown at 6x/2x/1x.
# Also prints the section-5 metrics for the ball so the targets are known to be reachable at 1x.
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
OUT='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/piercing_detail/spec/recipe_swatch.png'
S=8; W,H=40,24          # 1x canvas 40x24 px
SK=(0xE3,0xC2,0xB9)
def H2(h): return tuple(int(h[i:i+2],16) for i in (1,3,5))
def ball(img,cx,cy,d,lit,core,dark,refl,outl,cshadow):
    # all coords in 1x px; painted on the 8x image
    big=img; r=d/2*S; X=cx*S; Y=cy*S
    yy,xx=np.mgrid[0:big.shape[0],0:big.shape[1]]+0.5
    # contact shadow: offset disc down-right, soft
    m=np.hypot(xx-(X+0.6*S),yy-(Y+0.9*S))<r+0.9*S
    sh=Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6*S))
    a=np.asarray(sh)[...,None]/255*0.9
    big[:]=big*(1-a)+np.array(cshadow)*a
    rr=np.hypot(xx-X,yy-Y); inside=rr<r
    # light axis toward 10:30 (up-left)
    lx,ly=-0.6,-0.8; t=((xx-X)*lx+(yy-Y)*ly)/r   # +1 lit .. -1 shadow
    c=np.where(t[...,None]>0.15,np.array(lit),np.where(t[...,None]<-0.35,np.array(dark),np.array(core))).astype(float)
    # soft 1px blend between steps
    img2=Image.fromarray(np.clip(c,0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.5*S))
    c=np.asarray(img2).astype(float)
    # reflected crescent at 4-7 o'clock
    ang=np.degrees(np.arctan2(yy-Y,xx-X))   # 0 = right, 90 = down
    cres=(rr>r-0.20*d*S)&(rr<r-0.07*d*S)&(ang>30)&(ang<150)
    c[cres]=refl
    # specular: oval at 10:30, 28% of d, inset
    sx,sy=X-0.27*d*S,Y-0.27*d*S
    sp=(((xx-sx)/(0.16*d*S))**2+((yy-sy)/(0.12*d*S))**2)<1
    c[sp]=(255,255,255)
    big[inside]=c[inside]
    ol=(rr>=r-0.13*d*S)&(rr<r+0.02*d*S)
    big[ol]=outl
def tube(img,y0,x0,x1,w,cols):
    # horizontal tube, bands from top (lit) to bottom: outline, lit, stripe, core, shadow, refl, outline
    fr=[0.14,0.14,0.20,0.24,0.10,0.08,0.10]
    yy=y0*S
    for f,cc in zip(fr,cols):
        h=f*w*S; img[int(yy):int(yy+h),int(x0*S):int(x1*S)]=cc; yy+=h
big=np.zeros((H*S,W*S,3))+SK
ball(big,9,10,7,H2('#4A3D42'),H2('#221717'),H2('#0B0607'),H2('#6E4F54'),H2('#120707'),H2('#C69891'))
tube(big,7,20,36,6,[H2('#140C0D'),H2('#9C959B'),H2('#F2F0F3'),H2('#2A2225'),H2('#5F575C'),H2('#7E686B'),H2('#140C0D')])
# tube contact shadow below
big[int(13.2*S):int(14.2*S),20*S:36*S]=big[int(13.2*S):int(14.2*S),20*S:36*S]*0.4+np.array(H2('#C69891'))*0.6
hi=Image.fromarray(np.clip(big,0,255).astype(np.uint8))
x1=hi.resize((W,H),Image.BOX)       # 1x
x2=x1.resize((W*2,H*2),Image.LANCZOS)
x6=hi.resize((W*6,H*6),Image.LANCZOS)
# metrics at 1x on the ball (centre 9,10; r=3.5)
L=np.asarray(x1).astype(float)@[0.299,0.587,0.114]
yy,xx=np.mgrid[0:H,0:W]+0.5; X=xx-9; Y=yy-10; r=np.hypot(X,Y)
ins=r<=3.0; ul=(X+Y)<0; lr=(X+Y)>0; ring=(r>4.0)&(r<5.7); far=(r>8)&(r<11)&(xx<18)
print('1x ball: max %.0f  UL-LR inside %+.0f  halo %+.0f  contact LR-UL ring %+.0f'%(L[ins].max(),L[ins&ul].mean()-L[ins&lr].mean(),L[ring].mean()-np.median(L[far]),L[ring&lr].mean()-L[ring&ul].mean()))
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',13)
sheet=Image.new('RGB',(W*6+W*2+W+60,H*6+58),(30,28,32)); d=ImageDraw.Draw(sheet)
sheet.paste(x6,(10,44)); sheet.paste(x2,(W*6+25,44)); sheet.paste(x1,(W*6+W*2+40,44))
d.text((10,4),'Recipe swatch (not canon): 7 px black-gloss ball,',fill=(230,230,230),font=f); d.text((10,22),'6 px dark-chrome tube band order.  x6 | 2x | 1x',fill=(230,230,230),font=f)
sheet.save(OUT,optimize=True); print(OUT,sheet.size)
