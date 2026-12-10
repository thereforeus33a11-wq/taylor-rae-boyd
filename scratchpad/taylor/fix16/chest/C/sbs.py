"""3x side-by-side, v14 | candidate, NEAREST (no smoothing), chest box."""
import sys
from PIL import Image, ImageDraw
a = Image.open(sys.argv[1]).convert('RGB'); b = Image.open(sys.argv[2]).convert('RGB')
box = tuple(int(v) for v in sys.argv[4].split(',')) if len(sys.argv) > 4 else (625, 495, 975, 690)
S = int(sys.argv[5]) if len(sys.argv) > 5 else 3
w, h = (box[2] - box[0]) * S, (box[3] - box[1]) * S
P = Image.new('RGB', (w * 2 + 12, h + 22), 'white'); d = ImageDraw.Draw(P)
P.paste(a.crop(box).resize((w, h), Image.NEAREST), (0, 22)); P.paste(b.crop(box).resize((w, h), Image.NEAREST), (w + 12, 22))
d.text((4, 4), 'v14  %s' % (box,), fill='black'); d.text((w + 16, 4), 'artist C v16chest (%dx nearest)' % S, fill='black')
P.save(sys.argv[3])
