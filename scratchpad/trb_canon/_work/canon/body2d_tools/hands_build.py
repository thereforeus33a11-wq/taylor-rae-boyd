"""hands_build.py: his bare hands under the fingerless gloves (one image-model edit per hand, kept inside the glove mask).
usage: python3 hands_build.py --side R --model ../under/hands_R/try1.png --out ../under/hands_R"""
import argparse, json, os
import numpy as np
import ulib, under_fill as uf, edit_in_mask as em
ap = argparse.ArgumentParser()
ap.add_argument('--side', required=True); ap.add_argument('--model', required=True); ap.add_argument('--out', required=True)
ap.add_argument("--grow", type=int, default=4)
a = ap.parse_args()
L = ulib.Layers()
box = {'R': (196, 1016, 476, 1316), 'L': (1198, 1016, 1478, 1316)}[a.side]
item = 'gloves_' + a.side
uname = 'skin_hands_under_' + a.side
r = em.build(L, [item], box, a.model, grow=a.grow)
x0, y0, x1, y1 = box
lay = np.zeros((L.H, L.W, 4), np.uint8)
s = lay[y0:y1, x0:x1]
s[r['M'], :3] = np.round(r['rgb'][r['M']])
s[r['M'], 3] = np.round(r['a'][r['M']] * 255)
md = ulib.save_rgba(os.path.join(a.out, uname + '.png'), lay)
zu = L.parts[uname]['z']
others = [n for n in L.built() if n != item]
off, _ = ulib.composite(L, others, extra={uname: (zu, lay)}, box=box)
dres, _ = ulib.composite(L, L.built(), box=box)
ulib.up(np.concatenate([dres, off], 1), 2).save(os.path.join(a.out, 'compare_2x.png'))
ulib.up(np.concatenate([dres, off], 1), 1).save(os.path.join(a.out, 'compare_1x.png'))
ulib.up(np.concatenate([r['reg'], r['matched']], 1), 2).save(os.path.join(a.out, 'model_reg_2x.png'))
np.save(os.path.join(a.out, 'off_crop.npy'), off)
r['rep'].update(md5=md, box=box, under=uname)
json.dump(r['rep'], open(os.path.join(a.out, 'build.json'), 'w'), indent=1)
print(json.dumps(r['rep']))
