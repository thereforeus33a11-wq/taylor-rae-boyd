import sys, os
from PIL import Image, ImageDraw, ImageFont
import numpy as np
B='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/'
F16='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/'
OUT=sys.argv[1]
S=int(sys.argv[2]) if len(sys.argv)>2 else 2
os.makedirs(OUT,exist_ok=True)
c=Image.open(B+'clothed_v14.png').convert('RGB'); b=Image.open(B+'bare_v14.png').convert('RGB')
face=np.array(Image.open(F16+'front/measure/allowed_mask.png'))>0
chest=np.array(Image.open(F16+'chest/measure/allowed_mask.png'))>0
try:
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',11)
except Exception:
    font=ImageFont.load_default()
def tile(img,x0,y0,w,h):
    cr=img.crop((x0,y0,x0+w,y0+h)).resize((w*S,h*S),Image.NEAREST if S>=3 else Image.LANCZOS)
    # mark excluded masks with diagonal hatch outline
    ov=Image.new('RGBA',cr.size,(0,0,0,0)); d=ImageDraw.Draw(ov)
    for m,col in ((face,(255,0,255,60)),(chest,(0,255,255,50))):
        sub=m[y0:y0+h,x0:x0+w]
        if sub.any():
            # draw boundary pixels
            from scipy import ndimage as ndi
            edge=sub & ~ndi.binary_erosion(sub)
            ys,xs=np.nonzero(edge)
            for yy,xx in zip(ys,xs):
                d.rectangle([xx*S,yy*S,xx*S+S-1,yy*S+S-1],fill=col[:3]+(200,))
    cr=Image.alpha_composite(cr.convert('RGBA'),ov).convert('RGB')
    M=34
    canvas=Image.new('RGB',(cr.width+M,cr.height+M),(255,255,255))
    canvas.paste(cr,(M,M))
    d=ImageDraw.Draw(canvas)
    for xx in range((x0//10+1)*10,x0+w,10):
        px=M+(xx-x0)*S
        L=10 if xx%50==0 else 4
        d.line([(px,M-L),(px,M-1)],fill=(0,0,0))
        if xx%50==0: d.text((px-12,2),str(xx),fill=(200,0,0),font=font)
    for yy in range((y0//10+1)*10,y0+h,10):
        py=M+(yy-y0)*S
        L=10 if yy%50==0 else 4
        d.line([(M-L,py),(M-1,py)],fill=(0,0,0))
        if yy%50==0: d.text((1,py-12),str(yy),fill=(200,0,0),font=font)
    return canvas
cols=[int(v) for v in sys.argv[3].split(',')]
rows=[int(v) for v in sys.argv[4].split(',')]
W=int(sys.argv[5]) if len(sys.argv)>5 else 260
H=int(sys.argv[6]) if len(sys.argv)>6 else 340
for y0 in rows:
    for x0 in cols:
        tc=tile(c,x0,y0,W,H); tb=tile(b,x0,y0,W,H)
        out=Image.new('RGB',(tc.width*2+12,tc.height),(255,255,255))
        out.paste(tc,(0,0)); out.paste(tb,(tc.width+12,0))
        dd=ImageDraw.Draw(out); dd.rectangle([tc.width,0,tc.width+11,tc.height],fill=(255,120,0))
        out.save(os.path.join(OUT,'t_x%04d_y%04d.png'%(x0,y0)))
print('ok')
