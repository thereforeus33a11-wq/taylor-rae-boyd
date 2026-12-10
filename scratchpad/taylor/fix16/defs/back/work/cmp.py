#!/usr/bin/env python3
"""cmp.py KIND x0 y0 x1 y1 SCALE OUT [--enh] : v14 | composite side by side (nearest or lanczos)."""
import sys

from PIL import Image, ImageDraw, ImageEnhance

T = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
kind = sys.argv[1]
x0, y0, x1, y1 = map(int, sys.argv[2:6])
sc = float(sys.argv[6])
out = sys.argv[7]
enh = '--enh' in sys.argv
extra = [a for a in sys.argv[8:] if not a.startswith('--')]
base = Image.open(f'{T}/fix14/back/{kind}_v14.png').convert('RGB')
comp = Image.open(extra[0] if extra else f'{T}/fix16/defs/back/out/back_{kind}_defs_composite.png').convert('RGB')
W, H = int((x1 - x0) * sc), int((y1 - y0) * sc)
s = Image.new('RGB', (W * 2 + 8, H + 16), 'white')
for i, im in enumerate((base, comp)):
    c = im.crop((x0, y0, x1, y1))
    if enh:
        c = ImageEnhance.Contrast(c).enhance(2.2)
    c = c.resize((W, H), Image.LANCZOS if sc < 2.5 else Image.NEAREST)
    s.paste(c, (i * (W + 8), 16))
d = ImageDraw.Draw(s)
d.text((4, 2), f'v14 {kind} ({x0},{y0})-({x1},{y1}) x{sc}', fill='red')
d.text((W + 12, 2), 'v16defs', fill='red')
s.save(out)
