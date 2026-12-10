"""Build the two plain-labelled comparison sheets for the user (drive/)."""
import sys
from PIL import Image, ImageDraw, ImageFont
S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
ITEMS = [
    ('Now', f'{S}/fly_closed/final/clothed_front.png'),
    ('Smug', f'{S}/mouth/options/M1/front.png'),
    ('Stuck-up', f'{S}/mouth/options/M2/front.png'),
    ('Bitchy sneer', f'{S}/mouth/options/M3/front.png'),
    ('Taunting', f'{S}/mouth/options/M4/front.png'),
    ('Smug + lighter nose blush', f'{S}/mouth/options/M1B/front.png'),
]
SUB = ['current mouth', 'option 1', 'option 2', 'option 3', 'option 4', 'option 1, blush variant']
BG = (246, 244, 242); INK = (30, 28, 30); GREY = (110, 105, 108)
fb = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 30)
fr = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 20)
imgs = [(n, Image.open(p).convert('RGB')) for n, p in ITEMS]
for _, im in imgs: assert im.size == (1664, 2496)

# faces: face at 2x plus the mouth at 5x
FACE = (720, 250, 960, 530); MOUTH = (798, 438, 886, 486)
fw, fh = (FACE[2]-FACE[0])*2, (FACE[3]-FACE[1])*2
mw, mh = (MOUTH[2]-MOUTH[0])*5, (MOUTH[3]-MOUTH[1])*5
pad, lab = 24, 70
cw, ch = fw, lab + fh + 12 + mh
cols, rows = 3, 2
W = pad + cols*(cw+pad); H = 90 + rows*(ch+pad+10)
sheet = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(sheet)
d.text((pad, 24), 'Taylor\'s mouth: now and the options (face 2x, mouth 5x)', font=fb, fill=INK)
for i, (n, im) in enumerate(imgs):
    x = pad + (i % cols)*(cw+pad); y = 90 + (i//cols)*(ch+pad+10)
    d.text((x, y+4), n, font=fb, fill=INK); d.text((x, y+40), SUB[i], font=fr, fill=GREY)
    sheet.paste(im.crop(FACE).resize((fw, fh), Image.LANCZOS), (x, y+lab))
    sheet.paste(im.crop(MOUTH).resize((mw, mh), Image.LANCZOS), (x+(cw-mw)//2, y+lab+fh+12))
sheet.save(f'{S}/mouth/drive/mouths_faces.jpg', quality=92)

# full body
tw = 400; th = int(2496*tw/1664)
W = pad + 6*(tw+pad); H = 90 + lab + th + pad
sheet = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(sheet)
d.text((pad, 24), 'Taylor full body: now and the options', font=fb, fill=INK)
for i, (n, im) in enumerate(imgs):
    x = pad + i*(tw+pad); y = 90
    d.text((x, y+4), n, font=fb if len(n) < 20 else ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22), fill=INK)
    d.text((x, y+40), SUB[i], font=fr, fill=GREY)
    sheet.paste(im.resize((tw, th), Image.LANCZOS), (x, y+lab))
sheet.save(f'{S}/mouth/drive/mouths_full.jpg', quality=92)
print('ok')
