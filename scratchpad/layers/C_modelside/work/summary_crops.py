"""Labelled summary crops for the report (all NOT CANON)."""
import glob, os, json, shutil
from PIL import Image, ImageDraw
T = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/layers/C_modelside/tests/'
A = T + 'A_bites_fix_hisright/'; OX, OY = 540, 50
V = {  # my verdicts from the zoom crops + blob measurements (measure_A.json)
 'A1_single_a': 'stud added (2.5x area, 8 px off) + outline ball KEPT', 'A1_single_b': 'stud added (2x, 5 px off) + outline ball KEPT',
 'A1_single_c': 'stud added (2.3x, 6 px off) + outline ball KEPT', 'A2_multi_front_a': 'stud at GT (0.2 px, 1.4x) + outline ball KEPT',
 'A2_multi_front_b': 'stud 3 px off (2x) + outline ball KEPT', 'A2_multi_front_c': 'stud 4 px off (2.4x) + outline ball KEPT',
 'A3_multi_front_closeup_a': 'no stud; outline ball ENLARGED', 'A3_multi_front_closeup_b': 'no stud; outline ball ENLARGED',
 'A3_multi_front_closeup_c': 'no stud; outline ball ENLARGED', 'A4_refsheet_a': 'no stud; outline ball ENLARGED',
 'A4_refsheet_b': 'stud at GT (0.9 px, 2.5x) + outline ball KEPT', 'A5_qwen_single_a': '3 big balls + grey drip; septum ring GONE; ball added on ear',
 'A5_qwen_single_b': 'big ball + grey drip; septum ring GONE', 'A6_qwen_multi_front_a': 'ball + black drip; septum -> nose stud; choker moved 18 px',
 'A6_qwen_multi_front_b': '2 big balls + RED (blood-like) drips + grey blob'}
rows = [('INPUT pre-fix', A + 'inputs/in_side_prefix_640.png', 'labret-like ball on outline, no corner stud'),
        ('GROUND TRUTH hand fix', A + 'inputs/gt_side_fixed_640.png', 'corner stud, clean outline')]
rows += [(k, A + 'crops/_reg_' + k + '.png', v) for k, v in V.items()]
box = (900, 400, 990, 475); s = 3
cw, ch = (box[2]-box[0])*s, (box[3]-box[1])*s; ncol = 4; nrow = (len(rows)+ncol-1)//ncol
W = ncol*(cw+10)+10; H = 30 + nrow*(ch+56)
S = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(S)
d.text((8, 8), 'NOT CANON - layers study C, test A: fix his-right lip stud. Mouth crops x3, outputs registered to the input. 0/15 correct.', fill=(160, 0, 0))
for i, (k, p, v) in enumerate(rows):
    im = Image.open(p).convert('RGB').crop((box[0]-OX, box[1]-OY, box[2]-OX, box[3]-OY)).resize((cw, ch), Image.NEAREST)
    x = 10 + (i % ncol)*(cw+10); y = 30 + (i//ncol)*(ch+56)
    S.paste(im, (x, y+42)); d.text((x, y+2), k, fill=(0, 0, 0)); d.text((x, y+15), v[:42], fill=(0, 0, 160)); d.text((x, y+27), v[42:84], fill=(0, 0, 160))
S.save(A + 'crops/A_summary_mouths_all15.png'); print('A', S.size)
def labelled(src, dst, text):
    im = Image.open(src).convert('RGB'); S = Image.new('RGB', (im.width, im.height+22), 'white'); S.paste(im, (0, 22))
    ImageDraw.Draw(S).text((6, 5), text, fill=(160, 0, 0)); S.save(dst); print(dst.split('/')[-1], S.size)
W2 = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/layers/C_modelside/work/'
labelled(W2 + 'peekB_overview.png', T + 'B_new_view_3q/crops/B_overview.png', 'NOT CANON - test B: turn the front head to 3/4. Top: no refs (B1). Bottom: + profile + piercing close-ups (B2).')
for i in range(3): labelled(W2 + 'peekB_face%d.png' % i, T + 'B_new_view_3q/crops/B_faces_%d.png' % i, 'NOT CANON - test B face crops (input front on the left).')
# (the B zoom and C crops were labelled once in place on the first run; not repeated, to stay idempotent)
