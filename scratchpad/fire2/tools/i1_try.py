"""Try I1 into /dev/shm/fire2 only (viewing crops)."""
import sys, json, numpy as np
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/fire2/tools')
import i1lib as I
from PIL import Image

over = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {}
deg = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
p = dict(I.PRM); p.update(over)
base = I.load(I.BASE); h1 = I.load(I.H1)
face, log = I.build_face(h1, p)
np.save(I.SHM + '/face_try.npy', face)
out = face
if deg:
    out, aux = I.turn_head(face, deg, log=log)
    np.save(I.SHM + '/turn_try.npy', out)
print(json.dumps({k: v for k, v in log.items() if k != 'params'}, default=str)[:1500])


def trip(box, sc, name, imgs, interp=Image.LANCZOS):
    x0, y0, x1, y1 = box
    parts = []
    for im in imgs:
        parts += [im[y0:y1, x0:x1], np.full((y1 - y0, 3, 3), 255, np.uint8)]
    b = np.concatenate(parts[:-1], 1)
    Image.fromarray(b).resize((int(b.shape[1] * sc), int(b.shape[0] * sc)), interp).save(I.SHM + '/' + name)


trip((690, 290, 1000, 505), 2, 't_face2x.png', [base, h1, out])
trip((800, 430, 885, 485), 6, 't_mouth6x.png', [h1, face], Image.NEAREST)
trip((560, 40, 1110, 660), 1, 't_head1x.png', [base, h1, out])
trip((0, 0, I.W, I.H), 1 / 6, 't_sixth.png', [base, h1, out])
trip((0, 0, I.W, I.H), 1 / 3, 't_third.png', [base, h1, out])
