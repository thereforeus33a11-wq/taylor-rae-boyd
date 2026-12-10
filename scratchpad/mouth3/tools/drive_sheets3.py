"""Build the two plain-labelled comparison sheets for the user (mouth3/drive/)."""
from PIL import Image, ImageDraw, ImageFont
S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
ITEMS = [
    ('Now', 'current mouth', f'{S}/fly_closed/final/clothed_front.png'),
    ('Small smirk (last round)', 'closed half-smile', f'{S}/mouth/options/M1/front.png'),
    ('Sly smirk', 'new option 1', f'{S}/mouth3/options/R1/front.png'),
    ('Wide smile', 'new option 2', f'{S}/mouth3/options/R2/front.png'),
    ('Sneer', 'new option 3', f'{S}/mouth3/options/R3/front.png'),
    ('Taunting grin', 'new option 4', f'{S}/mouth3/options/R4/front.png'),
    ('Sly smirk + smiling eyes', 'option 1, eyes variant', f'{S}/mouth3/options/R1E/front.png'),
]
BG = (246, 244, 242); INK = (30, 28, 30); GREY = (110, 105, 108)
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
fb = ImageFont.truetype(FB, 28); fbs = ImageFont.truetype(FB, 22)
fr = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 20)
imgs = [(n, s, Image.open(p).convert('RGB')) for n, s, p in ITEMS]
for *_, im in imgs: assert im.size == (1664, 2496)

FACE = (720, 250, 960, 530); MOUTH = (796, 436, 888, 486)
fw, fh = (FACE[2]-FACE[0])*2, (FACE[3]-FACE[1])*2
mw, mh = (MOUTH[2]-MOUTH[0])*4, (MOUTH[3]-MOUTH[1])*4
pad, lab = 24, 70
cw, ch = fw, lab + fh + 12 + mh
cols = 4; rows = 2
W = pad + cols*(cw+pad); H = 90 + rows*(ch+pad+10)
sheet = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(sheet)
d.text((pad, 24), "Taylor's mouth: now and the new options (face 2x, mouth 4x)", font=fb, fill=INK)
for i, (n, s, im) in enumerate(imgs):
    x = pad + (i % cols)*(cw+pad); y = 90 + (i//cols)*(ch+pad+10)
    d.text((x, y+4), n, font=fb if len(n) < 22 else fbs, fill=INK); d.text((x, y+40), s, font=fr, fill=GREY)
    sheet.paste(im.crop(FACE).resize((fw, fh), Image.LANCZOS), (x, y+lab))
    sheet.paste(im.crop(MOUTH).resize((mw, mh), Image.LANCZOS), (x+(cw-mw)//2, y+lab+fh+12))
sheet.save(f'{S}/mouth3/drive/mouths3_faces.jpg', quality=92)

tw = 400; th = int(2496*tw/1664)
W = pad + len(imgs)*(tw+pad); H = 90 + lab + th + pad
sheet = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(sheet)
d.text((pad, 24), 'Taylor full body: now and the new options', font=fb, fill=INK)
for i, (n, s, im) in enumerate(imgs):
    x = pad + i*(tw+pad); y = 90
    d.text((x, y+4), n, font=fb if len(n) < 20 else fbs, fill=INK); d.text((x, y+40), s, font=fr, fill=GREY)
    sheet.paste(im.resize((tw, th), Image.LANCZOS), (x, y+lab))
sheet.save(f'{S}/mouth3/drive/mouths3_full.jpg', quality=92)
print('ok')
