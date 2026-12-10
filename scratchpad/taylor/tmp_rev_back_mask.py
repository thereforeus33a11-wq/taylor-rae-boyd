import numpy as np, cv2, sys
from PIL import Image
d='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/review9/'
for tag in ['src','v8','v9']:
    a=np.array(Image.open(d+f'back_{tag}.png').convert('RGB')).astype(np.int32)
    hsv=cv2.cvtColor(a.astype(np.uint8),cv2.COLOR_RGB2HSV).astype(int)
    r,g,b=a[...,0],a[...,1],a[...,2]
    # pale skin: R high, g relatively high, warm
    pale=(r>215)&(g>165)&(b>120)&(r-b>45)&(r-g<55)
    skin=(r>150)&(r-b>50)&(r>g)&(g>b)
    reg=np.zeros_like(pale); reg[880:1300,560:1110]=True
    pale&=reg
    m=(pale*255).astype(np.uint8)
    Image.fromarray(m).crop((560,880,1110,1300)).save(d+f'tmp_back_palemask_{tag}.png')
    # per-column extents in crescents
    print(tag)
    for x in list(range(600,830,20))+list(range(840,1080,20)):
        ys=np.where(pale[1000:1300,x])[0]+1000
        ys2=np.where(pale[880:1000,x])[0]+880
        print(x, (ys.min(),ys.max(),len(ys)) if len(ys) else None, (ys2.min(),ys2.max(),len(ys2)) if len(ys2) else None)
