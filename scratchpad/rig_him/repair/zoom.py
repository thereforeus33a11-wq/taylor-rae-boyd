"""Zoom crops of the composed face (uses tools/preview_rig_him.py as the rig.js mirror).
python3 zoom.py <rig dir> <out.png> <x0,y0,x1,y1> <scale> spec [spec ...]
spec = expr[:gx,gy[:blink[:lids]]]   e.g. smile:0,-2.8   closed:grin:1  (blink 1)
"""
import sys, os, importlib.util
RD, OUTP, BOX, SC = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
specs = sys.argv[5:]
TOOLS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools')
sys.argv = ['x', RD, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/rig_him/repair/work/_pv', os.path.join(TOOLS, '..')]
spec_ = importlib.util.spec_from_file_location('pv', os.path.join(TOOLS, 'preview_rig_him.py'))
pv = importlib.util.module_from_spec(spec_); spec_.loader.exec_module(pv)
import numpy as np
from PIL import Image, ImageDraw
x0, y0, x1, y1 = map(int, BOX.split(','))
tiles = []
for s in specs:
    p = s.split(':')
    e = p[0]; g = (0.0, 0.6); bl = 0.0; lids = 'open'
    if len(p) > 1 and p[1]: g = tuple(map(float, p[1].split(',')))
    if len(p) > 2 and p[2]: bl = float(p[2])
    if len(p) > 3 and p[3]: lids = p[3]
    out = pv.compose(e, lids=lids, blink=bl, gaze=g)
    t = Image.fromarray(pv.to8(out[y0:y1, x0:x1])).resize((int((x1 - x0) * SC), int((y1 - y0) * SC)), Image.NEAREST)
    d = ImageDraw.Draw(t); d.rectangle([0, 0, 150, 12], fill=(0, 0, 0)); d.text((2, 0), s, fill=(255, 255, 0))
    tiles.append(t)
W = sum(t.width for t in tiles[:4]); cols = min(4, len(tiles)); rows = (len(tiles) + cols - 1) // cols
S = Image.new('RGB', (tiles[0].width * cols, tiles[0].height * rows), (0, 0, 0))
for i, t in enumerate(tiles):
    S.paste(t, ((i % cols) * tiles[0].width, (i // cols) * tiles[0].height))
S.save(OUTP); print(OUTP, S.size)
