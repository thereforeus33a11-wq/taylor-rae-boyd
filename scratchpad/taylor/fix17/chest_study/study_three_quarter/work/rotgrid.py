import sys, math
from PIL import Image, ImageDraw, ImageFont
U='/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/'
def rot_image(src, ang, c):
    im=Image.open(src).convert('RGB')
    return im.rotate(ang, resample=Image.BICUBIC, center=c)
def to_rot(p, ang, c):
    t=math.radians(ang); dx=p[0]-c[0]; dy=p[1]-c[1]
    return (c[0]+dx*math.cos(t)+dy*math.sin(t), c[1]-dx*math.sin(t)+dy*math.cos(t))
def from_rot(p, ang, c):
    return to_rot(p, -ang, c)
def gridcrop(im, box, scale, out, step=10, label_every=50):
    cr=im.crop(box); w,h=cr.size
    cr=cr.resize((int(w*scale),int(h*scale)), Image.LANCZOS)
    d=ImageDraw.Draw(cr,'RGBA'); f=ImageFont.load_default()
    for X in range(((box[0]+step-1)//step)*step, box[2]+1, step):
        px=(X-box[0])*scale; mj=X%label_every==0
        d.line([(px,0),(px,cr.size[1])], fill=(0,255,255,150 if mj else 55))
        if mj: d.text((px+2,2),str(X),fill=(0,0,0,255),font=f)
    for Y in range(((box[1]+step-1)//step)*step, box[3]+1, step):
        py=(Y-box[1])*scale; mj=Y%label_every==0
        d.line([(0,py),(cr.size[0],py)], fill=(0,255,255,150 if mj else 55))
        if mj: d.text((2,py+2),str(Y),fill=(0,0,0,255),font=f)
    cr.save(out)
if __name__=='__main__':
    src=sys.argv[1]; ang=float(sys.argv[2]); c=tuple(float(v) for v in sys.argv[3].split(','))
    box=tuple(int(v) for v in sys.argv[4].split(',')); scale=float(sys.argv[5]); out=sys.argv[6]
    step=int(sys.argv[7]) if len(sys.argv)>7 else 10
    gridcrop(rot_image(src,ang,c), box, scale, out, step)
