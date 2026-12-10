from PIL import Image, ImageDraw, ImageFont
T = Image.open('../../tall5/T5.png').convert('RGB'); C = Image.open('../cand_B.png').convert('RGB')
try:
    F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 26)
except Exception:
    F = ImageFont.load_default()
rows = [('Face (freckles + flush on T5 pixels; eyes untouched)', (840, 230, 1100, 520), 2.2),
        ('Shoulder / arm (image-right arm)', (1180, 640, 1800, 1180), 1.0),
        ('Abdomen (between tee hem and belt)', (680, 1035, 1220, 1205), 1.6),
        ('Hands (left | right)', None, 1.3)]
panels = []
for title, box, z in rows:
    if box is None:
        def pair(A):
            a = A.crop((150, 1150, 480, 1460)); b = A.crop((1440, 1150, 1800, 1460))
            P = Image.new('RGB', (a.width + b.width + 8, 310), (12, 12, 12)); P.paste(a, (0, 0)); P.paste(b, (a.width + 8, 0)); return P
        a, c = pair(T), pair(C)
    else:
        a, c = T.crop(box), C.crop(box)
    w, h = int(a.width * z), int(a.height * z)
    a = a.resize((w, h), Image.LANCZOS); c = c.resize((w, h), Image.LANCZOS)
    P = Image.new('RGB', (2 * w + 30, h + 80), (28, 28, 30)); d = ImageDraw.Draw(P)
    d.text((10, 8), title, font=F, fill=(240, 240, 240))
    P.paste(a, (10, 70)); P.paste(c, (w + 20, 70))
    d.text((14, 40), 'T5 (before)', font=F, fill=(255, 210, 90)); d.text((w + 24, 40), 'cand_B (after)', font=F, fill=(120, 220, 255))
    panels.append(P)
Wd = max(p.width for p in panels); Hd = sum(p.height for p in panels) + 10 * len(panels)
S = Image.new('RGB', (Wd, Hd), (20, 20, 22)); y = 0
for p in panels: S.paste(p, ((Wd - p.width) // 2, y)); y += p.height + 10
S.save('../cand_B_crops.jpg', quality=90)
print(S.size)
