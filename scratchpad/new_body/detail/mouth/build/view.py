# view sheets: base | MA | MB at 1x, 2x, 4x (Lanczos) and 8x (nearest)
import sys, os, numpy as np
from PIL import Image
D = sys.argv[1]
base = Image.open(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'v3', 'T7_E2.png')).convert('RGB')
ims = [base] + [Image.open(os.path.join(D, 'mouth_%s.png' % n)).convert('RGB') for n in ('MA', 'MB')]
def sheet(name, box, s, R):
    w, h = box[2] - box[0], box[3] - box[1]
    sh = Image.new('RGB', (w * s * 3 + 16, h * s), (40, 40, 40))
    for i, im in enumerate(ims):
        sh.paste(im.crop(box).resize((w * s, h * s), R), (i * (w * s + 8), 0))
    sh.save(os.path.join(D, name))
sheet('v_1x.png', (760, 200, 1180, 560), 1, Image.NEAREST)
sheet('v_2x.png', (850, 300, 1070, 510), 2, Image.LANCZOS)
sheet('v_4x.png', (896, 406, 1004, 472), 4, Image.LANCZOS)
sheet('v_8x.png', (902, 412, 1000, 466), 8, Image.NEAREST)
sheet('v_8xL.png', (902, 414, 951, 466), 8, Image.NEAREST)
sheet('v_8xR.png', (950, 414, 1000, 462), 8, Image.NEAREST)
# full figure small
w = 900; h = int(2903 * w / 1936)
sh = Image.new('RGB', (w * 3 + 16, 420), (40, 40, 40))
for i, im in enumerate(ims):
    sm = im.resize((w, h), Image.LANCZOS).crop((300, 60, 600, 480))
    sh.paste(sm.resize((300 * 3 // 1, 420), Image.LANCZOS) if False else sm, (i * (300 + 8), 0))
sh.crop((0, 0, 3 * 308, 420)).save(os.path.join(D, 'v_full900_head.png'))
