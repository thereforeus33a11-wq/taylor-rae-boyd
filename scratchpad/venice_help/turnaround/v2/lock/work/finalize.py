import numpy as np, shutil
from PIL import Image, ImageDraw, ImageFont
V2 = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/turnaround/v2'
CANON = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/him/him_front_Apose.png'
new = Image.open('s5_throat.png').convert('RGB')
can = Image.open(CANON).convert('RGB')
assert new.size == can.size == (1664, 2496), (new.size, can.size)
new.save(V2 + '/final/clothed_front_v2.png', optimize=False)
a = np.asarray(can).astype(int); b = np.asarray(new).astype(int)
d = np.abs(a - b).max(2)
ys, xs = np.nonzero(d > 0)
bbox = (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))
n = int(len(xs))
# proof: every pixel outside the bbox is identical; body below the neck (y > bbox bottom) identical
outside = d.copy(); outside[bbox[1]:bbox[3]+1, bbox[0]:bbox[2]+1] = 0
assert outside.max() == 0
below_neck_identical = bool((d[bbox[3]+1:] == 0).all())
F = lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', s)
M = np.zeros(d.shape + (3,), np.uint8)
dim = (np.asarray(can).astype(np.float32)*0.18).astype(np.uint8)   # faint canon underlay for orientation
M[:] = dim
M[d > 0] = (255, 255, 255)
mi = Image.fromarray(M); dr = ImageDraw.Draw(mi)
x0, y0, x1, y1 = bbox
dr.rectangle((x0-4, y0-4, x1+4, y1+4), outline=(255, 40, 40), width=4)
txt = [f'changed pixels vs canon: {n:,} (white)',
       f'changed bounding box: x {x0}-{x1}, y {y0}-{y1}',
       'everything outside the red box is pixel-identical to the canon',
       f'body below y {y1}: identical = {below_neck_identical}']
for i, t in enumerate(txt):
    dr.text((40, 1700 + i*44), t, fill=(255, 220, 220), font=F(30))
mi.save(V2 + '/final/_front_v2_diffmask.png')
# before / after sheet
HEAD = (495, 20, 1195, 720); FACE = (695, 280, 1005, 590)
def lab(img, text, sub):
    W = img.width; c = Image.new('RGB', (W, img.height + 70), (24, 22, 24)); c.paste(img, (0, 70))
    dd = ImageDraw.Draw(c); dd.text((16, 8), text, fill=(255, 255, 255), font=F(30)); dd.text((16, 42), sub, fill=(200, 196, 200), font=F(18))
    return c
cols = []
for img, t, s in [(can, 'BEFORE: canon head', 'him_front_Apose.png'), (new, 'AFTER: revised head (v2)', 'clothed_front_v2.png')]:
    h = lab(img.crop(HEAD), t, s + '  |  head, 1:1')
    f = lab(img.crop(FACE).resize((700, 700), Image.LANCZOS), t.split(':')[0] + ': face close-up', 'same crop, enlarged about 2.3x')
    col = Image.new('RGB', (700, h.height + f.height + 12), (24, 22, 24)); col.paste(h, (0, 0)); col.paste(f, (0, h.height + 12)); cols.append(col)
S = Image.new('RGB', (cols[0].width*2 + 16, cols[0].height), (24, 22, 24)); S.paste(cols[0], (0, 0)); S.paste(cols[1], (cols[0].width + 16, 0))
S.save(V2 + '/final/face_before_after.png')
print('bbox', bbox, 'changed px', n, 'below-neck identical', below_neck_identical)
