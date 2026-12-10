"""Build test inputs (read-only sources; writes only under layers/C_modelside/tests)."""
from PIL import Image
import os
S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/'
T = S + 'venice_help/turnaround/'
OUT = S + 'layers/C_modelside/tests/'
L = lambda p: Image.open(p).convert('RGB')
front = L(T + 'final/clothed_front.png')                    # == canon him_front_Apose.png (OG face, AU)
hr_pre = L(T + 'vampire_fix/orig/final_clothed_hisright.png')  # his-right BEFORE the PIL vampire fix
hr_fix = L(T + 'final/clothed_hisright.png')                # his-right AFTER (ground truth)
hl = L(T + 'final/clothed_hisleft.png')
BOX_HR = (540, 50, 1180, 690)    # same head box the v2 his-right job used
BOX_FR = (520, 50, 1160, 690)
BOX_HL = (480, 50, 1120, 690)
up = lambda im, box, k=2: im.crop(box).resize(((box[2]-box[0])*k, (box[3]-box[1])*k), Image.LANCZOS)
A = OUT + 'A_bites_fix_hisright/inputs/'
up(hr_pre, BOX_HR).save(A + 'in_side_prefix_1280.png')
hr_pre.crop(BOX_HR).save(A + 'in_side_prefix_640.png')
hr_fix.crop(BOX_HR).save(A + 'gt_side_fixed_640.png')
up(front, BOX_FR).save(A + 'ref_front_1280.png')
mouth = front.crop((780, 430, 900, 500)).resize((720, 420), Image.LANCZOS); mouth.save(A + 'ref_mouth_closeup_720x420.png')
sheet = Image.new('RGB', (2560, 1280), (190, 190, 190)); sheet.paste(up(hr_pre, BOX_HR), (0, 0)); sheet.paste(up(front, BOX_FR), (1280, 0))
sheet.save(A + 'in_refsheet_side_front_2560x1280.png')
B = OUT + 'B_new_view_3q/inputs/'
up(front, BOX_FR).save(B + 'in_front_1280.png')
up(hl, BOX_HL).save(B + 'ref_hisleft_profile_1280.png')
# accessory close-up sheet from the canon front, no text
bg = (188, 188, 188); tiles = [((945, 330, 1025, 450), 4), ((665, 370, 765, 470), 4), ((895, 290, 945, 345), 5), ((795, 445, 885, 490), 5), ((812, 412, 872, 462), 5)]
ims = [front.crop(b).resize(((b[2]-b[0])*k, (b[3]-b[1])*k), Image.LANCZOS) for b, k in tiles]
W = 1280; H = 1280; cs = Image.new('RGB', (W, H), bg)
cs.paste(ims[0], (20, 20)); cs.paste(ims[1], (380, 20)); cs.paste(ims[2], (800, 20)); cs.paste(ims[3], (20, 520)); cs.paste(ims[4], (520, 800))
cs.save(B + 'ref_piercing_closeups_1280.png')
for p in sorted(os.listdir(A)) + sorted(os.listdir(B)): print(p)
print([i.size for i in ims])
