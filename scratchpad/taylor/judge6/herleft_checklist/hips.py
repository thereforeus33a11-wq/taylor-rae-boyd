from PIL import Image
import numpy as np
D='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v6gen/'
cfg={
 's0':(D+'herleft__seedream-v5-5-edit__0.png',98,415,2405,(600,1150)),
 's1':(D+'herleft__seedream-v5-5-edit__1.png',88,413,2455,(600,1150)),
 's10':(D+'herleft__seedream-v5-5-edit__10.png',95,413,2400,(600,1150)),
 'q0':(D+'herleft__qwen-image-3-edit__0.png',78,326,1975,(430,950)),
}
for k,(f,cr,ch,gr,(xa,xb)) in cfg.items():
    a=np.asarray(Image.open(f).convert('RGB')).astype(int)
    bg=a[5:40,5:40].reshape(-1,3).mean(0)
    m=np.abs(a-bg).sum(2)>45
    H=gr-cr; HH=ch-cr
    res=[]
    for frac in np.arange(0.28,0.56,0.02):
        y=int(cr+frac*H)
        xs=np.where(m[y,xa:xb])[0]+xa
        runs=[];s=xs[0];p=xs[0]
        for x in xs[1:]:
            if x-p>8: runs.append((s,p)); s=x
            p=x
        runs.append((s,p))
        res.append('%.2f y%d %d-%d d=%.2f'%(frac,y,runs[0][0],runs[0][1],(runs[0][1]-runs[0][0])/HH))
    print(k); print('\n'.join(res))
