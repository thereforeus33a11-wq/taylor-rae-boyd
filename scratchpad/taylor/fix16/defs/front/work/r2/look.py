"""look.py NAME SCALE x0 y0 x1 y1 [kinds] -> r2/look/NAME.png: v14 | r1 | r2 (bare and/or clothed)."""
import sys, os
from PIL import Image, ImageDraw
T = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
F = T + '/fix16/defs/front'
name, S = sys.argv[1], int(sys.argv[2])
x0, y0, x1, y1 = map(int, sys.argv[3:7])
kinds = sys.argv[7].split(',') if len(sys.argv) > 7 else ['bare']
out_dir = os.environ.get('R2OUT', F + '/work/r2/out')
cols = []
for k in kinds:
    cols += [(f'{k} v14', f'{T}/fix14/front/{k}_v14.png'), (f'{k} r1', f'{F}/archive_r1/{k}_v16defs.png' if os.path.exists(f'{F}/archive_r1/{k}_v16defs.png') else f'{F}/{k}_v16defs.png'),
             (f'{k} r2', f'{out_dir}/front_{k}_defs_composite.png')]
w, h = (x1 - x0) * S, (y1 - y0) * S
vert = w > 2.2 * h
if vert:
    sheet = Image.new('RGB', (w, len(cols) * (h + 18)), 'white')
else:
    sheet = Image.new('RGB', (len(cols) * (w + 6), h + 16), 'white')
d = ImageDraw.Draw(sheet)
for i, (lab, p) in enumerate(cols):
    im = Image.open(p).convert('RGB').crop((x0, y0, x1, y1)).resize((w, h), Image.NEAREST)
    if vert:
        sheet.paste(im, (0, i * (h + 18) + 16))
        d.text((2, i * (h + 18) + 2), f'{lab} ({x0},{y0}) {S}x', fill=(0, 0, 0))
    else:
        sheet.paste(im, (i * (w + 6), 16))
        d.text((i * (w + 6) + 2, 2), f'{lab} ({x0},{y0}) {S}x', fill=(0, 0, 0))
os.makedirs(F + '/work/r2/look', exist_ok=True)
sheet.save(F + f'/work/r2/look/{name}.png')
print(F + f'/work/r2/look/{name}.png')
