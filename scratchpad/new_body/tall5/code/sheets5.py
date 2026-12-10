import sys
from PIL import Image, ImageDraw, ImageFont
S=sys.argv[1]
def font(sz):
    for p in ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf','/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf']:
        try: return ImageFont.truetype(p,sz)
        except Exception: pass
    return ImageFont.load_default()
BG=(22,20,28)
# --- tall_compare: native pixels, same head size (head is pixel-identical; skull top at y~159 in both)
t0=Image.open(f'{S}/test/T0.png').convert('RGB'); t5=Image.open(f'{S}/tall5/T5.png').convert('RGB')
H=max(t0.height,t5.height); top=110; gap=40
W=t0.width+t5.width+gap*3
c=Image.new('RGB',(W,H+top+gap),BG)
c.paste(t0,(gap,top)); c.paste(t5,(gap*2+t0.width,top))
d=ImageDraw.Draw(c); f=font(64)
d.text((gap+20,25),'Before (about 7 heads)',font=f,fill=(235,235,235))
d.text((gap*2+t0.width+20,25),'Now (8 heads, 6\'1")',font=f,fill=(235,235,235))
s=1500/c.height; c=c.resize((round(c.width*s),1500),Image.LANCZOS)
c.save(f'{S}/drive/tall_compare.jpg',quality=90)
# --- lineup5: reader r1's pack (pixel-identical across readers per t5_key.json)
key={'Taylor':'78d49','Decoy 1':'7bsek','Decoy 2':'5rdcy','Decoy 4':'xjnt6','Decoy 7':'d3sps'}
tw,th=416,624; top=50; pad=10
L=Image.new('RGB',(pad+(tw+pad)*5,top+th+pad),BG); d=ImageDraw.Draw(L); f=font(26)
for i,(lab,code) in enumerate(key.items()):
    im=Image.open(f'{S}/packs/t5/r1/{code}.png').convert('RGB').resize((tw,th),Image.LANCZOS)
    x=pad+i*(tw+pad); L.paste(im,(x,top)); d.text((x+8,12),lab,font=f,fill=(235,235,235))
L.save(f'{S}/drive/lineup5.jpg',quality=90)
print(Image.open(f'{S}/drive/tall_compare.jpg').size, L.size)
