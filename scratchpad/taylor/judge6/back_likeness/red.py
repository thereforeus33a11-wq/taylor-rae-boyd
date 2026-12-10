import numpy as np, cv2
from PIL import Image
P = {'front':'/home/user/kyoko-agent/taylor/front_v6.png',
 's0':'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v6gen/back__seedream-v5-5-edit__0.png',
 's1':'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v6gen/back__seedream-v5-5-edit__1.png',
 's10':'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v6gen/back__seedream-v5-5-edit__10.png',
 'q0':'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v6gen/back__qwen-image-3-edit__0.png'}
TOP={'front':79,'s0':77,'s1':94,'s10':72,'q0':74}
SOLE={'front':2415,'s0':2437,'s1':2407,'s10':2428,'q0':1963}
for k,f in P.items():
    im=np.asarray(Image.open(f).convert('RGB')).astype(int)
    R,G,B=im[...,0],im[...,1],im[...,2]
    red=((R>120)&(R-G>70)&(R-B>60)).astype(np.uint8)
    n,lab,st,_=cv2.connectedComponentsWithStats(red)
    H=SOLE[k]-TOP[k]
    print('==',k,'H',H)
    idx=np.argsort(-st[1:,4])[:8]+1
    for i in idx:
        x,y,w,h,a=st[i]
        if a<150: continue
        print(f'  red comp x{x}-{x+w} y{y}-{y+h} area{a}  yfrac {(y-TOP[k])/H:.3f}-{(y+h-TOP[k])/H:.3f}  w/H {w/H:.3f}')
