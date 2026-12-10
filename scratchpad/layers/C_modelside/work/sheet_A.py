"""Crop sheet for test A: per row = one image (input, ground truth, each output registered to the input).
Columns: head thumbnail, mouth x4, septum x4, ear pieces x3. Grid ticks every 10 frame px."""
import glob, os, sys
from PIL import Image, ImageDraw
C = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/layers/C_modelside/tests/A_bites_fix_hisright/'
OX, OY = 540, 50
rows = [('INPUT (pre-fix)', C + 'inputs/in_side_prefix_640.png'), ('GROUND TRUTH (hand fix)', C + 'inputs/gt_side_fixed_640.png')]
pat = sys.argv[1] if len(sys.argv) > 1 else '*'
rows += [(os.path.basename(p)[5:-4], p) for p in sorted(glob.glob(C + 'crops/_reg_' + pat + '.png'))]
COLS = [((560, 60, 1160, 660), 0.3), ((905, 410, 985, 470), 4), ((950, 385, 995, 425), 4), ((725, 350, 810, 425), 3)]
def zoom(im, box, s):
    b = (box[0]-OX, box[1]-OY, box[2]-OX, box[3]-OY); c = im.crop(b)
    c = c.resize((int(c.width*s), int(c.height*s)), Image.NEAREST if s >= 1 else Image.LANCZOS)
    if s >= 1:
        d = ImageDraw.Draw(c)
        for x in range((box[0]//10+1)*10, box[2], 10): X = (x-box[0])*s; d.line([(X, 0), (X, 4)], fill=(0, 140, 255))
        for y in range((box[1]//10+1)*10, box[3], 10): Y = (y-box[1])*s; d.line([(0, Y), (4, Y)], fill=(0, 140, 255))
    return c
cells = [[zoom(Image.open(p).convert('RGB'), b, s) for b, s in COLS] for _, p in rows]
cw = [max(r[i].width for r in cells) for i in range(len(COLS))]; rh = [max(c.height for c in r) for r in cells]
W = 190 + sum(cw) + 8*len(cw); H = sum(rh) + 8*len(rh) + 20
S = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(S); y = 20
d.text((4, 4), 'Test A, his-right vampire-bite fix (NOT CANON study crops). Cols: head, mouth x4, septum x4, ear x3. Ticks = 10 px.', fill=(0, 0, 0))
for (name, _), r, h in zip(rows, cells, rh):
    d.text((4, y + 4), name, fill=(0, 0, 0)); x = 190
    for c, w in zip(r, cw): S.paste(c, (x, y)); x += w + 8
    y += h + 8
out = C + 'crops/A_sheet_' + (pat.replace('*', 'all')) + '.png'; S.save(out); print(out, S.size)
