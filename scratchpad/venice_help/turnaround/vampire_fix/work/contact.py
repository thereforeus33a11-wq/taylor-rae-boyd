"""contact.py before|after OUT.png : x4 mouth crops of every view (same boxes both times)."""
import sys
from PIL import Image, ImageDraw, ImageFont

VH = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help'
VF = VH + '/turnaround/vampire_fix'
FIN = VH + '/turnaround/final'
mode, out = sys.argv[1], sys.argv[2]
side = (lambda v: f'{VF}/orig/final_clothed_{v}.png') if mode == 'before' else (lambda v: f'{FIN}/clothed_{v}.png')

TILES = [
    ('canon front (him_front_Apose)', VH + '/him/him_front_Apose.png', (790, 430, 890, 510),
     'both studs, black, ~7 px, under lower lip inside each corner; his-left glint, pale halo'),
    ('older casual (report only)', VH + '/him/him_front_casual.png', (1034, 562, 1166, 668),
     'both studs, inside each corner; glints on both (older image)'),
    ('final/clothed_front', FIN + '/clothed_front.png', (790, 430, 890, 510),
     'pixel-identical to canon: both studs'),
    ('final/clothed_hisleft', side('hisleft'), (660, 425, 760, 505),
     {'before': 'near stud 6 px, no glint, weak halo, a bit low/behind corner; + ball ON the outline (reads as labret)',
      'after': 'near (his left) stud = canon stud: 7 px, glint upper right, halo; outline ball removed'}[mode]),
    ('final/clothed_back', FIN + '/clothed_back.png', (780, 430, 880, 510),
     'no mouth in view (nape): nothing to show'),
    ('final/clothed_hisright', side('hisright'), (895, 405, 995, 485),
     {'before': 'NO near (his right) stud; only a ball ON the outline in the lip-chin fold (reads as labret)',
      'after': 'near (his right) stud = canon stud: 7 px, dim sheen, halo, under lower lip by corner; outline ball removed'}[mode]),
]
K = 4
TW, TH = 400, 320
CAP = 70
fb = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf', 17)
fr = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Medium.otf', 13)
cols, rows = 3, 2
S = Image.new('RGB', (cols * (TW + 10) + 10, 50 + rows * (TH + CAP + 10)), (245, 245, 245))
d = ImageDraw.Draw(S)
d.text((10, 12), f'Vampire bites (lip studs), mouth crops x{K}: {mode.upper()}', font=fb, fill=(20, 20, 20))


def wrap(t, n=58):
    out, line = [], ''
    for w in t.split():
        if len(line) + len(w) + 1 > n:
            out.append(line); line = w
        else:
            line = (line + ' ' + w).strip()
    out.append(line)
    return '\n'.join(out)


for i, (lab, p, box, note) in enumerate(TILES):
    c = Image.open(p).convert('RGB').crop(box).resize((TW, TH), Image.LANCZOS)
    x = 10 + (i % cols) * (TW + 10); y = 50 + (i // cols) * (TH + CAP + 10)
    S.paste(c, (x, y))
    d.text((x, y + TH + 4), lab, font=fb, fill=(20, 20, 20))
    d.multiline_text((x, y + TH + 25), wrap(note), font=fr, fill=(60, 60, 60), spacing=2)
S.save(out)
print(out, S.size)
