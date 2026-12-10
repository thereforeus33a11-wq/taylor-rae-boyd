import json, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/body2d/tools')
import ulib
U = '../under'; F = os.path.join(U, 'final')
L = ulib.Layers()
mj = json.load(open(os.path.join(F, 'merge.json')))
merged = {n: np.asarray(Image.open(os.path.join(F, 'layers', L.parts[n]['file'])).convert('RGBA')) for n in mj['changed'] if n != 'p_septum'}
under = {n: np.asarray(Image.open(os.path.join(U, v['file'])).convert('RGBA')) for n, v in mj['under'].items()}
def compose(off, on, box=None):
    names = [n for n in L.built() if n not in merged and n not in off and n != 'p_septum']
    extra = {n: (L.z(n), v) for n, v in merged.items() if n not in off}
    for n in ['jeans_ankles_R', 'jeans_ankles_L'] + on:
        extra[n] = (L.z(n), under[n])
    return ulib.composite(L, names, extra=extra, box=box)
item, on, x0, y0, x1, y1 = sys.argv[1], sys.argv[2].split(',') if sys.argv[2] != '-' else [], *map(int, sys.argv[3:7])
d, _ = compose([], [], box=(x0, y0, x1, y1))
o, _ = compose([item], on, box=(x0, y0, x1, y1))
print('bg', np.round(L.bg))
np.set_printoptions(linewidth=250)
print('off luma'); print(np.round(o.mean(2)).astype(int))
print('dressed luma'); print(np.round(d.mean(2)).astype(int))
for n in L.built() + list(under):
    A = (under[n] if n in under else (merged[n] if n in merged else L.rgba(n)))[y0:y1, x0:x1, 3]
    if A.any(): print(n, 'alpha'); print(A.astype(int))
