import sys, numpy as np
from PIL import Image
sys.path.insert(0, '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix16/defs/tools')
import deflib as dl
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
for kind in ['bare','clothed']:
    base=np.array(Image.open(f'{T}/fix14/back/{kind}_v14.png').convert('RGB')).astype(int)
    comp=np.array(Image.open(f'{T}/fix16/defs/back/{kind}_v16defs.png').convert('RGB')).astype(int)
    diff=np.any(base!=comp,-1)
    body=np.array(Image.open(f'{T}/fix16/defs/tools/masks/back_{kind}_body.png').convert('L'))>127
    skin=np.array(Image.open(f'{T}/fix16/defs/tools/masks/back_{kind}_skin.png').convert('L'))>127
    o=diff&~body
    ys,xs=np.nonzero(o)
    print('==',kind,'outside body',o.sum())
    for y,x in list(zip(ys,xs))[:60]:
        print((x,y),tuple(base[y,x]),'->',tuple(comp[y,x]))
    o2=diff&body&~skin
    ys,xs=np.nonzero(o2)
    print('-- in body not skin',o2.sum())
    import collections
    # group by region
    for y,x in list(zip(ys,xs))[::max(1,len(ys)//40)]:
        print((x,y),tuple(base[y,x]),'->',tuple(comp[y,x]))
