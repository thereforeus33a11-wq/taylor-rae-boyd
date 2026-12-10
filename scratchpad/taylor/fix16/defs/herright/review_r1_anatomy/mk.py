import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
T = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
HR = T + '/fix16/defs/herright'
OUT = HR + '/review_r1_anatomy'
B14 = Image.open(T + '/fix14/herright/bare_v14.png').convert('RGB')
C14 = Image.open(T + '/fix14/herright/clothed_v14.png').convert('RGB')
B16 = Image.open(HR + '/bare_v16defs.png').convert('RGB')
C16 = Image.open(HR + '/clothed_v16defs.png').convert('RGB')
REG = HR + '/census/reg/'
def reg(n):
    return Image.open(REG + n + '_warped_ref.png').convert('RGB')

try:
    FONT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 14)
except Exception:
    FONT = ImageFont.load_default()

def crop(im, box, s, resample=Image.LANCZOS):
    c = im.crop(box)
    return c.resize((int(c.width * s), int(c.height * s)), resample)

def enh(im, box, s, gain=2.0):
    a = np.asarray(im.crop(box)).astype(float)
    m = a.mean(axis=(0, 1), keepdims=True)
    a = np.clip((a - m) * gain + m, 0, 255).astype(np.uint8)
    c = Image.fromarray(a)
    return c.resize((int(c.width * s), int(c.height * s)), Image.LANCZOS)

def diffimg(a, b, box, s, amp=6):
    x = np.asarray(a.crop(box)).astype(int); y = np.asarray(b.crop(box)).astype(int)
    d = np.abs(x - y).sum(2)
    d = np.clip(d * amp, 0, 255).astype(np.uint8)
    base = (np.asarray(a.crop(box).convert('L')).astype(float) * 0.35).astype(np.uint8)
    rgb = np.stack([np.maximum(base, d), base, base], 2)
    c = Image.fromarray(rgb)
    return c.resize((int(c.width * s), int(c.height * s)), Image.NEAREST)

def sheet(panels, labels, path, pad=6):
    W = sum(p.width for p in panels) + pad * (len(panels) + 1)
    H = max(p.height for p in panels) + 24 + pad
    S = Image.new('RGB', (W, H), (40, 40, 40))
    d = ImageDraw.Draw(S)
    x = pad
    for p, l in zip(panels, labels):
        S.paste(p, (x, 24))
        d.text((x + 2, 4), l, fill=(255, 255, 0), font=FONT)
        x += p.width + pad
    S.save(path)
    print(path, S.size)
