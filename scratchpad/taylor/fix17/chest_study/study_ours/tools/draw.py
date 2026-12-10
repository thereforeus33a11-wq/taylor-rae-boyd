from PIL import Image, ImageDraw, ImageFont
FB='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; FR='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def font(sz,bold=False): return ImageFont.truetype(FB if bold else FR, sz)
def text(d,xy,s,sz=14,fill=(0,0,0),bold=False,bg=None,pad=2):
    f=font(sz,bold)
    if bg is not None:
        b=d.textbbox(xy,s,font=f); d.rectangle([b[0]-pad,b[1]-pad,b[2]+pad,b[3]+pad],fill=bg)
    d.text(xy,s,font=f,fill=fill)
def dashed(d,p0,p1,fill,width=1,dash=6,gap=4):
    import math
    x0,y0=p0; x1,y1=p1; L=math.hypot(x1-x0,y1-y0)
    if L==0: return
    n=int(L//(dash+gap))+1
    for i in range(n):
        a=i*(dash+gap)/L; b=min((i*(dash+gap)+dash)/L,1)
        d.line([(x0+(x1-x0)*a,y0+(y1-y0)*a),(x0+(x1-x0)*b,y0+(y1-y0)*b)],fill=fill,width=width)
def dot(d,xy,r,fill,outline=(0,0,0)):
    x,y=xy; d.ellipse([x-r,y-r,x+r,y+r],fill=fill,outline=outline)
def dim_v(d,x,y0,y1,label,fill,sz=13,side='r'):
    d.line([(x,y0),(x,y1)],fill=fill,width=2)
    d.line([(x-4,y0),(x+4,y0)],fill=fill,width=2); d.line([(x-4,y1),(x+4,y1)],fill=fill,width=2)
    tx=x+6 if side=='r' else x-6-len(label)*sz*0.6
    text(d,(tx,(y0+y1)/2-sz/2-1),label,sz=sz,fill=fill,bg=(255,255,255))
def dim_h(d,x0,x1,y,label,fill,sz=13,above=True):
    d.line([(x0,y),(x1,y)],fill=fill,width=2)
    d.line([(x0,y-4),(x0,y+4)],fill=fill,width=2); d.line([(x1,y-4),(x1,y+4)],fill=fill,width=2)
    text(d,((x0+x1)/2-len(label)*sz*0.3,y-sz-6 if above else y+5),label,sz=sz,fill=fill,bg=(255,255,255))
