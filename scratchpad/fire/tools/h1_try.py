"""Try H1 into /dev/shm/fire (no writes under fire/options): guards summary + face crops for viewing."""
import sys, json, numpy as np, cv2
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/fire/tools')
import base
import canon as C, h1, femme_guards as FG, femme_measure as FM
from PIL import Image

over = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {}
p = dict(h1.PRM); p.update(over)
can, out, log = h1.build(p)
np.save('/dev/shm/fire/h1_try.npy', out)
g = FG.run('front', out, can, [h1.FACE_BOX], lift=0, chin=0.0, k_iris=1.0)
for k, v in g.items():
    if isinstance(v, dict) and 'ok' in v:
        print(('  ' if v['ok'] else '!!'), k, v['value'], v.get('note', '')[:110])
print('eyes', {k: (v['open_h'], v['base_open']) for k, v in g['eyes_detail'].items()})
print('lips', g['lips_detail']['new'])
print('zones', g['blush_zones']['new'])
print('cut_by_feather', log['changed_px_cut_by_box_feather'])
d = (out != can).any(-1)
print('changed', int(d.sum()), 'bbox', C.bbox(d))
x0, y0, x1, y1 = 690, 290, 1000, 505
both = np.concatenate([can[y0:y1, x0:x1], np.full((y1 - y0, 6, 3), 255, np.uint8), out[y0:y1, x0:x1]], 1)
Image.fromarray(both).resize((both.shape[1] * 2, both.shape[0] * 2), Image.LANCZOS).save('/dev/shm/fire/h1_face2x.png')
def pair(box, sc, name):
    x0, y0, x1, y1 = box
    b = np.concatenate([can[y0:y1, x0:x1], np.full((y1 - y0, 2, 3), 255, np.uint8), out[y0:y1, x0:x1]], 1)
    Image.fromarray(b).resize((b.shape[1] * sc, b.shape[0] * sc), Image.LANCZOS).save('/dev/shm/fire/' + name)
pair((855, 305, 965, 400), 5, 'z_leye.png'); pair((730, 340, 815, 405), 5, 'z_reye.png'); pair((805, 440, 880, 485), 6, 'z_mouth.png')
m = (out != can).any(-1)
cutm = None
