import json, sys, numpy as np
from PIL import Image
app = sys.argv[1]; dl = json.load(open(sys.argv[2]))
M = json.load(open(app + '/rig/rig.json')); L = M['layers']
W, H = M['size']; T = L.get('tile', 32)
atl = [np.asarray(Image.open(app + '/rig/' + a['file']).convert('RGBA')).astype(np.float64) / 255 for a in L['atlases']]
bg = np.array(L.get('bg', [201, 201, 203]), np.float64) / 255
# GPU arithmetic: premultiplied, 8-bit target after each blend
acc = np.ones((H, W, 3)) * bg
acc8 = np.round(acc * 255)
for n in dl['drawState']:
    p = L['parts'][n]
    for a, ax, ay, fx, fy in p['tiles']:
        w = min(T, W - fx); h = min(T, H - fy)
        t = atl[a][ay:ay + h, ax:ax + w]
        al = t[..., 3:4]
        dst = acc8[fy:fy + h, fx:fx + w] / 255
        out = t[..., :3] * al + dst * (1 - al)
        acc8[fy:fy + h, fx:fx + w] = np.round(out * 255)
ref = np.asarray(Image.open(app + '/rig/body.jpg').convert('RGB')).astype(np.int32)
d = np.abs(acc8.astype(np.int32) - ref).max(axis=2)
print(json.dumps({'max': int(d.max()), 'off1': int((d == 1).sum()), 'off2plus': int((d >= 2).sum()), 'px': int(d.size)}))
