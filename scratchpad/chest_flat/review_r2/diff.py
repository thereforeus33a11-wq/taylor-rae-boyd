import numpy as np, hashlib, json
from PIL import Image
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
O=S+'/venice_help/turnaround/final/'
F=S+'/chest_flat/final/'
out={}
for v in ['front','hisleft','hisright','back']:
    a=Image.open(O+f'clothed_{v}.png'); b=Image.open(F+f'clothed_{v}.png')
    print(v,a.size,a.mode,b.size,b.mode)
    A=np.asarray(a.convert('RGB')).astype(int); B=np.asarray(b.convert('RGB')).astype(int)
    d=np.abs(A-B).max(2)
    for thr in [0,8,24]:
        ys,xs=np.nonzero(d>thr)
        if len(ys): print(f'  >{thr}: n={len(ys)} box x{xs.min()}-{xs.max()} y{ys.min()}-{ys.max()}')
        else: print(f'  >{thr}: none')
    m=(d>0).astype(np.uint8)*255
    Image.fromarray(m).save(f'dmask_{v}.png')
