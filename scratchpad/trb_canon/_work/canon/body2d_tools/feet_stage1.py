"""feet_stage1.py: boots off -> jeans down to the ankle + black crew socks (one image-model edit per boot, kept inside
the boot mask). Writes OUT/stage1.npz (layer rgb/alpha crop, mask) and the composite crop used by stage 2.
usage: python3 feet_stage1.py --side R --model ../under/feet_R/socks_try2.png --out ../under/feet_R"""
import argparse, json, os
import numpy as np
from PIL import Image
import ulib, edit_in_mask as em
ap = argparse.ArgumentParser()
ap.add_argument('--side', required=True); ap.add_argument('--model', required=True); ap.add_argument('--out', required=True)
ap.add_argument('--grow', type=int, default=4)
ap.add_argument('--model_box', default='', help='x0,y0,x1,y1 of the crop the model was given, when it is shorter than the boot box (rows below it are background)')
a = ap.parse_args()
L = ulib.Layers()
box = {'R': (424, 1880, 752, 2496), 'L': (912, 1880, 1240, 2496)}[a.side]
item = 'boots_' + a.side
model_rgb = None
if a.model_box:
    mb = tuple(int(v) for v in a.model_box.split(','))
    m = em.load_model(a.model, mb)
    model_rgb = np.zeros((box[3] - box[1], box[2] - box[0], 3)) + L.bg
    model_rgb[mb[1] - box[1]:mb[3] - box[1], mb[0] - box[0]:mb[2] - box[0]] = m
r = em.build(L, [item], box, a.model, grow=a.grow, ring_mode='all', clean=dict(light_lines=False), model_rgb=model_rgb)
x0, y0, x1, y1 = box
lay = np.zeros((L.H, L.W, 4), np.uint8)
s = lay[y0:y1, x0:x1]
s[r['M'], :3] = np.round(r['rgb'][r['M']])
s[r['M'], 3] = np.round(r['a'][r['M']] * 255)
others = [n for n in L.built() if n != item]
off, _ = ulib.composite(L, others, extra={'stage1': (27.5, lay)}, box=box)
dres, _ = ulib.composite(L, L.built(), box=box)
np.savez_compressed(os.path.join(a.out, 'stage1.npz'), rgb=r['rgb'], a=r['a'], M=r['M'], Mi=r['Mi'], box=np.array(box), off=off)
Image.fromarray(np.clip(np.round(off), 0, 255).astype(np.uint8)).resize(((x1 - x0) * 3, (y1 - y0) * 3), Image.LANCZOS).save(os.path.join(a.out, 'stage1_crop3x.png'))
ulib.up(np.concatenate([dres, off], 1), 1).save(os.path.join(a.out, 'stage1_compare_1x.png'))
json.dump(r['rep'], open(os.path.join(a.out, 'stage1.json'), 'w'), indent=1)
print(json.dumps(r['rep']))
