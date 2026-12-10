import sys, math
sys.path.insert(0, __file__.rsplit('/',1)[0])
from PIL import Image, ImageDraw, ImageFont
import numpy as np
from hem import scan
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FONTB='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def F(n,b=False): return ImageFont.truetype(FONTB if b else FONT, n)
class Sheet:
    def __init__(s, src, box, k):
        s.box=box; s.k=k
        im=Image.open(src).convert('RGB')
        x0,y0,x1,y1=box
        s.img=im.crop(box).resize((int((x1-x0)*k),int((y1-y0)*k)),Image.LANCZOS)
        s.d=ImageDraw.Draw(s.img,'RGBA')
    def P(s,p): return ((p[0]-s.box[0])*s.k, (p[1]-s.box[1])*s.k)
    def line(s,pts,col,w=2,halo=True):
        q=[s.P(p) for p in pts]
        if halo: s.d.line(q,fill=(255,255,255,200),width=w+2,joint='curve')
        s.d.line(q,fill=col,width=w,joint='curve')
    def dashed(s,pts,col,w=2,dash=8):
        q=[s.P(p) for p in pts]
        for (a,b) in zip(q[:-1],q[1:]):
            L=math.hypot(b[0]-a[0],b[1]-a[1]); n=max(1,int(L//dash))
            for i in range(0,n,2):
                t0=i/n; t1=min(1,(i+1)/n)
                s.d.line([(a[0]+(b[0]-a[0])*t0,a[1]+(b[1]-a[1])*t0),(a[0]+(b[0]-a[0])*t1,a[1]+(b[1]-a[1])*t1)],fill=col,width=w)
    def ell(s,c,wh,col,w=2):
        x,y=s.P(c); rx=wh[0]/2*s.k; ry=wh[1]/2*s.k
        s.d.ellipse([x-rx,y-ry,x+rx,y+ry],outline=(255,255,255,220),width=w+2)
        s.d.ellipse([x-rx,y-ry,x+rx,y+ry],outline=col,width=w)
    def dot(s,c,col,r=4):
        x,y=s.P(c); s.d.ellipse([x-r-1,y-r-1,x+r+1,y+r+1],fill=(255,255,255)); s.d.ellipse([x-r,y-r,x+r,y+r],fill=col)
    def cross(s,c,col,r=7):
        x,y=s.P(c)
        for w,cc in ((5,(255,255,255)),(2,col)):
            s.d.line([(x-r,y-r),(x+r,y+r)],fill=cc,width=w); s.d.line([(x-r,y+r),(x+r,y-r)],fill=cc,width=w)
    def text(s,c,t,col=(0,0,0),size=15,anchor='la',off=(0,0),bold=False):
        x,y=s.P(c); x+=off[0]; y+=off[1]
        s.d.text((x,y),t,fill=col,font=F(size,bold),anchor=anchor,stroke_width=3,stroke_fill=(255,255,255))
    def vdim(s,x,y0,y1,col,label,side='r',size=14,tick=6):
        a=s.P((x,y0)); b=s.P((x,y1))
        for w,cc in ((5,(255,255,255)),(2,col)):
            s.d.line([a,b],fill=cc,width=w)
            s.d.line([(a[0]-tick,a[1]),(a[0]+tick,a[1])],fill=cc,width=w)
            s.d.line([(b[0]-tick,b[1]),(b[0]+tick,b[1])],fill=cc,width=w)
        mx=(a[0]+(10 if side=='r' else -10)); my=(a[1]+b[1])/2
        s.d.text((mx,my),label,fill=col,font=F(size,True),anchor='lm' if side=='r' else 'rm',stroke_width=3,stroke_fill=(255,255,255))
    def hdim(s,y,x0,x1,col,label,below=True,size=14,tick=6):
        a=s.P((x0,y)); b=s.P((x1,y))
        for w,cc in ((5,(255,255,255)),(2,col)):
            s.d.line([a,b],fill=cc,width=w)
            s.d.line([(a[0],a[1]-tick),(a[0],a[1]+tick)],fill=cc,width=w)
            s.d.line([(b[0],b[1]-tick),(b[0],b[1]+tick)],fill=cc,width=w)
        s.d.text(((a[0]+b[0])/2,a[1]+(10 if below else -10)),label,fill=col,font=F(size,True),anchor='mt' if below else 'mb',stroke_width=3,stroke_fill=(255,255,255))
def hem_lines(fn, xs, y0, y1, ink=2):
    r=scan(fn.rsplit('/',1)[1], xs, y0, y1)
    xs=[x for x in xs]; tops=[]; bots=[]
    known=[(x,r[x]) for x in xs if r[x] and r[x][1]-r[x][0]>=5]
    kx=np.array([k[0] for k in known]); kt=np.array([k[1][0] for k in known]); kb=np.array([k[1][1] for k in known])
    for x in xs:
        tops.append((x,float(np.interp(x,kx,kt))-ink)); bots.append((x,float(np.interp(x,kx,kb))+ink))
    return tops,bots,known
def compose(main, title, lines, panel_w=470, swatches=None, title_size=20):
    W=main.width+panel_w; H=max(main.height+50, 60+len(lines)*21+ (len(swatches)*26+30 if swatches else 0))
    out=Image.new('RGB',(W,H),(255,255,255)); out.paste(main,(0,50))
    d=ImageDraw.Draw(out)
    d.text((10,12),title,fill=(0,0,0),font=F(title_size,True))
    y=60
    for ln in lines:
        b = ln.startswith('#')
        d.text((main.width+14,y),ln.lstrip('#'),fill=(0,0,0) if not b else (150,0,0),font=F(14,b)); y+=21
    if swatches:
        y+=8; d.text((main.width+14,y),'Colour samples (mean of 3x3 or 5x5 px):',fill=(0,0,0),font=F(14,True)); y+=22
        for lab,rgb in swatches:
            d.rectangle([main.width+14,y,main.width+44,y+20],fill=tuple(rgb),outline=(0,0,0))
            d.text((main.width+52,y+2),f'{lab}  {tuple(rgb)}',fill=(0,0,0),font=F(13)); y+=26
    return out
