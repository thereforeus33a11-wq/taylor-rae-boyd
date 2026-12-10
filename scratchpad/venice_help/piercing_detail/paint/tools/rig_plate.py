# rig_plate.py: copy the neutral face plate (1x, 256x288 RGBA at plate_box 720,224) and give it the same detailed
# piercings, by transplanting the changed pixels from front_detailed.png. Verifies the plate holds canon pixels there first.
# Never writes into rig_him. Also writes rig_plate_2x.png: the mouth/brow area before|after at 2x (phone scale).
import json, numpy as np
from PIL import Image, ImageDraw, ImageFont
BASE = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
RIG = BASE + '/rig_him/rig/'; D = BASE + '/venice_help/piercing_detail/paint/'
rj = json.load(open(RIG + 'rig.json')); px0, py0, px1, py1 = rj['plate_box']
plate = np.asarray(Image.open(RIG + 'plates/neutral.png').convert('RGBA')).copy()
can = np.asarray(Image.open(BASE + '/venice_help/him/him_front_Apose.png').convert('RGB'))
aft = np.asarray(Image.open(D + 'front_detailed.png').convert('RGB'))
body = np.asarray(Image.open(RIG + 'body.jpg').convert('RGB'))
c_reg = can[py0:py1, px0:px1]; a_reg = aft[py0:py1, px0:px1]
diff = np.abs(a_reg.astype(int) - c_reg.astype(int)).max(-1) > 0
alpha = plate[..., 3]
vis = diff & (alpha > 0)
match = np.abs(plate[..., :3].astype(int) - c_reg.astype(int)).max(-1)
print('plate', plate.shape, 'changed px in plate box', diff.sum(), 'of which under plate alpha>0', vis.sum())
print('plate vs canon on those px: max abs diff', int(match[vis].max()) if vis.any() else None, ' mean', float(match[vis].mean()) if vis.any() else None)
out = plate.copy(); out[vis, :3] = a_reg[vis]
Image.fromarray(out).save(D + 'rig_plate_detailed.png', optimize=True)
# which pieces landed on the plate (alpha>0 at their changed px)
bx = json.load(open(D + 'front_detailed_boxes.json'))['boxes']
on = {}
for k, v in bx.items():
    x0, y0, x1, y1 = v
    sx0, sy0, sx1, sy1 = max(x0, px0) - px0, max(y0, py0) - py0, min(x1, px1) - px0, min(y1, py1) - py0
    if sx1 <= sx0 or sy1 <= sy0: on[k] = 0; continue
    on[k] = int(vis[sy0:sy1, sx0:sx1].sum())
print('changed px on the plate per piece:', on)
# 2x preview over the body (what the phone shows: plate composited on body.jpg, ~1.9x)
def comp(pl):
    b = body[py0:py1, px0:px1].astype(float); a = pl[..., 3:4] / 255.0
    return (pl[..., :3] * a + b * (1 - a)).astype(np.uint8)
cb, ca = Image.fromarray(comp(plate)), Image.fromarray(comp(out))
box = (60, 60, 240, 270)
w, h = box[2] - box[0], box[3] - box[1]
f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 13)
S = Image.new('RGB', (w * 4 + 10, h * 2 + 22), (30, 28, 32)); d = ImageDraw.Draw(S)
S.paste(cb.crop(box).resize((w * 2, h * 2), Image.LANCZOS), (0, 22)); S.paste(ca.crop(box).resize((w * 2, h * 2), Image.LANCZOS), (w * 2 + 10, 22))
d.text((4, 3), 'neutral plate on body.jpg, 2x (irises are separate sprites): BEFORE', fill=(235, 232, 236), font=f); d.text((w * 2 + 14, 3), 'AFTER (rig_plate_detailed.png)', fill=(255, 196, 90), font=f)
S.save(D + 'rig_plate_2x.png', optimize=True)
json.dump(dict(plate_src=RIG + 'plates/neutral.png', plate_box=[px0, py0, px1, py1], changed_px=int(vis.sum()),
               plate_vs_canon_maxdiff_on_changed_px=int(match[vis].max()) if vis.any() else None, per_piece=on),
          open(D + 'rig_plate_report.json', 'w'), indent=1)
