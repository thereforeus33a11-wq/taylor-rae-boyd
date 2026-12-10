from PIL import Image
import numpy as np
D='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v6gen/'
files={'s0':D+'herleft__seedream-v5-5-edit__0.png','s1':D+'herleft__seedream-v5-5-edit__1.png','s10':D+'herleft__seedream-v5-5-edit__10.png','q0':D+'herleft__qwen-image-3-edit__0.png','front':'/home/user/kyoko-agent/taylor/front_v6.png'}
for k,f in files.items():
    im=np.asarray(Image.open(f).convert('RGB')).astype(int)
    H,W,_=im.shape
    bg=np.median(im[:, :60].reshape(-1,3),axis=0)
    d=np.abs(im-bg).sum(2)>45
    print('==',k)
    step=50 if k!='q0' else 40
    for y in range(800 if k!='q0' else 640, H-50, step):
        xs=np.where(d[y])[0]
        if len(xs)==0: continue
        # segments
        segs=[];s=xs[0];p=xs[0]
        for x in xs[1:]:
            if x>p+3: segs.append((s,p)); s=x
            p=x
        segs.append((s,p))
        segs=[g for g in segs if g[1]-g[0]>6]
        print(y, segs)
