# sheets.py: crops_after.png (before | after at x6 for every piece, with 2x and 1x insets and a note per piece),
# head_1x.png and head_2x.png (before | after of the head; 2x is about how the phone shows his rig plates).
# usage: python3 sheets.py [--before CANON] [--after FRONT] [--out DIR]
import sys, os, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont
from pd_common import *
ap = argparse.ArgumentParser(); ap.add_argument('--before', default=CANON)
ap.add_argument('--after', default=PD + '/final_proto/front_detailed.png'); ap.add_argument('--out', default=PD + '/final_proto')
a = ap.parse_args()
Bi = Image.open(a.before).convert('RGB'); Ai = Image.open(a.after).convert('RGB')
F = lambda s, b=False: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf' % ('-Bold' if b else ''), s)
fT, fB, fS = F(20, True), F(13, True), F(12)
BG = (30, 28, 32); FG = (235, 232, 236); DIM = (165, 160, 168); ACC = (255, 196, 90)
NOTES = {
 1: ('Septum ring  [model layer]', (816, 416, 860, 450),
     ['round bright-silver tube: stripe on the upper-left', 'of the whole curve, dark core, both dark tips go', 'up into the nostrils, soft shadow below']),
 2: ('Brow barbell, his L  [procedural]', (907, 300, 935, 338),
     ['2 glossy black beads 7.0 px (canon ~6, +17%):', 'glint 10-10:30 o\'clock, deep lower-right, warm', 'bounce, seats face each other, contact shadow']),
 3: ('Vampire bite, his R  [procedural]', (811, 458, 837, 484),
     ['7.2 px glossy bead (canon ~5-6, +20%): crisp', 'glint upper-left, deep lower-right, warm bounce,', 'pink-brown seat + contact shadow; no halo']),
 4: ('Vampire bite, his L  [procedural]', (844, 455, 870, 481),
     ['same bead, size and light as #3 (glint', 'upper-left on both, not mirrored); clear of', 'the lower lip; canon halo removed']),
 5: ('Upper helix ball  [model layer]', (988, 347, 1014, 373),
     ['glossy black ball with a short silver post into', 'the rim on its left (reads as a barbell end);', 'pale halo on the grey removed']),
 6: ('Mid-helix hoop  [model layer]', (980, 372, 1012, 402),
     ['curved gunmetal hoop seen near edge-on: stripe', 'on the lit edge, dark core, darker where it goes', 'through the rim; texture flattened; no halo']),
 7: ('Lobe hoop, his L  [model layer]', (944, 404, 978, 448),
     ['thick gunmetal ring: stripe upper-left, dark core,', 'back arc + dark inner hole; hair strand stays', 'in front; texture flattened; halo removed']),
 8: ('Rim hoop, his R  [model layer]', (678, 396, 708, 428),
     ['thick curved band seen edge-on: stripe bends', 'with the ring, darker at the rim entry; the', 'canon pale halo over the grey removed']),
 9: ('Lobe hoop, his R  [model layer]', (714, 428, 750, 466),
     ['matches #7 (same gauge, dark chrome, light from', 'the upper-left); back arc visible; texture', 'flattened; pale halo over the grey removed']),
 10: ('Navel barbell + skull  [model layer]', (796, 958, 882, 1014),
     ['sculpted skull: domed cranium + crescent glint, cheekbones, deep WARM-black sockets (were teal),',
      '4 teeth with dark gaps, shaded end balls, bar with a light top line, cast shadow below-right;',
      'same 74 x 40 footprint']),
}
Z = 6
def tiles(b):
    w, h = b[2] - b[0], b[3] - b[1]
    out = []
    for im in (Bi, Ai):
        c = im.crop(b); out.append((c.resize((w * Z, h * Z), Image.LANCZOS), c.resize((w * 2, h * 2), Image.LANCZOS), c))
    return out
def cell(n):
    title, b, lines = NOTES[n]; (b6, b2, b1), (a6, a2, a1) = tiles(b)
    W = b6.width * 2 + 18 + max(b2.width, 112) + 8; H = 22 + b6.height + 8 + 16 * len(lines) + 6
    C = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(C)
    d.text((4, 3), '#%d %s' % (n, title), fill=ACC, font=fB)
    C.paste(b6, (0, 22)); C.paste(a6, (b6.width + 6, 22))
    d.text((4, 24), 'before', fill=FG, font=fS); d.text((b6.width + 10, 24), 'after', fill=ACC, font=fS)
    x = b6.width * 2 + 18; y = 22
    for lab, im in (('2x', b2), ('', a2), ('1x', b1), ('', a1)):
        if lab: d.text((x, y), lab + ': before, after', fill=DIM, font=fS); y += 15
        C.paste(im, (x, y)); y += im.height + 4
    y = 22 + b6.height + 6
    for l in lines: d.text((4, y), l, fill=FG, font=fS); y += 16
    return C
rows = [[3, 4, 2], [1, 5, 6], [7, 8, 9], [10]]
R = []
for r in rows:
    cs = [cell(n) for n in r]; W = sum(c.width for c in cs) + 12 * (len(cs) - 1); H = max(c.height for c in cs)
    row = Image.new('RGB', (W, H), BG); x = 0
    for c in cs: row.paste(c, (x, 0)); x += c.width + 12
    R.append(row)
W = max(r.width for r in R) + 20; H = sum(r.height for r in R) + 12 * len(R) + 70
S = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(S)
d.text((10, 8), 'His piercings, dimensional: before (canon) | after (his piercing recipe), x6, with 2x and 1x', fill=FG, font=fT)
d.text((10, 36), 'Light: soft key from the front-above, a touch from image-left (his right): glints at 10-11 o\'clock, shadows lower-right. '
       'Only the 10 piece boxes changed.', fill=DIM, font=fS)
y = 62
for r in R: S.paste(r, (10, y)); y += r.height + 12
S.save(safe_out(a.out + '/crops_after.png'), optimize=True); print('crops_after', S.size)
box = (650, 250, 1050, 520)
for z, name in ((1, 'head_1x.png'), (2, 'head_2x.png')):
    b = Bi.crop(box); f = Ai.crop(box)
    if z > 1: b = b.resize((b.width * z, b.height * z), Image.LANCZOS); f = f.resize((f.width * z, f.height * z), Image.LANCZOS)
    T = Image.new('RGB', (b.width * 2 + 8, b.height + 22), BG); T.paste(b, (0, 22)); T.paste(f, (b.width + 8, 22))
    d = ImageDraw.Draw(T); d.text((4, 4), 'before (%dx)' % z, fill=DIM, font=fB); d.text((b.width + 12, 4), 'after (%dx)' % z, fill=ACC, font=fB)
    T.save(safe_out(a.out + '/' + name), optimize=True); print(name, T.size)
