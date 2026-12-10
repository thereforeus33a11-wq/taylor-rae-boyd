#!/usr/bin/env python3
"""Build SHEET_for_user.jpg for the consistency study write-up (read-only on every source)."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
L = S + '/layers'
OUT = L + '/SHEET_for_user.jpg'
W = 2000
BG = (246, 245, 243)
INK = (30, 28, 30)
GREEN = (20, 150, 60)
RED = (200, 40, 40)
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FR = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
f_title = ImageFont.truetype(FB, 34)
f_h = ImageFont.truetype(FB, 26)
f_t = ImageFont.truetype(FR, 20)
f_s = ImageFont.truetype(FR, 17)


def load(p):
    return Image.open(p).convert('RGB')


def checker(w, h, s=8):
    a = np.indices((h, w)).sum(0) // s % 2
    c = np.where(a[..., None] == 0, 232, 212).astype(np.uint8)
    return Image.fromarray(np.repeat(c, 3, axis=2))


def on_checker(rgba, maxw, maxh, scale=None):
    im = rgba.convert('RGBA')
    bb = im.getchannel('A').getbbox()
    if bb:
        pad = 6
        bb = (max(bb[0] - pad, 0), max(bb[1] - pad, 0), min(bb[2] + pad, im.width), min(bb[3] + pad, im.height))
        im = im.crop(bb)
    if scale is None:
        scale = min(maxw / im.width, maxh / im.height)
    im = im.resize((max(1, round(im.width * scale)), max(1, round(im.height * scale))),
                   Image.NEAREST if scale > 1.5 else Image.LANCZOS)
    base = checker(im.width, im.height).convert('RGBA')
    base.alpha_composite(im)
    return base.convert('RGB')


def caption(img, text, font=f_s, color=INK):
    d = ImageDraw.Draw(Image.new('RGB', (1, 1)))
    tw = d.textbbox((0, 0), text, font=font)[2]
    h = 26
    c = Image.new('RGB', (max(img.width, tw + 4), img.height + h), BG)
    c.paste(img, (0, h))
    ImageDraw.Draw(c).text((2, 2), text, font=font, fill=color)
    return c


def frame(img, color, t=6):
    c = Image.new('RGB', (img.width + 2 * t, img.height + 2 * t), color)
    c.paste(img, (t, t))
    return c


def row(images, gap=16):
    h = max(i.height for i in images)
    w = sum(i.width for i in images) + gap * (len(images) - 1)
    c = Image.new('RGB', (w, h), BG)
    x = 0
    for i in images:
        c.paste(i, (x, 0))
        x += i.width + gap
    return c


def fit_w(img, w):
    if img.width <= w:
        return img
    return img.resize((w, round(img.height * w / img.width)), Image.LANCZOS)


blocks = []


def heading(text, sub=None):
    h = 44 + (30 if sub else 0)
    c = Image.new('RGB', (W - 60, h), BG)
    d = ImageDraw.Draw(c)
    d.line((0, 2, W - 60, 2), fill=(190, 186, 190), width=2)
    d.text((0, 10), text, font=f_h, fill=INK)
    if sub:
        d.text((0, 44), sub, font=f_t, fill=(70, 66, 70))
    blocks.append(c)


# ---------------- title
t = Image.new('RGB', (W - 60, 92), BG)
d = ImageDraw.Draw(t)
d.text((0, 0), 'Taylor - keeping him consistent: what we tested', font=f_title, fill=INK)
d.text((0, 48), 'Everything here is a TEST COPY (NOT CANON). Nothing in his real pictures was changed.', font=f_t, fill=RED)
blocks.append(t)

# ---------------- 1. layers
heading('1. Your idea: his picture split into separate layers (22 of them)',
        'Put back together, the layers match the original picture to within 1 brightness step on every pixel.')
LY = L + '/A_layers2d/layers/'
tiles = []
for fn, lab in [('15_tee.png', 'tee'), ('16_choker.png', 'choker'), ('17_gloves.png', 'gloves'),
                ('19_boots.png', 'boots'), ('20_hair_front.png', 'hair (front)'), ('21_hair_strand.png', 'long strand')]:
    tiles.append(caption(on_checker(Image.open(LY + fn), 250, 230), lab))
blocks.append(row(tiles, 22))
pier = []
for fn, lab in [('10_p_septum.png', 'septum'), ('09_p_browbar.png', 'brow bar'), ('11_p_vamp_r.png', 'lip stud R'),
                ('12_p_vamp_l.png', 'lip stud L'), ('04_p_helixball_l.png', 'helix ball'), ('05_p_midhoop_l.png', 'helix hoop'),
                ('06_p_lobe_l.png', 'lobe L'), ('08_p_lobe_r.png', 'lobe R'), ('07_p_rim_r.png', 'rim R'), ('13_p_navel.png', 'navel skull')]:
    im = Image.open(LY + fn)
    pier.append(caption(on_checker(im, 140, 120), lab))
blocks.append(caption(row(pier, 14), 'Each piercing is its own small layer (shown enlarged). Made on a test copy that still had the shelved face; it gets redone on his real face.', f_t))

# ---------------- 2. stamp demo
heading('2. A piercing placed from the kit by rule (test copy)',
        'Left: the side view as drawn. Middle: drawn stud erased, kit stud stamped at the rule spot. Right: the same rule on the other side.')
demo = load(L + '/A_layers2d/kit/demo/vampire_stamp_before_after.png')
# the demo has 5 panels; keep panels 1, 3 and 4 (before, after, other-side check)
p_before = demo.crop((364, 22, 704, 412))
p_after = demo.crop((1068, 22, 1408, 412))
p_other = demo.crop((1420, 22, 1760, 412))
sc = 1.55
p = [x.resize((round(x.width * sc), round(x.height * sc)), Image.LANCZOS) for x in (p_before, p_after, p_other)]
blocks.append(row([caption(p[0], 'before (as drawn)'), caption(p[1], 'after: kit stud by rule (only 153 pixels changed)'),
                   caption(p[2], 'other side: rule lands 3 px from the drawn stud')], 30))

# ---------------- 3. 3D anchors
heading('3. Better idea #1: one shared map of where every piece sits (3D anchor map)',
        'Dots = where each piercing should be. Side views: ear pieces within 2 px. Back view: misses by 27-42 px (that drawing puts his head differently).')
OV = L + '/B_proxy3d/overlays/'
hz = []
for fn, lab in [('front_head_zoom.png', 'front'), ('hisleft_head_zoom.png', 'his left side'), ('back_head_zoom.png', 'back (shows the miss)')]:
    im = load(OV + fn)
    im = im.crop((0, 30, im.width, im.height))
    s = 380 / im.height
    hz.append(caption(im.resize((round(im.width * s), 380), Image.LANCZOS), lab))
blocks.append(row(hz, 24))

# ---------------- 4. impression
heading('4. Shirt impression of the nipple piercings (2x zoom of his chest, old chest shape)',
        'Soft point + faint short ridge in the fabric, print bends a hair. No metal, no shine. Green frame = the one we picked.')
FR_OG = load(S + '/venice_help/turnaround/final/clothed_front.png')
IMP = L + '/A_layers2d/impression/'
srcs = [('as drawn now', FR_OG),
        ('barely there', load(IMP + 'front_v2_impression_barely_there_NOT_CANON.png')),
        ('SUBTLE (picked)', load(IMP + 'front_ORIGINALFACE_impression_subtle_NOT_CANON.png')),
        ('visible, tight top', load(IMP + 'front_v2_impression_visible_tight_top_NOT_CANON.png'))]
box = (732, 700, 956, 795)  # chest rows only (identical on both face versions)
cr = []
for lab, im in srcs:
    c = im.crop(box)
    c = c.resize((c.width * 2, c.height * 2), Image.LANCZOS)
    if lab.startswith('SUBTLE'):
        c = frame(c, GREEN)
        cr.append(caption(c, lab, f_t, GREEN))
    else:
        cr.append(caption(frame(c, BG), lab, f_t))
blocks.append(row(cr, 18))

# 1x honesty row + model try + zooms
small = []
for lab, im in srcs:
    c = im.crop((700, 640, 990, 830))
    small.append(caption(c, lab + ' (1x)'))
model = load(L + '/A_layers2d/venice/seedream_impression_1_1664.png').crop((700, 640, 990, 830))
small.append(caption(frame(model, RED, 4), 'image-model try: metal shows, pair mismatched', f_s, RED))
blocks.append(caption(row(small, 14), 'At normal size (1x) the impression is very faint. The image-model try drew metal through the shirt and redrew his face, so it was rejected.', f_t))

# zooms of the subtle points + flat chest issue + proposed spots
zs = []
for (cx, cy), lab in [((765, 747), 'subtle, his right (4x)'), ((921, 747), 'subtle, his left (4x)')]:
    c = srcs[2][1].crop((cx - 34, cy - 24, cx + 34, cy + 24)).resize((272, 192), Image.LANCZOS)
    zs.append(caption(c, lab))
fl = load(L + '/judge_work/flat_apply_4x.png')
fl = fl.crop((0, 0, int(fl.width * 0.667), fl.height))
fl = fl.resize((round(fl.width * 0.62), round(fl.height * 0.62)), Image.LANCZOS)
zs.append(caption(frame(fl, RED, 4), 'old layer on the NEW flat chest: letter ghosts -> must be redone', f_s, RED))
flat = load(S + '/chest_flat/final/clothed_front.png').crop((680, 640, 1006, 830))
dd = ImageDraw.Draw(flat)
for x, y in [(757, 748), (929, 748)]:
    x -= 680
    y -= 640
    dd.ellipse((x - 11, y - 11, x + 11, y + 11), outline=(60, 230, 90), width=2)
zs.append(caption(flat, 'new flat chest (in review): proposed spots, not drawn yet', f_s))
blocks.append(row(zs, 18))

# ---------------- 5. model-only
heading('5. Better idea #2 tested: make the image model itself keep him the same',
        'Asked 15 times to move one lip stud to the right spot, with his own pictures as reference: 0 of 15 came out right.')
C = L + '/C_modelside/tests/A_bites_fix_hisright/crops/_reg_%s.png'
mouths = [('input (stud wrongly on the lip outline)', load(S + '/venice_help/turnaround/vampire_fix/orig/final_clothed_hisright.png').crop((870, 385, 1030, 545))),
          ('the right answer (hand fix)', load(S + '/venice_help/turnaround/final/clothed_hisright.png').crop((870, 385, 1030, 545)))]
for n, lab in [('A1_single_a', 'try: new stud too big, wrong one kept'), ('A2_multi_front_a', 'try with his front as reference: wrong one kept'),
               ('A3_multi_front_closeup_a', 'try with a close-up: no stud added'), ('A5_qwen_single_b', 'other model: drips, septum ring gone')]:
    mouths.append((lab, load(C % n).crop((330, 335, 490, 495))))
mt = []
for i, (lab, im) in enumerate(mouths):
    im = im.resize((240, 240), Image.LANCZOS)
    col = GREEN if i == 1 else (INK if i == 0 else RED)
    mt.append(caption(frame(im, col, 3), lab, f_s, col))
blocks.append(row(mt, 14))

# ---------------- assemble
H = sum(b.height for b in blocks) + 22 * len(blocks) + 60
sheet = Image.new('RGB', (W, H), BG)
y = 30
for b in blocks:
    b = fit_w(b, W - 60)
    sheet.paste(b, (30, y))
    y += b.height + 22
sheet = sheet.crop((0, 0, W, y + 20))
sheet.save(OUT, quality=86, optimize=True)
print(OUT, sheet.size, os.path.getsize(OUT))
